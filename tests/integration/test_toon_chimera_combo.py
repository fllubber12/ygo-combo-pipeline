"""Engine test: the published one-card Mirror Swordknight line of the toon_chimera deck.

The line is the one described in the "Chimera Toons" deck primer on YGOPRODeck
(https://ygoprodeck.com/deck/chimera-toons-744743, read 2026-12-01), played here
with the deck in config/toon_chimera_deck.json. That list plays Toon Terror where
the primer mentions Toon Briefcase as the alternative. The opening hand is Mirror
Swordknight and four hand traps that take no part in the line.

It exercises, in one duel: three simultaneous triggers on a Fusion Summon, Toon
World the Perfect World banishing a Toon monster before another effect resolves so
that its once-per-turn effect can be used again, replacing a Field Spell with a
second copy, and returning cards from the Graveyard to the Deck to search them again.

Requires the ygopro-core engine, cards.cdb and YGOPRO_SCRIPTS_PATH.
"""

from pathlib import Path

import pytest

try:
    from ygo_combo.engine.paths import get_library_path, verify_scripts_path
    verify_scripts_path()
    ENGINE_AVAILABLE = get_library_path().exists()
except (ImportError, OSError):
    ENGINE_AVAILABLE = False

pytestmark = pytest.mark.skipif(not ENGINE_AVAILABLE, reason="ygopro-core engine not available")

from ygo_combo.engine.bindings import (  # noqa: E402
    LOCATION_GRAVE, LOCATION_HAND, LOCATION_MZONE, LOCATION_SZONE, POS_FACEDOWN, POS_FACEUP,
)
from ygo_combo.engine.duel_factory import load_deck_file, remove_hand_from_deck  # noqa: E402
from ygo_combo.engine.scripted_duel import TYPE_TOON, ScriptedDuel  # noqa: E402

DECK_FILE = Path(__file__).resolve().parents[2] / "config" / "toon_chimera_deck.json"

MIRROR_SWORDKNIGHT, BIG_WINGED_BERFOMET, GAZELLE = 28954097, 55461744, 23076639
CHIMERA_FUSION, BERFOMET_KING = 63136489, 69601012
FACELESS_MAGE, RABBIT, EVIL_BOX = 34314989, 45536531, 8915275
PERFECT_WORLD, BOOKMARK, TOON_TERROR, MIND_SCAN = 7293697, 91500017, 53094821, 34298391
ASH_BLOSSOM, IMPERMANENCE, EFFECT_VEILER = 14558127, 10045474, 97268402
TOON_WORLD, CHIMERA_NAME = 15259703, 4796100
HAND = [MIRROR_SWORDKNIGHT, ASH_BLOSSOM, ASH_BLOSSOM, IMPERMANENCE, EFFECT_VEILER]


@pytest.fixture(scope="module")
def combo():
    """Play the whole line once and return the duel at its end."""
    from ygo_combo.engine.interface import init_card_database, load_library, set_lib

    if not DECK_FILE.exists():
        pytest.skip(f"{DECK_FILE.name} not found")
    if not init_card_database():
        pytest.skip("Could not initialize card database")
    lib = load_library()
    set_lib(lib)
    main_deck, extra_deck = load_deck_file(DECK_FILE)

    d = ScriptedDuel(lib, p0={"hand": HAND, "deck": remove_hand_from_deck(main_deck, HAND),
                              "extra": extra_deck})
    checkpoints = {}

    # Mirror Swordknight: Tribute itself for Big-Winged Berfomet from the Deck
    d.summon(MIRROR_SWORDKNIGHT)
    d.activate(MIRROR_SWORDKNIGHT)
    d.select(BIG_WINGED_BERFOMET)
    # Berfomet: add Gazelle and Chimera Fusion
    d.yes()
    d.select(GAZELLE, CHIMERA_FUSION)
    # Chimera Fusion: Berfomet (field) + Gazelle (hand) into the Fusion Monster
    d.activate(CHIMERA_FUSION, loc=LOCATION_HAND)
    d.select(BERFOMET_KING)
    d.select(BIG_WINGED_BERFOMET, GAZELLE)
    # Chain Link 1 Fusion Monster, 2 Gazelle, 3 Berfomet (targets Mirror Swordknight)
    d.chain(BERFOMET_KING)
    d.chain(GAZELLE)
    d.chain(BIG_WINGED_BERFOMET)
    d.select(MIRROR_SWORDKNIGHT)
    d.select(FACELESS_MAGE)              # Gazelle adds an Illusion monster
    d.select(RABBIT)                     # the Fusion Monster sends a monster to the GY
    d.settle()
    checkpoints["after_fusion"] = (d.codes(0, "monsters"), d.codes(0, "hand"), d.codes(0, "graveyard"))

    # Faceless Mage: add Rabbit from the GY and Special Summon it
    d.activate(FACELESS_MAGE)
    d.option(1)
    d.select(RABBIT)
    d.yes()
    # Rabbit: place Perfect World from the Deck
    d.activate(RABBIT)
    d.select(PERFECT_WORLD)
    d.option(1)
    # Perfect World: add Toon Bookmark
    d.activate(PERFECT_WORLD, loc=LOCATION_SZONE)
    d.select(BOOKMARK)
    # Bookmark: add Evil Box. Rabbit is banished for the resolution and returns.
    d.activate(BOOKMARK)
    d.yes()
    d.select(RABBIT)
    d.select(EVIL_BOX)
    # Evil Box: Special Summon itself and Set Toon Terror
    d.activate(EVIL_BOX, loc=LOCATION_HAND)
    d.yes()
    d.select(TOON_TERROR)
    d.option(1)
    # Evil Box: return Faceless Mage to the Deck; Evil Box is banished for the resolution
    d.activate(EVIL_BOX, loc=LOCATION_MZONE)
    d.select(FACELESS_MAGE)
    d.yes()
    d.select(EVIL_BOX)
    d.settle()
    checkpoints["mage_in_deck"] = FACELESS_MAGE in d.codes(0, "deck")
    # Rabbit again: place the second Perfect World, replacing the first
    d.activate(RABBIT)
    d.select(PERFECT_WORLD)
    d.option(1)
    # Evil Box again: return the first Perfect World to the Deck
    d.activate(EVIL_BOX, loc=LOCATION_MZONE)
    d.select(PERFECT_WORLD)
    d.settle()
    checkpoints["perfect_worlds_in_deck"] = d.codes(0, "deck").count(PERFECT_WORLD)
    # The second Perfect World: add Faceless Mage; Mage places Mind Scan
    d.activate(PERFECT_WORLD, loc=LOCATION_SZONE)
    d.select(FACELESS_MAGE)
    d.activate(FACELESS_MAGE)
    d.option(0)
    d.select(MIND_SCAN)
    # Chimera Fusion returns from the GY and is Set
    d.activate(CHIMERA_FUSION, loc=LOCATION_GRAVE)
    d.option(0)
    d.set_spell(CHIMERA_FUSION)
    d.settle()

    d.checkpoints = checkpoints
    yield d
    d.close()


class TestPublishedMirrorSwordknightLine:
    def test_fusion_step_resolves_all_three_triggers(self, combo):
        monsters, hand, graveyard = combo.checkpoints["after_fusion"]

        assert monsters == sorted([BERFOMET_KING, MIRROR_SWORDKNIGHT])   # revived by Berfomet
        assert FACELESS_MAGE in hand                                     # added by Gazelle
        assert RABBIT in graveyard                                       # sent by the Fusion Monster

    def test_evil_box_returns_cards_to_the_deck_twice_in_one_turn(self, combo):
        assert combo.checkpoints["mage_in_deck"]
        assert combo.checkpoints["perfect_worlds_in_deck"] == 2          # one never left, one returned

    def test_end_board_monsters(self, combo):
        assert combo.codes(0, "monsters") == sorted(
            [BERFOMET_KING, MIRROR_SWORDKNIGHT, RABBIT, EVIL_BOX])

    def test_end_board_spells_and_traps(self, combo):
        spells = {card["code"]: card for card in combo.cards(0, "spells")}

        assert set(spells) == {PERFECT_WORLD, MIND_SCAN, TOON_TERROR, CHIMERA_FUSION}
        assert spells[PERFECT_WORLD]["name"] == TOON_WORLD
        assert spells[MIND_SCAN]["position"] & POS_FACEUP
        assert spells[TOON_TERROR]["position"] & POS_FACEDOWN
        assert spells[CHIMERA_FUSION]["position"] & POS_FACEDOWN

    def test_conditions_for_the_interaction_are_met(self, combo):
        """Mirror Swordknight needs the Chimera name on the field; Toon Terror and Mind
        Scan need a Toon monster."""
        assert combo.card(0, "monsters", BERFOMET_KING)["name"] == CHIMERA_NAME
        assert combo.card(0, "monsters", RABBIT)["type"] & TYPE_TOON
        assert combo.card(0, "monsters", EVIL_BOX)["type"] & TYPE_TOON

    def test_bookmark_is_in_the_graveyard_as_protection(self, combo):
        assert BOOKMARK in combo.codes(0, "graveyard")

    def test_hand_traps_are_untouched(self, combo):
        assert combo.codes(0, "hand") == sorted(HAND[1:])

    def test_each_toon_monster_was_banished_and_returned_once(self, combo):
        for code in (RABBIT, EVIL_BOX):
            assert len([e for e in combo.happened("MOVE", code=code)
                        if e["to"]["loc"] == 0x20]) == 1
        assert combo.codes(0, "banished") == []


# =============================================================================
# The same line, followed through the enumerator's own branches
# =============================================================================

def starts(prefix):
    """Step that matches a branch whose description starts with this text."""
    return lambda description: description.startswith(prefix)


def any_order(*descriptions):
    """Step that is complete once each of these branches has been taken, in any order."""
    return list(descriptions)


ENUMERATOR_LINE = [
    "Normal Summon Mirror Swordknight",
    starts("Activate Mirror Swordknight"),
    "Select Big-Winged Berfomet",
    "Choose: Yes",
    any_order("Select Gazelle the King of Mythical Claws", "Select Chimera Fusion"),
    starts("Activate Chimera Fusion (hand"),
    "Select Berfomet the Mythical King of Phantom Beasts",
    any_order("Select Big-Winged Berfomet", "Select Gazelle the King of Mythical Claws"),
    "Trigger Berfomet the Mythical King of Phantom Beasts",
    "Trigger Gazelle the King of Mythical Claws",
    "Trigger Big-Winged Berfomet",
    "Select Mirror Swordknight",
    "Select Dark-Eyes Illusionist Faceless Mage",
    "Select Funny Dark Rabbit",
    starts("Activate Dark-Eyes Illusionist Faceless Mage"),
    starts("Option 1 "),
    "Select Funny Dark Rabbit",
    "Choose: Yes",
    starts("Activate Funny Dark Rabbit"),
    "Select Toon World the Perfect World",
    starts("Option 1 "),
    starts("Activate Toon World the Perfect World (S/T"),
    "Select Toon Bookmark",
    starts("Activate Toon Bookmark"),
    "Choose: Yes",
    "Select Funny Dark Rabbit",
    "Select Evil Box",
    starts("Activate Evil Box (hand"),
    "Choose: Yes",
    "Select Toon Terror",
    starts("Option 1 "),
    starts("Activate Evil Box (field"),
    "Select Dark-Eyes Illusionist Faceless Mage",
    "Choose: Yes",
    "Select Evil Box",
    starts("Activate Funny Dark Rabbit"),
    "Select Toon World the Perfect World",
    starts("Option 1 "),
    starts("Activate Evil Box (field"),
    "Select Toon World the Perfect World",
    starts("Activate Toon World the Perfect World (S/T"),
    "Select Dark-Eyes Illusionist Faceless Mage",
    starts("Activate Dark-Eyes Illusionist Faceless Mage"),
    starts("Option 0 "),
    "Select Mind Scan",
    starts("Activate Chimera Fusion (GY"),
    starts("Option 0 "),
    "Set Chimera Fusion",
]
AUTOMATIC = {"SELECT_PLACE", "SELECT_POSITION"}


@pytest.fixture(scope="module")
def guided():
    """Follow ENUMERATOR_LINE through the enumerator, taking one branch per decision.

    Every decision the enumerator reaches offers a set of branches; the walk takes
    the one the line names (zones and positions take the first branch) and
    ignores the rest. If the line is not among the branches, the walk stops early.
    """
    import contextlib
    import io

    import ygo_combo.combo_enumeration as ce
    from ygo_combo.combo_enumeration import EnumerationEngine
    from ygo_combo.engine.interface import init_card_database, load_library, set_lib

    if not DECK_FILE.exists():
        pytest.skip(f"{DECK_FILE.name} not found")
    if not init_card_database():
        pytest.skip("Could not initialize card database")
    lib = load_library()
    set_lib(lib)
    main_deck, extra_deck = load_deck_file(DECK_FILE)

    class GuidedEngine(EnumerationEngine):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, **kwargs)
            self.steps = [list(s) if isinstance(s, list) else s for s in ENUMERATOR_LINE]
            self.position = 0
            self.taken_depths = set()
            self.line = []
            self.offered = {}

        def _matches(self, description):
            if self.position >= len(self.steps):
                return False
            step = self.steps[self.position]
            if isinstance(step, list):
                if description not in step:
                    return False
                step.remove(description)
                if not step:
                    self.position += 1
                return True
            matched = step(description) if callable(step) else step == description
            if matched:
                self.position += 1
            return matched

        def _recurse(self, action_history):
            depth = len(action_history)
            action = action_history[-1]
            self.offered.setdefault(depth, []).append(action.description)
            if depth in self.taken_depths:
                return
            if action.action_type not in AUTOMATIC and not self._matches(action.description):
                return
            self.taken_depths.add(depth)
            self.line.append(action.description)
            super()._recurse(action_history)

    original = (ce.MAX_DEPTH, ce.MAX_PATHS)
    ce.MAX_DEPTH, ce.MAX_PATHS = 200, 100000
    try:
        engine = GuidedEngine(lib, remove_hand_from_deck(main_deck, HAND), extra_deck, verbose=False,
                              dedupe_boards=False, dedupe_intermediate=False, pad_main_deck=False)
        with contextlib.redirect_stdout(io.StringIO()):
            engine.enumerate_from_hand(HAND)
    finally:
        ce.MAX_DEPTH, ce.MAX_PATHS = original
    return engine


class TestEnumeratorCanPlayThePublishedLine:
    def test_every_step_is_among_the_enumerators_branches(self, guided):
        stuck_at = len(guided.line) + 1
        assert guided.position == len(guided.steps), (
            f"Stopped at step {guided.position} of {len(guided.steps)} after {guided.line[-3:]}; "
            f"branches offered next: {guided.offered.get(stuck_at)}")

    def test_the_line_ends_on_the_published_board(self, guided):
        end = [t for t in guided.terminals
               if [a.description for a in t.action_sequence[:-1]] == guided.line]
        assert end, "no end board was recorded after the last step"
        board = end[-1].board_state.player0

        assert sorted(c.code for c in board.monsters) == sorted(
            [BERFOMET_KING, MIRROR_SWORDKNIGHT, RABBIT, EVIL_BOX])
        assert sorted(c.code for c in board.spells) == sorted(
            [PERFECT_WORLD, MIND_SCAN, TOON_TERROR, CHIMERA_FUSION])

    def test_the_board_is_scored_with_its_interaction(self, guided):
        from ygo_combo.engine import state
        from ygo_combo.engine.state import BoardSignature, evaluate_board_quality

        end = [t for t in guided.terminals
               if [a.description for a in t.action_sequence[:-1]] == guided.line]
        state.use_evaluation_config(DECK_FILE.with_name("toon_chimera_evaluation.json"))
        try:
            result = evaluate_board_quality(BoardSignature.from_board_state(end[-1].board_state))
        finally:
            state.use_evaluation_config(None)

        assert result["has_boss"] and result["has_interaction"]
        assert result["tier"] == "S"
