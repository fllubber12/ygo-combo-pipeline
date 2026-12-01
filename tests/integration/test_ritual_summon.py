"""Engine test: a Ritual Summon can be enumerated.

The standard Ritual procedure asks for its tributes with MSG_SELECT_SUM, so this
exercises the sum-selection parser, rules and response against the real engine.

Card data below was read from cards.cdb and the card scripts:
- Dark Dragon Ritual (18803791): Ritual Spell, script calls
  Ritual.AddProcGreaterCode(c, 4, nil, 71408082)
- Paladin of Dark Dragon (71408082): Level 4 Ritual Monster
- The 13th Grave (32864), Doron (756652), Prevent Rat (549481): Level 3, 2 and 4
  Normal Monsters

Requires the ygopro-core engine, cards.cdb and YGOPRO_SCRIPTS_PATH.
"""

import contextlib
import io

import pytest

try:
    from ygo_combo.engine.paths import get_library_path, verify_scripts_path
    verify_scripts_path()
    ENGINE_AVAILABLE = get_library_path().exists()
except (ImportError, OSError):
    ENGINE_AVAILABLE = False

pytestmark = pytest.mark.skipif(not ENGINE_AVAILABLE, reason="ygopro-core engine not available")

HOLACTIE = 10000040
RITUAL_SPELL = 18803791
RITUAL_MONSTER = 71408082
LEVEL_3, LEVEL_2, LEVEL_4 = 32864, 756652, 549481
HAND = [RITUAL_SPELL, RITUAL_MONSTER, LEVEL_3, LEVEL_4, LEVEL_2]


def codes(zone):
    return sorted(card.code for card in zone)


@pytest.fixture(scope="module")
def terminals():
    """Enumerate the Ritual hand once."""
    import ygo_combo.combo_enumeration as ce
    from ygo_combo.combo_enumeration import EnumerationEngine
    from ygo_combo.engine.interface import init_card_database, load_library, set_lib

    if not init_card_database():
        pytest.skip("Could not initialize card database")
    lib = load_library()
    set_lib(lib)

    original = (ce.MAX_DEPTH, ce.MAX_PATHS)
    ce.MAX_DEPTH, ce.MAX_PATHS = 12, 2000
    try:
        engine = EnumerationEngine(lib, [HOLACTIE] * 35, [], verbose=False, pad_main_deck=False)
        with contextlib.redirect_stdout(io.StringIO()):
            return engine.enumerate_from_hand(HAND)
    finally:
        ce.MAX_DEPTH, ce.MAX_PATHS = original


def ritual_summoned(terminals):
    return [t for t in terminals if RITUAL_MONSTER in codes(t.board_state.player0.monsters)]


class TestRitualSummon:
    """The Ritual Summon is found, with every legal set of tributes."""

    def test_ritual_monster_reaches_the_field(self, terminals):
        assert ritual_summoned(terminals), "no end board has the Ritual Monster on the field"

    def test_both_tribute_selections_are_explored(self, terminals):
        """Tribute the Level 4 alone, or the Level 3 and Level 2 together."""
        tributes = {
            tuple(sorted(set(codes(t.board_state.player0.graveyard)) - {RITUAL_SPELL}))
            for t in ritual_summoned(terminals)
        }

        assert tributes == {(LEVEL_4,), tuple(sorted((LEVEL_3, LEVEL_2)))}

    def test_ritual_spell_goes_to_the_graveyard(self, terminals):
        for terminal in ritual_summoned(terminals):
            assert RITUAL_SPELL in codes(terminal.board_state.player0.graveyard)

    def test_sum_selection_is_recorded_in_the_line(self, terminals):
        for terminal in ritual_summoned(terminals):
            assert any(a.action_type == "SELECT_SUM" for a in terminal.action_sequence)
