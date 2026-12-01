"""Engine tests: the enumerator finds plays that depend on how it drives the engine.

Three things a combo line needs that are decided by the enumerator rather than by
the card scripts:

- Master Rule 5 duels, so a Link Monster can be summoned to an Extra Monster Zone.
- Simultaneous optional trigger effects (the engine offers them in a chain
  prompt), so a Fusion Summon keeps the effects of its materials.
- Setting a Trap from the hand, so it can be part of the end board.

Card data was read from cards.cdb:
- Funny Dark Rabbit (45536531) and Comic Cat (72921536): Effect Monsters; Rabbit
  grants an extra Normal Summon of a monster that mentions "Toon World".
- Proxy F Magician (12450071): Link-2, "2 Effect Monsters".
- Chimera Fusion (63136489), Gazelle the King of Mythical Claws (23076639, Beast),
  Big-Winged Berfomet (55461744, Fiend), Mirror Swordknight (28954097, Illusion),
  Berfomet the Mythical King of Phantom Beasts (69601012).
- Toon Terror (53094821): Counter Trap.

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

HOLACTIE = 10000040              # cannot be played: filler for the hand and deck
RABBIT, COMIC_CAT, PROXY_F = 45536531, 72921536, 12450071
CHIMERA_FUSION, GAZELLE, BIG_WINGED_BERFOMET = 63136489, 23076639, 55461744
MIRROR_SWORDKNIGHT, BERFOMET_KING = 28954097, 69601012
TOON_TERROR = 53094821


@pytest.fixture(scope="module")
def enumerate_hand():
    """Return a function that enumerates one hand against a small deck."""
    import ygo_combo.combo_enumeration as ce
    from ygo_combo.combo_enumeration import EnumerationEngine
    from ygo_combo.engine.interface import init_card_database, load_library, set_lib

    if not init_card_database():
        pytest.skip("Could not initialize card database")
    lib = load_library()
    set_lib(lib)

    def run(hand, deck, extra, max_depth=22, max_paths=4000):
        original = (ce.MAX_DEPTH, ce.MAX_PATHS)
        ce.MAX_DEPTH, ce.MAX_PATHS = max_depth, max_paths
        try:
            engine = EnumerationEngine(lib, deck + [HOLACTIE] * 10, extra, verbose=False,
                                       pad_main_deck=False)
            with contextlib.redirect_stdout(io.StringIO()):
                return engine.enumerate_from_hand(hand + [HOLACTIE] * (5 - len(hand)))
        finally:
            ce.MAX_DEPTH, ce.MAX_PATHS = original

    return run


def codes(zone):
    return sorted(card.code for card in zone)


class TestLinkSummonUnderMasterRule5:
    def test_link_monster_reaches_the_field(self, enumerate_hand):
        terminals = enumerate_hand([RABBIT, COMIC_CAT], deck=[], extra=[PROXY_F])

        boards = [codes(t.board_state.player0.monsters) for t in terminals]

        assert [PROXY_F] in boards

    def test_it_is_placed_in_an_extra_monster_zone(self, enumerate_hand):
        terminals = enumerate_hand([RABBIT, COMIC_CAT], deck=[], extra=[PROXY_F])

        lines = [t for t in terminals if PROXY_F in codes(t.board_state.player0.monsters)]
        zone_picks = {a.response_value for t in lines for a in t.action_sequence
                      if a.action_type == "SELECT_PLACE"}

        assert "zone_04_5" in zone_picks


class TestSimultaneousTriggers:
    """Chimera Fusion with Gazelle and Big-Winged Berfomet: the Fusion Monster's
    "send 1 monster from the Deck to the GY" and Gazelle's "add 1 Illusion monster"
    trigger together."""

    @pytest.fixture(scope="class")
    def terminals(self, enumerate_hand):
        return enumerate_hand([CHIMERA_FUSION, GAZELLE, BIG_WINGED_BERFOMET],
                              deck=[MIRROR_SWORDKNIGHT, MIRROR_SWORDKNIGHT], extra=[BERFOMET_KING])

    def fused(self, terminals):
        return [t for t in terminals if BERFOMET_KING in codes(t.board_state.player0.monsters)]

    def test_fusion_summon_is_found(self, terminals):
        assert self.fused(terminals)

    def test_material_trigger_resolves(self, terminals):
        """Gazelle adds Mirror Swordknight to the hand."""
        assert any(MIRROR_SWORDKNIGHT in codes(t.board_state.player0.hand)
                   for t in self.fused(terminals))

    def test_both_triggers_resolve_in_one_line(self, terminals):
        """One Swordknight is added by Gazelle, the other sent to the GY by the Fusion."""
        assert any(MIRROR_SWORDKNIGHT in codes(t.board_state.player0.hand)
                   and MIRROR_SWORDKNIGHT in codes(t.board_state.player0.graveyard)
                   for t in self.fused(terminals))

    def test_triggers_can_also_be_declined(self, terminals):
        assert any(MIRROR_SWORDKNIGHT not in codes(t.board_state.player0.hand)
                   and MIRROR_SWORDKNIGHT not in codes(t.board_state.player0.graveyard)
                   for t in self.fused(terminals))

    def test_trigger_choices_are_recorded_in_the_line(self, terminals):
        assert any(a.action_type == "CHAIN" for t in self.fused(terminals)
                   for a in t.action_sequence)


class TestSettingTraps:
    def test_trap_in_hand_can_end_up_set(self, enumerate_hand):
        terminals = enumerate_hand([TOON_TERROR], deck=[], extra=[], max_depth=6)

        boards = [codes(t.board_state.player0.spells) for t in terminals]

        assert [TOON_TERROR] in boards
        assert [] in boards              # and passing without setting it is still a line
