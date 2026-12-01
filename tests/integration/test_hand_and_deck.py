"""Engine tests: the duel is built from the hand and deck that were asked for.

Requires the ygopro-core engine, cards.cdb and YGOPRO_SCRIPTS_PATH.
"""

import contextlib
import io

import pytest

try:
    from src.ygo_combo.engine.paths import get_library_path, verify_scripts_path
    verify_scripts_path()
    ENGINE_AVAILABLE = get_library_path().exists()
except (OSError, ImportError, FileNotFoundError):
    ENGINE_AVAILABLE = False

pytestmark = pytest.mark.skipif(not ENGINE_AVAILABLE, reason="ygopro-core engine not available")

HOLACTIE = 10000040  # Filler card used throughout the test suite
BRICK_HAND = [HOLACTIE] * 5


@pytest.fixture(scope="module")
def engine_setup():
    """Initialize the engine once and return the locked library deck lists."""
    from src.ygo_combo.engine.duel_factory import get_deck_lists, load_locked_library
    from src.ygo_combo.engine.interface import init_card_database, load_library, set_lib

    if not init_card_database():
        pytest.skip("Could not initialize card database")
    lib = load_library()
    set_lib(lib)
    main_deck, extra_deck = get_deck_lists(load_locked_library())
    return {"lib": lib, "main_deck": main_deck, "extra_deck": extra_deck}


def codes(zone):
    """Passcodes of the cards in a captured zone."""
    return sorted(card.code for card in zone)


class TestBoardCaptureUsesStartingHand:
    """Terminal boards must be captured from the hand that was enumerated."""

    def test_brick_hand_is_captured_as_dealt(self, engine_setup):
        """A hand with nothing to play ends with exactly that hand still in hand."""
        import src.ygo_combo.combo_enumeration as ce
        from src.ygo_combo.combo_enumeration import EnumerationEngine

        original = (ce.MAX_DEPTH, ce.MAX_PATHS)
        ce.MAX_DEPTH, ce.MAX_PATHS = 6, 50
        try:
            engine = EnumerationEngine(
                engine_setup["lib"], engine_setup["main_deck"], engine_setup["extra_deck"],
                verbose=False,
            )
            with contextlib.redirect_stdout(io.StringIO()):
                terminals = engine.enumerate_from_hand(BRICK_HAND)
        finally:
            ce.MAX_DEPTH, ce.MAX_PATHS = original

        captured = [t for t in terminals if t.board_state]
        assert captured, "expected at least one terminal with a captured board"
        for terminal in captured:
            assert codes(terminal.board_state.player0.hand) == sorted(BRICK_HAND)


class TestCreateDuelDeck:
    """create_duel puts the requested cards in the deck."""

    def _deck_count(self, lib, duel):
        from src.ygo_combo.engine.bindings import LOCATION_DECK
        return lib.OCG_DuelQueryCount(duel, 0, LOCATION_DECK)

    def test_main_deck_is_padded_to_forty_by_default(self, engine_setup):
        from src.ygo_combo.engine.duel_factory import create_duel

        lib = engine_setup["lib"]
        duel = create_duel(lib, [HOLACTIE] * 7, [], starting_hand=BRICK_HAND)
        try:
            assert self._deck_count(lib, duel) == 40
        finally:
            lib.OCG_DestroyDuel(duel)

    def test_main_deck_is_exact_without_padding(self, engine_setup):
        from src.ygo_combo.engine.duel_factory import create_duel

        lib = engine_setup["lib"]
        duel = create_duel(lib, [HOLACTIE] * 7, [], starting_hand=BRICK_HAND, pad_main_deck=False)
        try:
            assert self._deck_count(lib, duel) == 7
        finally:
            lib.OCG_DestroyDuel(duel)


class TestEnumerateFromHandUsesGivenDeck:
    """enumerate_from_hand builds the duel from the deck it is given."""

    def _extra_deck_codes(self, **kwargs):
        from src.ygo_combo.combo_enumeration import enumerate_from_hand

        with contextlib.redirect_stdout(io.StringIO()):
            result = enumerate_from_hand(
                hand=tuple(BRICK_HAND), max_depth=6, max_paths=50, include_traces=True, **kwargs,
            )
        boards = [t["board_state"] for t in result.get("action_traces", []) if t["board_state"]]
        assert boards, "expected at least one captured terminal board"
        return [sorted(card["code"] for card in board["player0"]["extra"]) for board in boards]

    def test_explicit_extra_deck_is_used(self, engine_setup):
        extra = engine_setup["extra_deck"][:2]

        for captured in self._extra_deck_codes(deck=[HOLACTIE] * 35, extra_deck=extra):
            assert captured == sorted(extra)

    def test_explicit_deck_without_extra_deck_has_empty_extra_deck(self, engine_setup):
        for captured in self._extra_deck_codes(deck=[HOLACTIE] * 35):
            assert captured == []

    def test_no_deck_uses_locked_library(self, engine_setup):
        for captured in self._extra_deck_codes():
            assert captured == sorted(engine_setup["extra_deck"])
