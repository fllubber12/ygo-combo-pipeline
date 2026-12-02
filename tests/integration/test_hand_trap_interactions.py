"""Engine tests: the opponent's hand traps against the toon_chimera deck, on our turn.

The opponent goes second and controls no cards. Each test sets up one situation, has
the opponent use one hand trap, and checks what the engine does against the card text
in cards.cdb (quoted in each class docstring). Same approach as test_toon_cards.py.

Requires the ygopro-core engine, cards.cdb and YGOPRO_SCRIPTS_PATH.
"""

import pytest

try:
    from ygo_combo.engine.paths import get_library_path, verify_scripts_path
    verify_scripts_path()
    ENGINE_AVAILABLE = get_library_path().exists()
except (ImportError, OSError):
    ENGINE_AVAILABLE = False

pytestmark = pytest.mark.skipif(not ENGINE_AVAILABLE, reason="ygopro-core engine not available")

from ygo_combo.engine.bindings import LOCATION_GRAVE, LOCATION_HAND  # noqa: E402
from ygo_combo.engine.scripted_duel import STATUS_DISABLED, ScriptedDuel  # noqa: E402

# The opponent's hand traps
FUWALOS = 42141493
ASH = 14558127
GHOST_OGRE = 59438930
SKULL_MEISTER = 67750322
VEILER = 97268402
IMPERMANENCE = 10045474
DROLL = 94145021
NIBIRU = 27204311
NIBIRU_TOKEN = 27204312

# Our deck
PERFECT_WORLD = 7293697
TABLE_OF_CONTENTS = 89997728
TERRAFORMING = 73628505
BOOKMARK = 91500017
RABBIT = 45536531
COMIC_CAT = 72921536
EVIL_BOX = 8915275
MIND_SCAN = 34298391
TOON_TERROR = 53094821
GAZELLE = 23076639
MIRROR_SWORDKNIGHT = 28954097
BIG_WINGED_BERFOMET = 55461744
CORNFIELD_COATL = 92565383
MASK_MASTER = 44694191
FACELESS_MAGE = 34314989
NIGHTMARE_APPRENTICE = 58143852
CHIMERA_FUSION = 63136489
BERFOMET_KING = 69601012
CHIMERA_KING = 1769875

DECK = [PERFECT_WORLD, PERFECT_WORLD, EVIL_BOX, COMIC_CAT, TOON_TERROR, MIND_SCAN, RABBIT,
        GAZELLE, MIRROR_SWORDKNIGHT, BIG_WINGED_BERFOMET, CORNFIELD_COATL, MASK_MASTER,
        CHIMERA_FUSION, FACELESS_MAGE, BOOKMARK]
FUSIONS = [BERFOMET_KING, CHIMERA_KING]
OPPONENT_DECK = [TERRAFORMING] * 8      # what the opponent draws; none of it can be used on our turn


@pytest.fixture(scope="module")
def lib():
    from ygo_combo.engine.interface import init_card_database, load_library, set_lib

    if not init_card_database():
        pytest.skip("Could not initialize card database")
    library = load_library()
    set_lib(library)
    return library


@pytest.fixture
def duel(lib):
    """Factory for scripted duels that are destroyed after the test."""
    made = []

    def make(p0=None, p1=None):
        p0 = dict(p0 or {})
        p0.setdefault("deck", DECK)
        p0.setdefault("extra", FUSIONS)
        p1 = dict(p1 or {})
        p1.setdefault("deck", OPPONENT_DECK)
        scripted = ScriptedDuel(lib, p0=p0, p1=p1)
        made.append(scripted)
        return scripted

    yield make
    for scripted in made:
        scripted.close()


def fuse(d, fusion, *materials):
    """Activate Chimera Fusion from the hand for this Fusion Monster with these materials."""
    d.activate(CHIMERA_FUSION, loc=LOCATION_HAND)
    d.select(fusion)
    d.select(*materials)


class TestMulcharmyFuwalos:
    """If you control no cards (Quick Effect): You can discard this card; apply these
    effects this turn. - Each time your opponent Special Summons a monster(s) from the
    Deck and/or Extra Deck, immediately draw 1 card. [...]"""

    def test_the_opponent_draws_when_we_summon_from_the_deck(self, duel):
        d = duel(p0={"hand": [MIRROR_SWORDKNIGHT]}, p1={"hand": [FUWALOS]})
        d.summon(MIRROR_SWORDKNIGHT)
        d.chain(FUWALOS, player=1)
        d.activate(MIRROR_SWORDKNIGHT)
        d.select(CORNFIELD_COATL)
        d.settle()

        assert d.codes(1, "graveyard") == [FUWALOS]
        assert len(d.codes(1, "hand")) == 1

    def test_the_opponent_draws_for_a_fusion_summon(self, duel):
        d = duel(p0={"hand": [CHIMERA_FUSION, GAZELLE, BIG_WINGED_BERFOMET, MIRROR_SWORDKNIGHT]},
                 p1={"hand": [FUWALOS]})
        d.summon(MIRROR_SWORDKNIGHT)
        d.chain(FUWALOS, player=1)
        fuse(d, CHIMERA_KING, GAZELLE, BIG_WINGED_BERFOMET)
        d.settle()

        assert CHIMERA_KING in d.codes(0, "monsters")
        assert len(d.codes(1, "hand")) == 1

    def test_no_draw_for_a_normal_summon(self, duel):
        d = duel(p0={"hand": [MIRROR_SWORDKNIGHT, GAZELLE]}, p1={"hand": [FUWALOS]})
        d.summon(GAZELLE)
        d.no()                           # Gazelle's search, declined
        d.chain(FUWALOS, player=1)
        d.settle()

        assert d.codes(1, "hand") == []

    def test_our_ash_blossom_can_negate_it(self, duel):
        d = duel(p0={"hand": [MIRROR_SWORDKNIGHT, ASH]}, p1={"hand": [FUWALOS]})
        d.summon(MIRROR_SWORDKNIGHT)
        d.chain(FUWALOS, player=1)
        d.chain(ASH, player=0)
        d.activate(MIRROR_SWORDKNIGHT)
        d.select(CORNFIELD_COATL)
        d.settle()

        assert d.codes(0, "graveyard") == sorted([ASH, MIRROR_SWORDKNIGHT])
        assert d.codes(1, "hand") == []


class TestGhostOgre:
    """When a monster on the field activates its effect, or when a Spell/Trap that is
    already face-up on the field activates its effect (Quick Effect): You can send
    this card from your hand or field to the GY; destroy that card on the field."""

    def test_destroys_toon_world_when_it_searches(self, duel):
        d = duel(p0={"field": PERFECT_WORLD}, p1={"hand": [GHOST_OGRE]})
        d.activate(PERFECT_WORLD)
        d.chain(GHOST_OGRE, player=1)
        d.settle()

        assert d.codes(0, "spells") == []
        assert PERFECT_WORLD in d.codes(0, "graveyard")
        assert d.codes(0, "hand") == []

    def test_toon_bookmark_in_the_graveyard_saves_toon_world_and_the_search(self, duel):
        d = duel(p0={"field": PERFECT_WORLD, "graveyard": [BOOKMARK]}, p1={"hand": [GHOST_OGRE]})
        d.activate(PERFECT_WORLD)
        d.chain(GHOST_OGRE, player=1)
        d.yes()                          # banish Bookmark instead
        d.select(RABBIT)
        d.settle()

        assert PERFECT_WORLD in d.codes(0, "spells")
        assert d.codes(0, "banished") == [BOOKMARK]
        assert d.codes(0, "hand") == [RABBIT]

    def test_is_not_offered_when_toon_world_is_activated_from_the_hand(self, duel):
        d = duel(p0={"hand": [PERFECT_WORLD]}, p1={"hand": [GHOST_OGRE]})
        d.activate(PERFECT_WORLD, loc=LOCATION_HAND)

        assert GHOST_OGRE not in d.chain_offers(1)

    def test_destroys_gazelle_but_its_search_still_resolves(self, duel):
        d = duel(p0={"hand": [GAZELLE]}, p1={"hand": [GHOST_OGRE]})
        d.summon(GAZELLE)
        d.yes()                          # Gazelle's search
        d.chain(GHOST_OGRE, player=1)
        d.select(CHIMERA_FUSION)
        d.settle()

        assert d.codes(0, "monsters") == []
        assert d.codes(0, "hand") == [CHIMERA_FUSION]


class TestEffectVeilerAndInfiniteImpermanence:
    """Effect Veiler: During your opponent's Main Phase (Quick Effect): You can send
    this card from your hand to the GY, then target 1 Effect Monster your opponent
    controls; negate the effects of that face-up monster your opponent controls, until
    the end of this turn.
    Infinite Impermanence: Target 1 face-up monster your opponent controls; negate its
    effects (until the end of this turn) [...] If you control no cards, you can
    activate this card from your hand."""

    @pytest.mark.parametrize("hand_trap", [VEILER, IMPERMANENCE])
    def test_negates_gazelles_search(self, duel, hand_trap):
        d = duel(p0={"hand": [GAZELLE]}, p1={"hand": [hand_trap]})
        d.summon(GAZELLE)
        d.yes()                          # Gazelle's search
        d.chain(hand_trap, player=1)
        d.select(GAZELLE)
        d.settle()

        assert d.card(0, "monsters", GAZELLE)["status"] & STATUS_DISABLED
        assert d.codes(0, "hand") == []

    @pytest.mark.parametrize("hand_trap", [VEILER, IMPERMANENCE])
    def test_has_nothing_to_stop_when_chimera_fusion_fuses_from_the_hand(self, duel, hand_trap):
        d = duel(p0={"hand": [CHIMERA_FUSION, GAZELLE, BIG_WINGED_BERFOMET]}, p1={"hand": [hand_trap]})
        d.activate(CHIMERA_FUSION, loc=LOCATION_HAND)

        assert hand_trap not in d.chain_offers(1)

    @pytest.mark.parametrize("hand_trap", [VEILER, IMPERMANENCE])
    def test_toon_world_lets_a_toon_monster_dodge_it(self, duel, hand_trap):
        d = duel(p0={"field": PERFECT_WORLD, "hand": [RABBIT]}, p1={"hand": [hand_trap]})
        d.summon(RABBIT)
        d.chain(hand_trap, player=1)
        d.select(RABBIT)
        d.yes()                          # Perfect World: banish Rabbit until this resolves
        d.select(RABBIT)
        d.settle()

        assert not d.card(0, "monsters", RABBIT)["status"] & STATUS_DISABLED


class TestDrollAndLockBird:
    """If a card(s) is added from the Main Deck to your opponent's hand, except during
    the Draw Phase (Quick Effect): You can send this card from your hand to the GY;
    for the rest of this turn, cards cannot be added from either player's Main Deck to
    the hand."""

    def test_after_the_first_search_nothing_more_is_added(self, duel):
        d = duel(p0={"field": PERFECT_WORLD, "hand": [GAZELLE]}, p1={"hand": [DROLL]})
        d.activate(PERFECT_WORLD)
        d.select(RABBIT)
        d.chain(DROLL, player=1)
        d.summon(GAZELLE)
        d.settle()

        assert d.codes(0, "hand") == [RABBIT]
        assert CHIMERA_FUSION not in d.codes(0, "hand")

    def test_is_not_offered_before_a_card_is_added(self, duel):
        d = duel(p0={"hand": [MIRROR_SWORDKNIGHT]}, p1={"hand": [DROLL]})
        d.summon(MIRROR_SWORDKNIGHT)

        assert DROLL not in d.chain_offers(1)


class TestSkullMeister:
    """When a card effect is activated in your opponent's GY (Quick Effect): You can
    send this card from your hand to the GY; negate that effect."""

    def test_negates_chimera_fusions_graveyard_effect(self, duel):
        d = duel(p0={"monsters": [BERFOMET_KING], "graveyard": [CHIMERA_FUSION]},
                 p1={"hand": [SKULL_MEISTER]})
        d.activate(CHIMERA_FUSION, loc=LOCATION_GRAVE)
        d.option(0)
        d.chain(SKULL_MEISTER, player=1)
        d.settle()

        assert d.codes(0, "hand") == []
        assert d.codes(0, "graveyard") == [CHIMERA_FUSION]

    def test_is_not_offered_against_an_effect_on_the_field(self, duel):
        d = duel(p0={"field": PERFECT_WORLD}, p1={"hand": [SKULL_MEISTER]})
        d.activate(PERFECT_WORLD)

        assert SKULL_MEISTER not in d.chain_offers(1)


class TestAshBlossom:
    """When a card or effect is activated that includes any of these effects (Quick
    Effect): You can discard this card; negate that effect. - Add a card(s) from the
    Deck to the hand. - Special Summon a Monster Card(s) from the Deck. - Send a
    card(s) from the Deck to the GY."""

    def test_is_not_offered_against_a_fusion_summon_by_chimera_fusion(self, duel):
        d = duel(p0={"hand": [CHIMERA_FUSION, GAZELLE, BIG_WINGED_BERFOMET]}, p1={"hand": [ASH]})
        d.activate(CHIMERA_FUSION, loc=LOCATION_HAND)

        assert ASH not in d.chain_offers(1)

    def test_mind_scan_declaring_it_lets_the_search_through(self, duel):
        d = duel(p0={"field": PERFECT_WORLD, "monsters": [RABBIT], "spells": [MIND_SCAN]},
                 p1={"hand": [ASH]})
        d.activate(MIND_SCAN)
        d.announce(ASH)
        d.no()                           # Perfect World asks before Mind Scan resolves
        d.activate(PERFECT_WORLD)
        d.chain(ASH, player=1)
        d.no()                           # Perfect World asks before Ash Blossom resolves
        d.select(EVIL_BOX)
        d.settle()

        assert d.codes(0, "hand") == [EVIL_BOX]
        assert d.codes(1, "graveyard") == [ASH]

    def test_without_mind_scan_it_stops_the_search(self, duel):
        d = duel(p0={"field": PERFECT_WORLD}, p1={"hand": [ASH]})
        d.activate(PERFECT_WORLD)
        d.chain(ASH, player=1)
        d.settle()

        assert d.codes(0, "hand") == []


class TestNibiru:
    """During the Main Phase, if your opponent Normal or Special Summoned 5 or more
    monsters this turn (Quick Effect): You can Tribute as many face-up monsters on the
    field as possible, and if you do, Special Summon this card from your hand, then
    Special Summon 1 "Primal Being Token" [...] to your opponent's field."""

    HAND = [GAZELLE, NIGHTMARE_APPRENTICE, CHIMERA_FUSION, BIG_WINGED_BERFOMET, MIRROR_SWORDKNIGHT]

    def four_summons(self, d):
        """Gazelle, Nightmare Apprentice, Chimera the King, and Swordknight revived by Berfomet."""
        d.summon(GAZELLE)
        d.no()                           # Gazelle's search, declined
        d.special_summon(NIGHTMARE_APPRENTICE)
        d.select(MIRROR_SWORDKNIGHT)     # the discard
        d.no()                           # Nightmare Apprentice's search, declined
        fuse(d, CHIMERA_KING, GAZELLE, BIG_WINGED_BERFOMET)
        d.chain(BIG_WINGED_BERFOMET)
        d.select(MIRROR_SWORDKNIGHT)     # Berfomet's target in the GY

    def test_is_not_offered_after_four_summons(self, duel):
        d = duel(p0={"hand": self.HAND}, p1={"hand": [NIBIRU, ASH]})
        self.four_summons(d)
        d.settle()

        assert sorted(d.codes(0, "monsters")) == sorted([NIGHTMARE_APPRENTICE, CHIMERA_KING, MIRROR_SWORDKNIGHT])
        d.activate(MIRROR_SWORDKNIGHT)   # would summon a fifth monster from the Deck
        assert d.chain_offers(1) == [ASH]

    def test_after_the_fifth_it_tributes_every_monster_and_leaves_a_token(self, duel):
        d = duel(p0={"hand": self.HAND}, p1={"hand": [NIBIRU]})
        self.four_summons(d)
        d.settle()
        d.activate(MIRROR_SWORDKNIGHT)
        d.select(CORNFIELD_COATL)        # the fifth summon
        d.chain(NIBIRU, player=1)
        d.settle()

        assert d.codes(1, "monsters") == [NIBIRU]
        assert d.codes(0, "monsters") == [NIBIRU_TOKEN]
