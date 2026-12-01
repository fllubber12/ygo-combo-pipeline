"""Engine tests: the Chimera cards of the toon_chimera deck do what their text says.

Same approach as test_toon_cards.py: one situation and one line per test, checked
against the card text in cards.cdb (quoted in each class docstring).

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

CHIMERA_NAME = 4796100           # "Chimera the Flying Mythical Beast"
GAZELLE = 23076639               # Beast, Level 4
MIRROR_SWORDKNIGHT = 28954097    # Illusion, Level 4
BIG_WINGED_BERFOMET = 55461744   # Fiend, Level 5
CORNFIELD_COATL = 92565383       # Illusion, Level 4
MASK_MASTER = 44694191           # Illusion, Level 8
CHIMERA_FUSION = 63136489
FACELESS_MAGE = 34314989         # Illusion, Level 4
RABBIT = 45536531                # Beast, Level 4
COMIC_CAT = 72921536             # Beast, Level 1, 0 ATK
DROLL = 94145021                 # Spellcaster, Level 1
TERRAFORMING = 73628505
PERFECT_WORLD = 7293697
IMPERMANENCE = 10045474
TOON_TERROR = 53094821

RESTRICT = 30138615
GUARDIAN_CHIMERA = 11321089
BERFOMET_KING = 69601012
CHIMERA_KING = 1769875
FUSIONS = [RESTRICT, GUARDIAN_CHIMERA, BERFOMET_KING, CHIMERA_KING]

CHIMERA_DECK = [GAZELLE, MIRROR_SWORDKNIGHT, BIG_WINGED_BERFOMET, CORNFIELD_COATL, MASK_MASTER,
                CHIMERA_FUSION, FACELESS_MAGE, COMIC_CAT, RABBIT, TERRAFORMING]
OPPONENT_DECK = [GAZELLE] * 6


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
        p0.setdefault("deck", CHIMERA_DECK)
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


class TestGazelleTheKingOfMythicalClaws:
    """If this card is Normal or Special Summoned: You can add 1 Level 5 Fiend monster
    or 1 "Chimera Fusion" from your Deck to your hand. If this card is sent to the GY
    as material for a Fusion Summon: You can add 1 Illusion monster from your Deck to
    your hand. You can only use each effect of "Gazelle the King of Mythical Claws"
    once per turn."""

    def test_normal_summon_searches_chimera_fusion_or_a_level_5_fiend(self, duel):
        d = duel(p0={"hand": [GAZELLE]})
        d.summon(GAZELLE)
        d.yes()
        assert set(d.select_offers()) == {CHIMERA_FUSION, BIG_WINGED_BERFOMET}
        d.select(BIG_WINGED_BERFOMET)
        d.settle()

        assert BIG_WINGED_BERFOMET in d.codes(0, "hand")

    def test_as_fusion_material_it_searches_an_illusion_monster(self, duel):
        d = duel(p0={"hand": [CHIMERA_FUSION, FACELESS_MAGE], "monsters": [GAZELLE]})
        fuse(d, BERFOMET_KING, GAZELLE, FACELESS_MAGE)
        d.chain(GAZELLE)
        assert set(d.select_offers()) == {MIRROR_SWORDKNIGHT, CORNFIELD_COATL, MASK_MASTER, FACELESS_MAGE}
        d.select(MIRROR_SWORDKNIGHT)
        d.settle()

        assert MIRROR_SWORDKNIGHT in d.codes(0, "hand")

    def test_summon_search_is_once_per_turn(self, duel):
        d = duel(p0={"hand": [GAZELLE], "monsters": [MIRROR_SWORDKNIGHT],
                     "deck": [GAZELLE, CHIMERA_FUSION, BIG_WINGED_BERFOMET]})
        d.summon(GAZELLE)
        d.yes()
        d.select(CHIMERA_FUSION)
        d.activate(MIRROR_SWORDKNIGHT)
        d.select(GAZELLE)                # the second Gazelle, Special Summoned from the Deck
        d.settle()

        assert d.codes(0, "monsters") == [GAZELLE, GAZELLE]
        assert BIG_WINGED_BERFOMET not in d.codes(0, "hand")
        assert not [e for e in d.happened("CHAINING", code=GAZELLE)][1:]


class TestBigWingedBerfomet:
    """If this card is Normal or Special Summoned: You can add 1 Level 4 Beast monster
    and/or 1 "Chimera Fusion" from your Deck to your hand, also you cannot Special
    Summon monsters from the Extra Deck for the rest of this turn, except Fusion
    Monsters. If this card is sent to the GY as material for a Fusion Summon: You can
    target 1 Illusion monster in your GY; Special Summon it. You can only use each
    effect of "Big-Winged Berfomet" once per turn."""

    def summon_from_deck(self, d):
        d.activate(MIRROR_SWORDKNIGHT)
        d.select(BIG_WINGED_BERFOMET)
        d.yes()

    def test_special_summon_searches_a_beast_and_chimera_fusion(self, duel):
        d = duel(p0={"monsters": [MIRROR_SWORDKNIGHT]})
        self.summon_from_deck(d)
        assert set(d.select_offers()) == {GAZELLE, RABBIT, CHIMERA_FUSION}
        d.select(GAZELLE, CHIMERA_FUSION)
        d.settle()

        assert d.codes(0, "hand") == sorted([GAZELLE, CHIMERA_FUSION])

    def test_locks_the_extra_deck_to_fusion_monsters(self, duel):
        proxy = 12450071
        d = duel(p0={"monsters": [MIRROR_SWORDKNIGHT, RABBIT], "extra": FUSIONS + [proxy]})
        assert proxy in [c["code"] for c in d.idle().data["spsummon"]]

        self.summon_from_deck(d)
        d.select(GAZELLE, CHIMERA_FUSION)

        assert proxy not in [c["code"] for c in d.idle().data["spsummon"]]
        assert d.can_activate(CHIMERA_FUSION)

    def test_as_fusion_material_it_revives_an_illusion_monster(self, duel):
        d = duel(p0={"hand": [CHIMERA_FUSION], "monsters": [GAZELLE, BIG_WINGED_BERFOMET],
                     "graveyard": [CORNFIELD_COATL]})
        fuse(d, CHIMERA_KING, GAZELLE, BIG_WINGED_BERFOMET)
        d.chain(BIG_WINGED_BERFOMET)
        d.select(CORNFIELD_COATL)
        d.settle()

        assert d.codes(0, "monsters") == sorted([CHIMERA_KING, CORNFIELD_COATL])


class TestSimultaneousFusionTriggers:
    """The Fusion Monster and both materials trigger at the same time; all three can
    be activated, in a Chain."""

    def test_all_three_triggers_resolve(self, duel):
        d = duel(p0={"hand": [CHIMERA_FUSION], "monsters": [GAZELLE, BIG_WINGED_BERFOMET],
                     "graveyard": [CORNFIELD_COATL]})
        fuse(d, BERFOMET_KING, GAZELLE, BIG_WINGED_BERFOMET)
        d.chain(BERFOMET_KING)
        d.chain(GAZELLE)
        d.chain(BIG_WINGED_BERFOMET)
        d.select(CORNFIELD_COATL)        # Berfomet's target, chosen on activation
        d.select(MIRROR_SWORDKNIGHT)     # Gazelle adds an Illusion monster
        d.select(MASK_MASTER)            # the Fusion Monster sends a monster to the GY
        d.settle()

        assert d.codes(0, "monsters") == sorted([BERFOMET_KING, CORNFIELD_COATL])
        assert MIRROR_SWORDKNIGHT in d.codes(0, "hand")
        assert MASK_MASTER in d.codes(0, "graveyard")


class TestMirrorSwordknight:
    """(Quick Effect): You can Tribute this card; Special Summon 1 monster from your
    Deck that mentions "Chimera Fusion", except "Mirror Swordknight". When a monster
    your opponent controls activates its effect, while you control "Chimera the Flying
    Mythical Beast" (Quick Effect): You can banish this card from your field or GY;
    negate that effect."""

    def test_tributes_itself_for_a_chimera_fusion_monster_from_the_deck(self, duel):
        d = duel(p0={"monsters": [MIRROR_SWORDKNIGHT]})
        d.activate(MIRROR_SWORDKNIGHT)
        assert set(d.select_offers()) == {GAZELLE, BIG_WINGED_BERFOMET, CORNFIELD_COATL}
        d.select(CORNFIELD_COATL)
        d.settle()

        assert d.codes(0, "monsters") == [CORNFIELD_COATL]
        assert d.codes(0, "graveyard") == [MIRROR_SWORDKNIGHT]

    def test_negates_an_opponents_monster_effect_from_the_graveyard(self, duel):
        d = duel(p0={"monsters": [BERFOMET_KING], "graveyard": [MIRROR_SWORDKNIGHT]},
                 p1={"hand": [RABBIT], "deck": [PERFECT_WORLD] * 5})
        d.pass_turn()
        d.summon(RABBIT)
        d.activate(RABBIT)
        d.chain(MIRROR_SWORDKNIGHT, player=0)
        d.settle()

        assert d.codes(0, "banished") == [MIRROR_SWORDKNIGHT]
        assert d.happened("CHAIN_DISABLED")
        assert d.codes(1, "spells") == []
        assert d.codes(1, "hand") == [PERFECT_WORLD]      # only the card drawn for the turn

    def test_negate_needs_the_chimera_name_on_the_field(self, duel):
        d = duel(p0={"monsters": [GAZELLE], "graveyard": [MIRROR_SWORDKNIGHT]},
                 p1={"hand": [RABBIT], "deck": [PERFECT_WORLD] * 5})
        d.pass_turn()
        d.summon(RABBIT)
        d.activate(RABBIT)

        assert MIRROR_SWORDKNIGHT not in d.chain_offers(0)


class TestCornfieldCoatl:
    """You can discard this card; add 1 monster that mentions "Chimera Fusion" from
    your Deck to your hand, except "Cornfield Coatl". When your opponent activates a
    card or effect that targets a card(s) you control, while you control "Chimera the
    Flying Mythical Beast" (Quick Effect): You can banish this card from your field or
    GY; negate that effect, and if you do, destroy that card."""

    def test_discards_itself_to_search(self, duel):
        d = duel(p0={"hand": [CORNFIELD_COATL]})
        d.activate(CORNFIELD_COATL)
        assert set(d.select_offers()) == {GAZELLE, BIG_WINGED_BERFOMET, MIRROR_SWORDKNIGHT}
        d.select(GAZELLE)
        d.settle()

        assert d.codes(0, "hand") == [GAZELLE]
        assert d.codes(0, "graveyard") == [CORNFIELD_COATL]

    def test_negates_and_destroys_a_targeting_card(self, duel):
        d = duel(p0={"monsters": [BERFOMET_KING], "graveyard": [CORNFIELD_COATL]},
                 p1={"hand": [IMPERMANENCE]})
        d.pass_turn()
        d.activate(IMPERMANENCE)
        d.select(BERFOMET_KING)
        d.chain(CORNFIELD_COATL, player=0)
        d.settle()

        assert d.codes(0, "banished") == [CORNFIELD_COATL]
        assert not d.card(0, "monsters", BERFOMET_KING)["status"] & STATUS_DISABLED
        assert d.codes(1, "graveyard") == [IMPERMANENCE]

    def test_not_offered_against_an_effect_that_does_not_target(self, duel):
        d = duel(p0={"monsters": [BERFOMET_KING], "graveyard": [CORNFIELD_COATL]},
                 p1={"hand": [TERRAFORMING], "deck": [PERFECT_WORLD] * 5})
        d.pass_turn()
        d.activate(TERRAFORMING)

        assert CORNFIELD_COATL not in d.chain_offers(0)


class TestFleetingPhantomMaskMaster:
    """If this card is Normal or Special Summoned: You can send 1 Fiend, Illusion, or
    Spellcaster monster from your Deck to the GY, then you can make this card's Type
    become the original Type of that sent monster. If this card is in your GY: You can
    banish 1 Spell from your GY; Special Summon this card. You can only use this
    effect of "Fleeting Phantom Mask Master" once per Duel, and its previous effect
    only once per turn."""

    def test_revives_itself_by_banishing_a_spell_then_sends_a_monster(self, duel):
        d = duel(p0={"graveyard": [MASK_MASTER, TERRAFORMING]})
        d.activate(MASK_MASTER, loc=LOCATION_GRAVE)
        d.select(TERRAFORMING)
        d.yes()                          # the on-summon effect
        assert set(d.select_offers()) == {MIRROR_SWORDKNIGHT, BIG_WINGED_BERFOMET, CORNFIELD_COATL,
                                          MASK_MASTER, FACELESS_MAGE}
        d.select(BIG_WINGED_BERFOMET)
        d.no()                           # keep its own Type
        d.settle()

        assert d.codes(0, "monsters") == [MASK_MASTER]
        assert d.codes(0, "banished") == [TERRAFORMING]
        assert d.codes(0, "graveyard") == [BIG_WINGED_BERFOMET]

    def test_needs_a_spell_in_the_graveyard(self, duel):
        d = duel(p0={"graveyard": [MASK_MASTER, GAZELLE]})

        assert not d.can_activate(MASK_MASTER)


class TestChimeraFusion:
    """During the Main Phase: Fusion Summon 1 Fusion Monster from your Extra Deck,
    using monsters from your hand or field as material, including a Beast or Fiend
    monster. During your Main Phase, if this card is in your GY and you have "Chimera
    the Flying Mythical Beast" on your field or in your GY: You can activate 1 of
    these effects;
    - Add this card to your hand.
    - Banish this card, and if you do, Special Summon both 1 "Gazelle the King of
      Mythical Beasts" and 1 "Berfomet" from your Deck and/or GY.
    You can only use this effect of "Chimera Fusion" once per turn."""

    def test_uses_materials_from_hand_and_field(self, duel):
        d = duel(p0={"hand": [CHIMERA_FUSION, BIG_WINGED_BERFOMET], "monsters": [GAZELLE]})
        fuse(d, CHIMERA_KING, GAZELLE, BIG_WINGED_BERFOMET)
        d.settle()

        assert d.codes(0, "monsters") == [CHIMERA_KING]
        assert set(d.codes(0, "graveyard")) == {GAZELLE, BIG_WINGED_BERFOMET, CHIMERA_FUSION}

    def test_needs_a_beast_or_fiend_among_the_materials(self, duel):
        """Illusion + Spellcaster fits Nightmare-Eyes Restrict, but not this Spell."""
        d = duel(p0={"hand": [CHIMERA_FUSION], "monsters": [FACELESS_MAGE, DROLL]})

        assert not d.can_activate(CHIMERA_FUSION)

    def test_returns_from_the_graveyard_with_the_chimera_name_on_the_field(self, duel):
        d = duel(p0={"monsters": [BERFOMET_KING], "graveyard": [CHIMERA_FUSION]})
        d.activate(CHIMERA_FUSION, loc=LOCATION_GRAVE)
        d.option(0)
        d.settle()

        assert d.codes(0, "hand") == [CHIMERA_FUSION]

    def test_returns_with_the_chimera_name_in_the_graveyard(self, duel):
        d = duel(p0={"graveyard": [CHIMERA_FUSION, CHIMERA_KING]})

        assert d.can_activate(CHIMERA_FUSION, loc=LOCATION_GRAVE)

    def test_stays_in_the_graveyard_without_the_chimera_name(self, duel):
        d = duel(p0={"monsters": [GAZELLE], "graveyard": [CHIMERA_FUSION]})

        assert not d.can_activate(CHIMERA_FUSION, loc=LOCATION_GRAVE)


class TestBerfometTheMythicalKingOfPhantomBeasts:
    """2 monsters with different Types (Beast, Fiend, or Illusion). This card's name
    becomes "Chimera the Flying Mythical Beast" while on the field or in the GY. If
    this card is Fusion Summoned: You can send 1 Beast, Fiend, or Illusion monster
    from your Deck to the GY. During your opponent's turn (Quick Effect): You can
    banish this card from your GY, then target 1 of your banished Beast, Fiend, or
    Illusion monsters, except "Berfomet the Mythical King of Phantom Beasts"; Special
    Summon it."""

    def test_name_on_the_field_and_in_the_graveyard(self, duel):
        d = duel(p0={"monsters": [BERFOMET_KING], "graveyard": [BERFOMET_KING]})
        d.settle()

        assert d.card(0, "monsters", BERFOMET_KING)["name"] == CHIMERA_NAME
        assert d.card(0, "graveyard", BERFOMET_KING)["name"] == CHIMERA_NAME

    def test_two_monsters_of_the_same_type_are_not_valid_materials(self, duel):
        d = duel(p0={"hand": [CHIMERA_FUSION], "monsters": [GAZELLE, RABBIT]})

        assert not d.can_activate(CHIMERA_FUSION)

    def test_fusion_summon_sends_a_monster_from_the_deck(self, duel):
        d = duel(p0={"hand": [CHIMERA_FUSION], "monsters": [GAZELLE, FACELESS_MAGE],
                     "deck": [MIRROR_SWORDKNIGHT, BIG_WINGED_BERFOMET, RABBIT, DROLL, TERRAFORMING]})
        fuse(d, BERFOMET_KING, GAZELLE, FACELESS_MAGE)
        d.chain(BERFOMET_KING)
        assert set(d.select_offers()) == {MIRROR_SWORDKNIGHT, BIG_WINGED_BERFOMET, RABBIT}
        d.select(MIRROR_SWORDKNIGHT)
        d.settle()

        assert MIRROR_SWORDKNIGHT in d.codes(0, "graveyard")

    def test_revives_a_banished_monster_on_the_opponents_turn(self, duel):
        d = duel(p0={"graveyard": [BERFOMET_KING], "banished": [MIRROR_SWORDKNIGHT, TERRAFORMING]})
        assert not d.can_activate(BERFOMET_KING)      # not on my own turn

        d.pass_turn()
        d.chain(BERFOMET_KING, player=0)
        d.select(MIRROR_SWORDKNIGHT)
        d.settle()

        assert d.codes(0, "monsters") == [MIRROR_SWORDKNIGHT]
        assert d.codes(0, "banished") == sorted([BERFOMET_KING, TERRAFORMING])


class TestChimeraTheKingOfPhantomBeasts:
    """1 Beast monster + 1 Fiend monster. This card's name becomes "Chimera the Flying
    Mythical Beast" while on the field or in the GY. If this card is Fusion Summoned:
    You can activate this effect; send 1 random card from your opponent's hand to the
    GY during the End Phase of this turn. During your opponent's turn (Quick Effect):
    You can banish this card from your GY, then target 1 Beast, Fiend, or Illusion
    monster in your GY; Special Summon it."""

    def test_name_on_the_field(self, duel):
        d = duel(p0={"monsters": [CHIMERA_KING]})
        d.settle()

        assert d.card(0, "monsters", CHIMERA_KING)["name"] == CHIMERA_NAME

    def test_fusion_summon_discards_from_the_opponents_hand_in_the_end_phase(self, duel):
        d = duel(p0={"hand": [CHIMERA_FUSION], "monsters": [GAZELLE, BIG_WINGED_BERFOMET]},
                 p1={"hand": [TERRAFORMING, TERRAFORMING]})
        fuse(d, CHIMERA_KING, GAZELLE, BIG_WINGED_BERFOMET)
        d.chain(CHIMERA_KING)
        d.settle()
        assert len(d.codes(1, "hand")) == 2           # nothing yet

        d.pass_turn()

        assert d.codes(1, "graveyard") == [TERRAFORMING]

    def test_revives_a_monster_from_the_graveyard_on_the_opponents_turn(self, duel):
        d = duel(p0={"graveyard": [CHIMERA_KING, GAZELLE, TERRAFORMING]})
        d.pass_turn()
        d.chain(CHIMERA_KING, player=0)
        assert d.select_offers() == [GAZELLE]
        d.select(GAZELLE)
        d.no()                           # Gazelle's own on-summon effect
        d.settle()

        assert d.codes(0, "monsters") == [GAZELLE]
        assert d.codes(0, "banished") == [CHIMERA_KING]


class TestGuardianChimera:
    """3 monsters with different names. Must first be Fusion Summoned using only
    Fusion Materials from your hand and field, with at least 1 monster from each. If
    this card is Fusion Summoned by a Spell Card or effect: You can draw cards equal
    to the number of cards used as material from the hand, and if you do, destroy
    cards your opponent controls equal to the number of cards used as material from
    the field."""

    def test_draws_for_hand_materials_and_destroys_for_field_materials(self, duel):
        d = duel(p0={"hand": [CHIMERA_FUSION, GAZELLE, CORNFIELD_COATL], "monsters": [BIG_WINGED_BERFOMET],
                     "deck": [TERRAFORMING] * 5},
                 p1={"monsters": [RABBIT, COMIC_CAT]})
        fuse(d, GUARDIAN_CHIMERA, GAZELLE, CORNFIELD_COATL, BIG_WINGED_BERFOMET)
        d.chain(GUARDIAN_CHIMERA)
        d.select(RABBIT)
        d.settle()

        assert d.codes(0, "monsters") == [GUARDIAN_CHIMERA]
        assert d.codes(0, "hand") == [TERRAFORMING, TERRAFORMING]
        assert d.codes(1, "monsters") == [COMIC_CAT]

    def test_needs_a_material_from_the_hand_and_one_from_the_field(self, duel):
        d = duel(p0={"hand": [CHIMERA_FUSION],
                     "monsters": [GAZELLE, CORNFIELD_COATL, BIG_WINGED_BERFOMET]})
        d.activate(CHIMERA_FUSION, loc=LOCATION_HAND)

        assert GUARDIAN_CHIMERA not in d.select_offers()


class TestNightmareEyesRestrict:
    """2 monsters with different Types (Fiend, Illusion, or Spellcaster). If this card
    is Special Summoned, or at the end of the Battle Phase, if this card battled: You
    can equip 1 monster your opponent controls to this card as an Equip Spell. Gains
    ATK equal to the combined ATK of those equipped monsters."""

    def test_equips_an_opponents_monster_and_gains_its_attack(self, duel):
        d = duel(p0={"hand": [CHIMERA_FUSION], "monsters": [BIG_WINGED_BERFOMET, FACELESS_MAGE]},
                 p1={"monsters": [GAZELLE]})
        fuse(d, RESTRICT, BIG_WINGED_BERFOMET, FACELESS_MAGE)
        d.chain(RESTRICT)
        d.select(GAZELLE)
        d.settle()

        assert d.codes(1, "monsters") == []
        assert d.codes(0, "spells") == [GAZELLE]
        assert d.card(0, "monsters", RESTRICT)["attack"] == 1500
