"""Unit tests for scripts/import_deck.py (turning a .ydk decklist into pipeline files)."""

import json
import sqlite3
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parents[2] / "src"))
sys.path.insert(0, str(Path(__file__).parents[2] / "scripts"))

import import_deck

# Card type flags (constant.lua)
MONSTER, SPELL, NORMAL, EFFECT, FUSION = 0x1, 0x2, 0x10, 0x20, 0x40

EFFECT_MONSTER = 1001
VANILLA = 1002
SPELL_CARD = 1003
FUSION_MONSTER = 2001
ALT_ART = 1005          # alias of EFFECT_MONSTER
PRERELEASE = 100000001


@pytest.fixture
def db_path(tmp_path):
    """A small card database."""
    path = tmp_path / "cards.cdb"
    conn = sqlite3.connect(path)
    conn.execute("CREATE TABLE datas (id INTEGER PRIMARY KEY, alias INTEGER, type INTEGER)")
    conn.execute("CREATE TABLE texts (id INTEGER PRIMARY KEY, name TEXT)")
    rows = [
        (EFFECT_MONSTER, 0, MONSTER | EFFECT, "Effect Monster"),
        (VANILLA, 0, MONSTER | NORMAL, "Vanilla"),
        (SPELL_CARD, 0, SPELL, "Spell Card"),
        (FUSION_MONSTER, 0, MONSTER | EFFECT | FUSION, "Fusion Monster"),
        (ALT_ART, EFFECT_MONSTER, MONSTER | EFFECT, "Effect Monster"),
        (PRERELEASE, 0, MONSTER | EFFECT, "Announced Monster"),
    ]
    for card_id, alias, card_type, name in rows:
        conn.execute("INSERT INTO datas VALUES (?, ?, ?)", (card_id, alias, card_type))
        conn.execute("INSERT INTO texts VALUES (?, ?)", (card_id, name))
    conn.commit()
    conn.close()
    return path


@pytest.fixture
def scripts_path(tmp_path):
    """A card scripts checkout with scripts for most cards."""
    root = tmp_path / "scripts"
    (root / "official").mkdir(parents=True)
    (root / "pre-release").mkdir()
    for code in (EFFECT_MONSTER, SPELL_CARD, FUSION_MONSTER):
        (root / "official" / f"c{code}.lua").write_text("-- script")
    (root / "pre-release" / f"c{PRERELEASE}.lua").write_text("-- script")
    return root


def ydk(main, extra=(), side=()):
    """Build .ydk text."""
    lines = ["#created by test", "#main", *map(str, main), "#extra", *map(str, extra),
             "!side", *map(str, side)]
    return "\n".join(lines) + "\n"


# =============================================================================
# parse_ydk
# =============================================================================

class TestParseYdk:
    """Test reading the .ydk format."""

    def test_reads_main_extra_and_side(self):
        deck = import_deck.parse_ydk(ydk([1, 1, 2], extra=[9], side=[5]))

        assert deck.main == [1, 1, 2]
        assert deck.extra == [9]
        assert deck.side == [5]

    def test_ignores_blank_lines_and_comments(self):
        deck = import_deck.parse_ydk("#created by someone\n\n#main\n1\n\n# a comment\n2\n#extra\n!side\n")

        assert deck.main == [1, 2]
        assert deck.extra == []

    def test_handles_windows_line_endings(self):
        deck = import_deck.parse_ydk("#main\r\n1\r\n2\r\n#extra\r\n9\r\n!side\r\n")

        assert deck.main == [1, 2]
        assert deck.extra == [9]

    def test_rejects_non_numeric_line(self):
        with pytest.raises(ValueError, match="line 3"):
            import_deck.parse_ydk("#main\n1\nBlue-Eyes\n")

    def test_rejects_cards_before_any_section(self):
        with pytest.raises(ValueError, match="before"):
            import_deck.parse_ydk("12345\n#main\n1\n")


# =============================================================================
# check_deck
# =============================================================================

def problems(deck_text, db_path, scripts_path):
    """Run the checks and return (errors, warnings) as lists of strings."""
    deck = import_deck.parse_ydk(deck_text)
    cards = import_deck.lookup_cards(deck.all_codes(), db_path)
    report = import_deck.check_deck(deck, cards, scripts_path)
    return report.errors, report.warnings


class TestCheckDeck:
    """Test validation of a parsed deck."""

    def test_clean_deck_has_no_errors(self, db_path, scripts_path):
        errors, _ = problems(ydk([EFFECT_MONSTER, VANILLA, SPELL_CARD], extra=[FUSION_MONSTER]),
                             db_path, scripts_path)

        assert errors == []

    def test_unknown_card_is_an_error(self, db_path, scripts_path):
        errors, _ = problems(ydk([EFFECT_MONSTER, 424242]), db_path, scripts_path)

        assert any("424242" in e and "cards.cdb" in e for e in errors)

    def test_missing_script_is_an_error(self, db_path, scripts_path):
        (scripts_path / "official" / f"c{SPELL_CARD}.lua").unlink()

        errors, _ = problems(ydk([SPELL_CARD]), db_path, scripts_path)

        assert any(str(SPELL_CARD) in e and "script" in e for e in errors)

    def test_normal_monster_needs_no_script(self, db_path, scripts_path):
        errors, _ = problems(ydk([VANILLA]), db_path, scripts_path)

        assert errors == []

    def test_prerelease_script_is_found(self, db_path, scripts_path):
        errors, _ = problems(ydk([PRERELEASE]), db_path, scripts_path)

        assert errors == []

    def test_alternate_art_uses_the_original_script(self, db_path, scripts_path):
        errors, _ = problems(ydk([ALT_ART]), db_path, scripts_path)

        assert errors == []

    def test_extra_deck_card_in_main_deck_is_an_error(self, db_path, scripts_path):
        errors, _ = problems(ydk([FUSION_MONSTER]), db_path, scripts_path)

        assert any("Fusion Monster" in e and "main deck" in e for e in errors)

    def test_main_deck_card_in_extra_deck_is_an_error(self, db_path, scripts_path):
        errors, _ = problems(ydk([EFFECT_MONSTER], extra=[SPELL_CARD]), db_path, scripts_path)

        assert any("Spell Card" in e and "extra deck" in e for e in errors)

    def test_deck_size_and_copy_limits_are_warnings(self, db_path, scripts_path):
        errors, warnings = problems(ydk([EFFECT_MONSTER] * 4), db_path, scripts_path)

        assert errors == []
        assert any("4 copies" in w for w in warnings)
        assert any("main deck has 4 cards" in w for w in warnings)

    def test_no_scripts_path_skips_script_checks(self, db_path):
        deck = import_deck.parse_ydk(ydk([SPELL_CARD]))
        cards = import_deck.lookup_cards(deck.all_codes(), db_path)

        report = import_deck.check_deck(deck, cards, None)

        assert report.errors == []
        assert any("script" in w for w in report.warnings)


# =============================================================================
# write_deck_files
# =============================================================================

class TestWriteDeckFiles:
    """Test the files written for the pipeline."""

    def _write(self, tmp_path, db_path, **kwargs):
        deck = import_deck.parse_ydk(ydk([EFFECT_MONSTER, EFFECT_MONSTER, SPELL_CARD],
                                         extra=[FUSION_MONSTER], side=[VANILLA]))
        cards = import_deck.lookup_cards(deck.all_codes(), db_path)
        out = tmp_path / "config"
        return import_deck.write_deck_files(deck, cards, "my_deck", out, source="my.ydk", **kwargs)

    def test_deck_file_loads_in_the_pipeline(self, tmp_path, db_path):
        from ygo_combo.engine.duel_factory import load_deck_file

        deck_path, _, _ = self._write(tmp_path, db_path)

        assert load_deck_file(deck_path) == (
            [EFFECT_MONSTER, EFFECT_MONSTER, SPELL_CARD], [FUSION_MONSTER],
        )

    def test_deck_file_records_names_and_side_deck(self, tmp_path, db_path):
        deck_path, _, _ = self._write(tmp_path, db_path)

        data = json.loads(deck_path.read_text())
        assert data["name"] == "my_deck"
        assert data["side_deck"] == [VANILLA]
        assert data["card_names"][str(EFFECT_MONSTER)] == "Effect Monster"

    def test_roles_file_lists_main_deck_cards_as_unknown(self, tmp_path, db_path):
        from ygo_combo.cards.roles import CardRole, CardRoleClassifier

        _, roles_path, _ = self._write(tmp_path, db_path)

        data = json.loads(roles_path.read_text())
        assert set(data["cards"]) == {str(EFFECT_MONSTER), str(SPELL_CARD)}
        assert data["cards"][str(SPELL_CARD)]["notes"] == "Spell Card"
        classifier = CardRoleClassifier.from_config(roles_path)
        assert classifier.get_role(EFFECT_MONSTER) == CardRole.UNKNOWN

    def test_existing_roles_file_is_kept(self, tmp_path, db_path):
        _, roles_path, _ = self._write(tmp_path, db_path)
        roles_path.write_text('{"cards": {}, "default_role": "UNKNOWN", "mine": true}')

        self._write(tmp_path, db_path)

        assert json.loads(roles_path.read_text())["mine"] is True

    def test_evaluation_file_starts_empty_and_lists_extra_deck(self, tmp_path, db_path):
        _, _, evaluation_path = self._write(tmp_path, db_path)

        data = json.loads(evaluation_path.read_text())
        assert data["boss_monsters"] == []
        assert data["interaction_pieces"] == []
        assert data["extra_deck_cards"] == {str(FUSION_MONSTER): "Fusion Monster"}

    def test_evaluation_file_is_a_valid_scoring_config(self, tmp_path, db_path):
        from ygo_combo.engine import state

        _, _, evaluation_path = self._write(tmp_path, db_path)
        try:
            state.use_evaluation_config(evaluation_path)
            assert state.get_boss_monsters() == set()
        finally:
            state.use_evaluation_config(None)

    def test_existing_evaluation_file_is_kept(self, tmp_path, db_path):
        _, _, evaluation_path = self._write(tmp_path, db_path)
        evaluation_path.write_text('{"boss_monsters": [1], "mine": true}')

        self._write(tmp_path, db_path)

        assert json.loads(evaluation_path.read_text())["mine"] is True

    def test_force_overwrites_roles_file(self, tmp_path, db_path):
        _, roles_path, _ = self._write(tmp_path, db_path)
        roles_path.write_text('{"cards": {}, "default_role": "UNKNOWN", "mine": true}')

        self._write(tmp_path, db_path, force=True)

        assert "mine" not in json.loads(roles_path.read_text())


# =============================================================================
# main
# =============================================================================

class TestMain:
    """Test the command line entry point."""

    def _run(self, tmp_path, db_path, scripts_path, deck_text, *extra_args):
        deck_file = tmp_path / "test_deck.ydk"
        deck_file.write_text(deck_text)
        out = tmp_path / "config"
        code = import_deck.main([
            str(deck_file), "--db", str(db_path), "--scripts-path", str(scripts_path),
            "--output-dir", str(out), *extra_args,
        ])
        return code, out

    def test_valid_deck_writes_files_and_returns_zero(self, tmp_path, db_path, scripts_path):
        code, out = self._run(tmp_path, db_path, scripts_path,
                              ydk([EFFECT_MONSTER, SPELL_CARD], extra=[FUSION_MONSTER]))

        assert code == 0
        assert (out / "test_deck_deck.json").exists()
        assert (out / "test_deck_roles.json").exists()
        assert (out / "test_deck_evaluation.json").exists()

    def test_errors_return_nonzero_and_write_nothing(self, tmp_path, db_path, scripts_path):
        code, out = self._run(tmp_path, db_path, scripts_path, ydk([424242]))

        assert code == 1
        assert not (out / "test_deck_deck.json").exists()

    def test_name_option_sets_file_names(self, tmp_path, db_path, scripts_path):
        code, out = self._run(tmp_path, db_path, scripts_path, ydk([EFFECT_MONSTER]),
                              "--name", "branded")

        assert code == 0
        assert (out / "branded_deck.json").exists()
