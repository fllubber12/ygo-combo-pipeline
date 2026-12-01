"""Engine tests: cards being considered for the toon_chimera deck do what their text says.

These cards are not in the imported decklist. They are candidates for other builds of
the deck: Nightmare Apprentice as engine, and three Fiend hand traps that double as
Chimera Fusion material. Same approach as test_chimera_cards.py: one situation and
one line per test, checked against the card text in cards.cdb (quoted in each class
docstring).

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

NIGHTMARE_APPRENTICE = 58143852  # Illusion, Level 6
SKULL_MEISTER = 67750322         # Fiend, Level 4
MULTIPLYING_KURIBOH = 14965712   # Fiend, Level 1, 300 ATK / 200 DEF
DETONATING_KURIBOH = 46789706    # Fiend, Level 1, 300 ATK / 200 DEF

GAZELLE = 23076639               # Beast, Level 4
MIRROR_SWORDKNIGHT = 28954097    # Illusion, Level 4
BIG_WINGED_BERFOMET = 55461744   # Fiend, Level 5
CORNFIELD_COATL = 92565383       # Illusion, Level 4
MASK_MASTER = 44694191           # Illusion, Level 8
CHIMERA_FUSION = 63136489
FACELESS_MAGE = 34314989         # Illusion, Level 4
RABBIT = 45536531                # Beast, Level 4
COMIC_CAT = 72921536             # Beast, Level 1
TERRAFORMING = 73628505
PERFECT_WORLD = 7293697

BERFOMET_KING = 69601012         # 2 monsters with different Types (Beast, Fiend, or Illusion)
CHIMERA_KING = 1769875           # 1 Beast monster + 1 Fiend monster
FUSIONS = [BERFOMET_KING, CHIMERA_KING]

DECK = [GAZELLE, MIRROR_SWORDKNIGHT, BIG_WINGED_BERFOMET, CORNFIELD_COATL, MASK_MASTER,
        CHIMERA_FUSION, FACELESS_MAGE, COMIC_CAT, RABBIT, TERRAFORMING]
OPPONENT_DECK = [PERFECT_WORLD] * 6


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


def opponent_activates_rabbit(d):
    """Pass to the opponent, who Normal Summons Funny Dark Rabbit and activates it."""
    d.pass_turn()
    d.summon(RABBIT)
    d.activate(RABBIT)


def rabbit_resolves(d):
    """Funny Dark Rabbit resolves: its controller places Perfect World from the Deck."""
    d.select(PERFECT_WORLD)
    d.option(1)                          # place it on the field


class TestNightmareApprentice:
    """You can Special Summon this card (from your hand) by discarding 1 card. You can
    only Special Summon "Nightmare Apprentice" once per turn this way. If this card
    battles a monster, neither can be destroyed by that battle. If this card is Normal
    or Special Summoned: You can add 1 Illusion monster from your Deck to your hand,
    except "Nightmare Apprentice". You can only use this effect of "Nightmare
    Apprentice" once per turn."""

    def special_summon(self, d, discard):
        d.special_summon(NIGHTMARE_APPRENTICE)
        d.select(discard)
        d.yes()

    def test_discards_a_card_to_summon_itself_and_searches_an_illusion(self, duel):
        d = duel(p0={"hand": [NIGHTMARE_APPRENTICE, TERRAFORMING],
                     "deck": DECK + [NIGHTMARE_APPRENTICE]})
        self.special_summon(d, TERRAFORMING)
        assert set(d.select_offers()) == {MIRROR_SWORDKNIGHT, CORNFIELD_COATL, MASK_MASTER, FACELESS_MAGE}
        d.select(MIRROR_SWORDKNIGHT)
        d.settle()

        assert d.codes(0, "monsters") == [NIGHTMARE_APPRENTICE]
        assert d.codes(0, "graveyard") == [TERRAFORMING]
        assert d.codes(0, "hand") == [MIRROR_SWORDKNIGHT]

    def test_cannot_summon_itself_with_nothing_to_discard(self, duel):
        d = duel(p0={"hand": [NIGHTMARE_APPRENTICE]})

        assert NIGHTMARE_APPRENTICE not in [c["code"] for c in d.idle().data["spsummon"]]

    def test_leaves_the_normal_summon_for_the_card_it_searched(self, duel):
        d = duel(p0={"hand": [NIGHTMARE_APPRENTICE, TERRAFORMING]})
        self.special_summon(d, TERRAFORMING)
        d.select(MIRROR_SWORDKNIGHT)
        d.summon(MIRROR_SWORDKNIGHT)
        d.settle()

        assert d.codes(0, "monsters") == sorted([NIGHTMARE_APPRENTICE, MIRROR_SWORDKNIGHT])

    def test_only_one_summons_itself_per_turn(self, duel):
        d = duel(p0={"hand": [NIGHTMARE_APPRENTICE, NIGHTMARE_APPRENTICE, TERRAFORMING, RABBIT]})
        self.special_summon(d, TERRAFORMING)
        d.select(MIRROR_SWORDKNIGHT)

        assert NIGHTMARE_APPRENTICE not in [c["code"] for c in d.idle().data["spsummon"]]

    def test_is_an_illusion_material_for_chimera_fusion(self, duel):
        d = duel(p0={"hand": [CHIMERA_FUSION], "monsters": [NIGHTMARE_APPRENTICE, GAZELLE]})
        fuse(d, BERFOMET_KING, NIGHTMARE_APPRENTICE, GAZELLE)
        d.settle()

        assert d.codes(0, "monsters") == [BERFOMET_KING]


class TestSkullMeister:
    """When a card effect is activated in your opponent's GY (Quick Effect): You can
    send this card from your hand to the GY; negate that effect."""

    def test_negates_an_effect_activated_in_the_opponents_graveyard(self, duel):
        d = duel(p0={"hand": [SKULL_MEISTER]},
                 p1={"graveyard": [MASK_MASTER, TERRAFORMING]})
        d.pass_turn()
        d.activate(MASK_MASTER, loc=LOCATION_GRAVE)
        d.select(TERRAFORMING)
        d.chain(SKULL_MEISTER, player=0)
        d.settle()

        assert d.codes(0, "graveyard") == [SKULL_MEISTER]
        assert d.happened("CHAIN_DISABLED")
        assert d.codes(1, "monsters") == []
        assert d.codes(1, "graveyard") == [MASK_MASTER]

    def test_not_offered_against_an_effect_activated_on_the_field(self, duel):
        d = duel(p0={"hand": [SKULL_MEISTER]}, p1={"hand": [RABBIT]})
        opponent_activates_rabbit(d)

        assert SKULL_MEISTER not in d.chain_offers(0)

    def test_is_a_fiend_material_for_chimera_fusion(self, duel):
        d = duel(p0={"hand": [CHIMERA_FUSION, SKULL_MEISTER], "monsters": [GAZELLE]})
        fuse(d, CHIMERA_KING, GAZELLE, SKULL_MEISTER)
        d.settle()

        assert d.codes(0, "monsters") == [CHIMERA_KING]


class TestMultiplyingKuriboh:
    """When your opponent activates a monster effect, or an opponent's monster
    declares an attack (Quick Effect): You can Special Summon this card from your
    hand. You can only use this effect of "Multiplying Kuriboh!" once per turn. Once
    per turn, when your opponent activates a monster effect on the field, or during
    damage calculation, when an opponent's monster attacks (Quick Effect): You can add
    to your hand, or Special Summon, 1 "Dark Magician" or 1 monster with 300 ATK/200
    DEF from your Deck or GY, then you can change that opponent's monster's ATK to 0."""

    def test_summons_itself_when_the_opponent_activates_a_monster_effect(self, duel):
        d = duel(p0={"hand": [MULTIPLYING_KURIBOH]}, p1={"hand": [RABBIT]})
        opponent_activates_rabbit(d)
        d.chain(MULTIPLYING_KURIBOH, player=0)
        rabbit_resolves(d)               # summoning Kuriboh does not stop the Rabbit
        d.settle()

        assert d.codes(0, "monsters") == [MULTIPLYING_KURIBOH]
        assert d.codes(1, "spells") == [PERFECT_WORLD]

    def test_is_not_usable_on_my_own_turn(self, duel):
        d = duel(p0={"hand": [MULTIPLYING_KURIBOH, RABBIT], "deck": DECK + [PERFECT_WORLD]})
        d.summon(RABBIT)
        d.activate(RABBIT)

        assert MULTIPLYING_KURIBOH not in d.chain_offers(0)

    def test_on_the_field_it_summons_a_300_200_monster_and_drops_the_attack(self, duel):
        d = duel(p0={"monsters": [MULTIPLYING_KURIBOH], "deck": DECK + [DETONATING_KURIBOH]},
                 p1={"hand": [RABBIT]})
        opponent_activates_rabbit(d)
        d.chain(MULTIPLYING_KURIBOH, player=0)
        assert d.select_offers() == [DETONATING_KURIBOH]
        d.select(DETONATING_KURIBOH)
        d.option(1)                      # Special Summon it
        d.yes()                          # change the Rabbit's ATK to 0
        rabbit_resolves(d)
        d.settle()

        assert d.codes(0, "monsters") == sorted([MULTIPLYING_KURIBOH, DETONATING_KURIBOH])
        assert d.card(1, "monsters", RABBIT)["attack"] == 0

    def test_or_adds_it_to_the_hand(self, duel):
        d = duel(p0={"monsters": [MULTIPLYING_KURIBOH], "graveyard": [DETONATING_KURIBOH]},
                 p1={"hand": [RABBIT]})
        opponent_activates_rabbit(d)
        d.chain(MULTIPLYING_KURIBOH, player=0)
        d.select(DETONATING_KURIBOH)     # from the GY this time
        d.option(0)                      # add it to the hand
        d.no()                           # leave the Rabbit's ATK alone
        rabbit_resolves(d)
        d.settle()

        assert d.codes(0, "hand") == [DETONATING_KURIBOH]
        assert d.card(1, "monsters", RABBIT)["attack"] > 0

    def test_is_a_fiend_material_for_chimera_fusion(self, duel):
        d = duel(p0={"hand": [CHIMERA_FUSION, MULTIPLYING_KURIBOH], "monsters": [GAZELLE]})
        fuse(d, CHIMERA_KING, GAZELLE, MULTIPLYING_KURIBOH)
        d.settle()

        assert d.codes(0, "monsters") == [CHIMERA_KING]


class TestDetonatingKuriboh:
    """If a "Kuriboh" Monster Card is on the field: You can Special Summon this card
    from your hand. When your opponent activates a monster effect on the field (Quick
    Effect): You can equip this card you control to that opponent's monster as an
    Equip Spell with the following effect.
    - The equipped monster's effects are negated.
    You can only use each effect of "Detonating Kuriboh" once per turn."""

    def test_summons_itself_with_a_kuriboh_on_the_field(self, duel):
        d = duel(p0={"hand": [DETONATING_KURIBOH], "monsters": [MULTIPLYING_KURIBOH]})
        d.activate(DETONATING_KURIBOH, loc=LOCATION_HAND)
        d.settle()

        assert d.codes(0, "monsters") == sorted([MULTIPLYING_KURIBOH, DETONATING_KURIBOH])

    def test_stays_in_the_hand_without_a_kuriboh_on_the_field(self, duel):
        d = duel(p0={"hand": [DETONATING_KURIBOH], "monsters": [GAZELLE]})

        assert not d.can_activate(DETONATING_KURIBOH)

    def test_equips_to_the_opponents_monster_and_negates_it(self, duel):
        d = duel(p0={"monsters": [DETONATING_KURIBOH]}, p1={"hand": [RABBIT]})
        opponent_activates_rabbit(d)
        d.chain(DETONATING_KURIBOH, player=0)
        d.settle()

        assert d.codes(0, "monsters") == []
        assert d.codes(0, "spells") == [DETONATING_KURIBOH]
        assert d.card(1, "monsters", RABBIT)["status"] & STATUS_DISABLED
        assert d.codes(1, "spells") == []             # Rabbit's effect placed nothing

    def test_is_a_fiend_material_for_chimera_fusion(self, duel):
        d = duel(p0={"hand": [CHIMERA_FUSION, DETONATING_KURIBOH], "monsters": [GAZELLE]})
        fuse(d, CHIMERA_KING, GAZELLE, DETONATING_KURIBOH)
        d.settle()

        assert d.codes(0, "monsters") == [CHIMERA_KING]
