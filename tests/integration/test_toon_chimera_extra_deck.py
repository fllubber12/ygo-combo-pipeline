"""Engine tests: the Extra Deck monsters and hand traps of the toon_chimera deck.

Same approach as test_toon_cards.py. Duels use Master Rule 5, so Link Monsters go
to an Extra Monster Zone (zones 5 and 6) or to a zone a Link Monster points to.
Card text quoted in the class docstrings is from cards.cdb.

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

from ygo_combo.engine.scripted_duel import STATUS_DISABLED, ScriptedDuel  # noqa: E402

GAZELLE = 23076639               # Beast, EARTH, Level 4, 1500 ATK
BIG_WINGED_BERFOMET = 55461744   # Fiend, DARK, Level 5
MASK_MASTER = 44694191           # Illusion, Level 8
FACELESS_MAGE = 34314989         # Illusion, DARK, Level 4
RABBIT = 45536531                # Beast, DARK, Level 4
COMIC_CAT = 72921536             # Beast, DARK, Level 1
EVIL_BOX = 8915275               # Fiend, DARK, Level 6
DROLL = 94145021                 # Spellcaster, Level 1, 0 ATK
ASH_BLOSSOM = 14558127           # Tuner, Level 3
GHOST_OGRE = 59438930
EFFECT_VEILER = 97268402
FUWALOS = 42141493
PURULIA = 84192580
IMPERMANENCE = 10045474
TERRAFORMING = 73628505
PERFECT_WORLD = 7293697
CHIMERA_FUSION = 63136489

CHIMERA_KING = 1769875
BERFOMET_KING = 69601012
PROXY_F = 12450071
SP_LITTLE_KNIGHT = 29301450
DHARC = 8264361
A_BAO_A_QU = 4731783
WP_FANCY_BALL = 4993187
IP_MASQUERENA = 65741786
RAHAMU = 53904087
TY_PHON = 93039339
CHAOS_ANGEL = 22850702
END_PUNISHER = 60465049
TOON_ULTIMATE_DRAGON = 71808988
EXTRA_DECK = [30138615, 11321089, BERFOMET_KING, CHIMERA_KING, PROXY_F, SP_LITTLE_KNIGHT, DHARC,
              A_BAO_A_QU, WP_FANCY_BALL, IP_MASQUERENA, RAHAMU, TY_PHON, CHAOS_ANGEL,
              TOON_ULTIMATE_DRAGON, END_PUNISHER]

DECK = [GAZELLE, BIG_WINGED_BERFOMET, MASK_MASTER, FACELESS_MAGE, CHIMERA_FUSION, COMIC_CAT,
        RABBIT, TERRAFORMING, PERFECT_WORLD, EVIL_BOX]
EXTRA_MONSTER_ZONES = (5, 6)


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
        p0.setdefault("extra", EXTRA_DECK)
        p1 = dict(p1 or {})
        p1.setdefault("deck", [GAZELLE] * 6)
        scripted = ScriptedDuel(lib, p0=p0, p1=p1)
        made.append(scripted)
        return scripted

    yield make
    for scripted in made:
        scripted.close()


def summonable_from_extra(d):
    return [card["code"] for card in d.idle().data["spsummon"]]


def link_summon(d, link, *materials):
    d.special_summon(link)
    d.select(*materials)


class TestLinkSummoning:
    """Master Rule 5 placement of Link Monsters."""

    def test_first_link_monster_goes_to_an_extra_monster_zone(self, duel):
        d = duel(p0={"monsters": [COMIC_CAT, RABBIT]})
        link_summon(d, PROXY_F, COMIC_CAT, RABBIT)
        d.settle()

        assert d.card(0, "monsters", PROXY_F)["seq"] in EXTRA_MONSTER_ZONES

    def test_second_link_monster_must_go_where_the_first_points(self, duel):
        """Proxy F Magician in the left Extra Monster Zone points to Main Monster Zones
        0 and 2; a second Link Monster cannot take the other Extra Monster Zone."""
        d = duel(p0={"monsters": [COMIC_CAT, RABBIT, (GAZELLE, 0x1), (FACELESS_MAGE, 0x1)]})
        link_summon(d, PROXY_F, COMIC_CAT, RABBIT)
        link_summon(d, SP_LITTLE_KNIGHT, GAZELLE, FACELESS_MAGE)
        d.settle()

        assert d.card(0, "monsters", PROXY_F)["seq"] == 5
        assert d.card(0, "monsters", SP_LITTLE_KNIGHT)["seq"] in (0, 2)


class TestProxyFMagician:
    """2 Effect Monsters. During your Main Phase: You can Fusion Summon 1 Fusion
    Monster from your Extra Deck, using monsters from your field as Fusion Material.
    If a Fusion Monster(s) is Fusion Summoned to a zone(s) this card points to: You
    can Special Summon 1 monster with 1000 or less ATK from your hand. You can only
    use each effect of "Proxy F Magician" once per turn."""

    def fusion_line(self, duel, fusion_zone):
        d = duel(p0={"hand": [DROLL], "monsters": [COMIC_CAT, RABBIT, GAZELLE, BIG_WINGED_BERFOMET]})
        link_summon(d, PROXY_F, COMIC_CAT, RABBIT)
        d.activate(PROXY_F)
        d.select(CHIMERA_KING)
        d.select(GAZELLE, BIG_WINGED_BERFOMET)
        d.place_next(fusion_zone)
        return d

    def test_fuses_field_monsters_and_summons_from_hand_when_it_points_to_the_fusion(self, duel):
        d = self.fusion_line(duel, fusion_zone=0)
        d.chain(PROXY_F)
        d.select(DROLL)
        d.settle()

        assert d.card(0, "monsters", CHIMERA_KING)["seq"] == 0
        assert DROLL in d.codes(0, "monsters")

    def test_no_summon_from_hand_when_the_fusion_lands_elsewhere(self, duel):
        d = self.fusion_line(duel, fusion_zone=1)

        assert PROXY_F not in d.chain_offers(0)
        d.settle()
        assert d.card(0, "monsters", CHIMERA_KING)["seq"] == 1
        assert DROLL in d.codes(0, "hand")


class TestSPLittleKnight:
    """2 Effect Monsters. If this card is Link Summoned using a Fusion, Synchro, Xyz,
    or Link Monster as material: You can target 1 card on the field or in either GY;
    banish it, also your monsters cannot attack directly for the rest of this turn.
    When your opponent activates a card or effect (Quick Effect): You can target 2
    face-up monsters on the field, including a monster you control; banish both until
    the End Phase."""

    def test_banishes_a_card_when_summoned_with_a_fusion_monster(self, duel):
        d = duel(p0={"monsters": [CHIMERA_KING, GAZELLE]}, p1={"monsters": [RABBIT]})
        link_summon(d, SP_LITTLE_KNIGHT, CHIMERA_KING, GAZELLE)
        d.yes()
        d.select(RABBIT)
        d.settle()

        assert d.codes(1, "monsters") == []
        assert d.codes(1, "banished") == [RABBIT]

    def test_no_banish_when_summoned_with_main_deck_monsters(self, duel):
        d = duel(p0={"monsters": [COMIC_CAT, GAZELLE]}, p1={"monsters": [RABBIT]})
        link_summon(d, SP_LITTLE_KNIGHT, COMIC_CAT, GAZELLE)
        d.settle()

        assert not d.happened("CHAINING", code=SP_LITTLE_KNIGHT)
        assert d.codes(1, "monsters") == [RABBIT]

    def test_quick_effect_banishes_two_monsters_until_the_end_phase(self, duel):
        d = duel(p0={"monsters": [SP_LITTLE_KNIGHT]},
                 p1={"hand": [TERRAFORMING], "monsters": [RABBIT], "deck": [PERFECT_WORLD] * 5})
        d.pass_turn()
        d.activate(TERRAFORMING)
        d.chain(SP_LITTLE_KNIGHT, player=0)
        d.select(SP_LITTLE_KNIGHT, RABBIT)
        d.select(PERFECT_WORLD)          # the opponent's Terraforming still resolves
        d.settle()
        assert d.codes(0, "banished") == [SP_LITTLE_KNIGHT] and d.codes(1, "banished") == [RABBIT]

        d.pass_turn()

        assert d.codes(0, "monsters") == [SP_LITTLE_KNIGHT] and d.codes(1, "monsters") == [RABBIT]


class TestIPMasquerena:
    """2 non-Link Monsters. During your opponent's Main Phase, you can (Quick Effect):
    Immediately after this effect resolves, Link Summon 1 Link Monster using materials
    you control, including this card."""

    def test_link_summons_on_the_opponents_turn_using_itself(self, duel):
        d = duel(p0={"monsters": [IP_MASQUERENA, GAZELLE]}, p1={"monsters": [RABBIT]})
        assert not d.can_activate(IP_MASQUERENA)      # not on my own turn

        d.pass_turn()
        d.idle(player=1)
        d.end_turn()                     # the opponent tries to leave the Main Phase
        d.chain(IP_MASQUERENA, player=0)
        d.select(SP_LITTLE_KNIGHT)
        d.select(GAZELLE)                # I:P itself is always one of the materials
        d.yes()                          # S:P used a Link Monster as material
        d.select(RABBIT)
        d.settle()

        assert d.codes(0, "monsters") == [SP_LITTLE_KNIGHT]
        assert d.codes(1, "banished") == [RABBIT]

    def test_link_monsters_are_not_valid_materials_for_it(self, duel):
        d = duel(p0={"monsters": [PROXY_F, GAZELLE]})

        assert IP_MASQUERENA not in summonable_from_extra(d)


class TestWPFancyBall:
    """2+ Effect Monsters. When your opponent activates a monster effect on the field
    or GY (Quick Effect): You can banish this card that was Special Summoned this turn
    until the End Phase; negate that effect, and if you do, banish it."""

    def test_negates_and_banishes_after_being_summoned_that_turn(self, duel):
        d = duel(p0={"monsters": [IP_MASQUERENA, GAZELLE]},
                 p1={"hand": [RABBIT], "deck": [PERFECT_WORLD] * 5})
        d.pass_turn()
        d.summon(RABBIT)
        d.chain(IP_MASQUERENA, player=0)
        d.select(WP_FANCY_BALL)
        d.select(GAZELLE)                # I:P (Link-2) + Gazelle = Link-3
        d.idle(player=1)
        d.activate(RABBIT)
        d.chain(WP_FANCY_BALL, player=0)
        d.settle()

        assert d.happened("CHAIN_DISABLED")
        assert d.codes(1, "banished") == [RABBIT]
        assert d.codes(1, "spells") == []
        assert d.codes(0, "banished") == [WP_FANCY_BALL]

    def test_not_offered_when_it_was_not_summoned_this_turn(self, duel):
        d = duel(p0={"monsters": [WP_FANCY_BALL]},
                 p1={"hand": [RABBIT], "deck": [PERFECT_WORLD] * 5})
        d.pass_turn()
        d.summon(RABBIT)
        d.activate(RABBIT)

        assert WP_FANCY_BALL not in d.chain_offers(0)


class TestDharcTheDarkCharmerGloomy:
    """2 monsters, including a DARK monster. You can target 1 DARK monster in your
    opponent's GY; Special Summon it to your zone this card points to."""

    def test_needs_a_dark_material(self, duel):
        d = duel(p0={"monsters": [GAZELLE, MASK_MASTER]})        # EARTH + EARTH

        assert DHARC not in summonable_from_extra(d)

    def test_summons_a_dark_monster_from_the_opponents_graveyard(self, duel):
        d = duel(p0={"monsters": [GAZELLE, RABBIT]}, p1={"graveyard": [EVIL_BOX, GAZELLE]})
        link_summon(d, DHARC, GAZELLE, RABBIT)
        d.activate(DHARC)
        assert d.select_offers() == [EVIL_BOX]
        d.select(EVIL_BOX)
        d.settle()

        assert d.card(0, "monsters", EVIL_BOX)["seq"] in (0, 2)   # the zones Dharc points to
        assert d.codes(1, "graveyard") == [GAZELLE]


class TestABaoAQuTheLightlessShadow:
    """2+ monsters, including a Fiend monster. During the Main Phase (Quick Effect):
    You can discard 1 card, then activate 1 of these effects;
    - Destroy 1 card on the field.
    - Banish this card (until the End Phase), and if you do, Special Summon 1 LIGHT or
      DARK monster from your GY."""

    def summon(self, duel, **p1):
        d = duel(p0={"hand": [TERRAFORMING], "graveyard": [RABBIT],
                     "monsters": [BIG_WINGED_BERFOMET, GAZELLE, COMIC_CAT, FACELESS_MAGE]},
                 p1=p1)
        link_summon(d, A_BAO_A_QU, BIG_WINGED_BERFOMET, GAZELLE, COMIC_CAT, FACELESS_MAGE)
        return d

    def test_needs_a_fiend_material(self, duel):
        d = duel(p0={"monsters": [GAZELLE, COMIC_CAT, FACELESS_MAGE, RABBIT]})

        assert A_BAO_A_QU not in summonable_from_extra(d)

    def test_discards_to_destroy_a_card(self, duel):
        d = self.summon(duel, monsters=[RABBIT])
        d.activate(A_BAO_A_QU)
        d.select(TERRAFORMING)           # discard
        d.option(0)
        d.select(RABBIT)
        d.settle()

        assert d.codes(1, "monsters") == []
        assert TERRAFORMING in d.codes(0, "graveyard")

    def test_or_banishes_itself_to_revive_a_dark_monster(self, duel):
        d = self.summon(duel)
        d.activate(A_BAO_A_QU)
        d.select(TERRAFORMING)
        d.option(1)
        d.select(RABBIT)
        d.settle()

        assert d.codes(0, "monsters") == [RABBIT]
        assert A_BAO_A_QU in d.codes(0, "banished")


class TestRahamuEnvoyOfTheSacredTome:
    """2 Effect Monsters. Once, while this Link Summoned card is face-up on the field,
    you can Normal Summon 1 Level 5 or higher monster without Tributing."""

    def test_level_5_monster_is_normal_summoned_without_tribute(self, duel):
        d = duel(p0={"hand": [BIG_WINGED_BERFOMET], "monsters": [COMIC_CAT, RABBIT]})
        link_summon(d, RAHAMU, COMIC_CAT, RABBIT)
        d.summon(BIG_WINGED_BERFOMET)
        d.option(1)                      # by Rahamu's effect rather than by Tributing
        d.no()                           # Berfomet's own search
        d.settle()

        assert d.codes(0, "monsters") == sorted([RAHAMU, BIG_WINGED_BERFOMET])

    def test_without_it_the_level_5_monster_needs_a_tribute(self, duel):
        d = duel(p0={"hand": [BIG_WINGED_BERFOMET]})

        assert d.idle().data["summonable"] == []


class TestSynchroMonsters:
    """Chaos Angel: 1 Tuner + 1+ non-Tuner LIGHT or DARK monsters. For this card's
    Synchro Summon, you can treat 1 LIGHT or DARK monster you control as a Tuner. If
    this card is Special Summoned: You can target 1 card on the field; banish it.
    Psychic End Punisher: 1 Tuner + 1+ non-Tuner monsters. Once per turn: You can pay
    1000 LP, then target 1 monster you control and 1 card your opponent controls;
    banish them."""

    def test_chaos_angel_from_two_dark_non_tuners_banishes_a_card(self, duel):
        d = duel(p0={"monsters": [EVIL_BOX, RABBIT]}, p1={"monsters": [GAZELLE]})   # Levels 6 + 4
        d.special_summon(CHAOS_ANGEL)
        d.select(EVIL_BOX, RABBIT)
        d.yes()
        d.select(GAZELLE)
        d.settle()

        assert d.codes(0, "monsters") == [CHAOS_ANGEL]
        assert d.codes(1, "banished") == [GAZELLE]

    def test_chaos_angel_needs_light_or_dark_materials(self, duel):
        d = duel(p0={"monsters": [EVIL_BOX, GAZELLE]})           # Gazelle is EARTH

        assert CHAOS_ANGEL not in summonable_from_extra(d)

    def test_psychic_end_punisher_from_a_tuner_and_a_non_tuner(self, duel):
        d = duel(p0={"monsters": [ASH_BLOSSOM, MASK_MASTER, GAZELLE]}, p1={"monsters": [RABBIT]})
        d.special_summon(END_PUNISHER)   # Levels 3 + 8
        d.select(ASH_BLOSSOM, MASK_MASTER)
        d.activate(END_PUNISHER)
        d.select(GAZELLE)
        d.select(RABBIT)
        d.settle()

        assert d.codes(0, "monsters") == [END_PUNISHER]
        assert d.codes(0, "banished") == [GAZELLE] and d.codes(1, "banished") == [RABBIT]

    def test_psychic_end_punisher_needs_a_tuner(self, duel):
        d = duel(p0={"monsters": [EVIL_BOX, BIG_WINGED_BERFOMET]})   # Levels 6 + 5, no Tuner

        assert END_PUNISHER not in summonable_from_extra(d)


class TestSuperStarslayerTyPhon:
    """2 Level 12 monsters. During the turn, or turn after, your opponent Special
    Summoned 2 or more monsters from the Extra Deck, you can also Xyz Summon this card
    by using 1 monster you control with the highest ATK."""

    def test_not_summonable_when_the_opponent_has_not_used_the_extra_deck(self, duel):
        d = duel(p0={"monsters": [EVIL_BOX]})

        assert TY_PHON not in summonable_from_extra(d)

    def test_summonable_on_one_monster_after_two_extra_deck_summons(self, duel):
        d = duel(p0={"monsters": [EVIL_BOX]},
                 p1={"monsters": [COMIC_CAT, RABBIT, (GAZELLE, 0x1), (FACELESS_MAGE, 0x1)],
                     "extra": [PROXY_F, SP_LITTLE_KNIGHT]})
        d.pass_turn()
        link_summon(d, PROXY_F, COMIC_CAT, RABBIT)
        link_summon(d, SP_LITTLE_KNIGHT, GAZELLE, FACELESS_MAGE)
        d.pass_turn()
        d.special_summon(TY_PHON)
        d.select(EVIL_BOX)
        d.settle()

        assert d.codes(0, "monsters") == [TY_PHON]


class TestBlueEyesToonUltimateDragon:
    """Must be Special Summoned (from your Extra Deck) by shuffling "Blue-Eyes Toon
    Dragon" + 2 Toon monsters into the Deck/Extra Deck. The deck plays no "Blue-Eyes
    Toon Dragon": this card is only a Level 12 LIGHT body for Rainbow Bridge Bifrost."""

    def test_cannot_be_summoned_from_this_deck(self, duel):
        d = duel(p0={"field": PERFECT_WORLD, "monsters": [COMIC_CAT, RABBIT, EVIL_BOX]})

        assert TOON_ULTIMATE_DRAGON not in summonable_from_extra(d)


class TestHandTraps:
    """Ash Blossom & Joyous Spring: When a card or effect is activated that includes
    adding a card from the Deck to the hand (Quick Effect): You can discard this card;
    negate that effect.
    Effect Veiler: During your opponent's Main Phase (Quick Effect): You can send this
    card from your hand to the GY, then target 1 Effect Monster your opponent
    controls; negate its effects until the end of this turn.
    Ghost Ogre & Snow Rabbit: When a monster on the field activates its effect (Quick
    Effect): You can send this card from your hand or field to the GY; destroy that
    card on the field.
    Droll & Lock Bird: If a card(s) is added from the Main Deck to your opponent's
    hand, except during the Draw Phase (Quick Effect): You can send this card from
    your hand to the GY; for the rest of this turn, cards cannot be added from either
    player's Main Deck to the hand.
    Mulcharmy Fuwalos / Purulia: If you control no cards (Quick Effect): You can
    discard this card; each time your opponent Special Summons from the Deck/Extra
    Deck (Fuwalos) or Normal/Special Summons from the hand (Purulia), draw 1 card.
    Infinite Impermanence: Target 1 face-up monster your opponent controls; negate its
    effects. If you control no cards, you can activate this card from your hand."""

    def opponents_turn(self, duel, my_hand, p1, my_deck=None):
        p0 = {"hand": my_hand}
        if my_deck:
            p0["deck"] = my_deck
        p1.setdefault("deck", [PERFECT_WORLD] * 6)
        d = duel(p0=p0, p1=p1)
        d.pass_turn()
        d.idle(player=1)
        return d

    def test_ash_blossom_negates_a_search(self, duel):
        d = self.opponents_turn(duel, [ASH_BLOSSOM], {"hand": [TERRAFORMING]})
        d.activate(TERRAFORMING)
        d.chain(ASH_BLOSSOM, player=0)
        d.settle()

        assert d.happened("CHAIN_DISABLED")
        assert d.codes(1, "hand") == [PERFECT_WORLD]      # only the card drawn for the turn
        assert d.codes(0, "graveyard") == [ASH_BLOSSOM]

    def test_effect_veiler_negates_a_monster(self, duel):
        d = self.opponents_turn(duel, [EFFECT_VEILER], {"monsters": [RABBIT]})
        d.end_turn()
        d.chain(EFFECT_VEILER, player=0)
        d.select(RABBIT)
        d.settle()

        assert d.card(1, "monsters", RABBIT)["status"] & STATUS_DISABLED

    def test_ghost_ogre_destroys_the_monster_that_activated(self, duel):
        d = self.opponents_turn(duel, [GHOST_OGRE], {"monsters": [RABBIT]})
        d.activate(RABBIT)
        d.chain(GHOST_OGRE, player=0)
        d.select(PERFECT_WORLD)          # Rabbit's effect still resolves
        d.option(0)
        d.settle()

        assert d.codes(1, "monsters") == []
        assert d.codes(1, "graveyard") == [RABBIT]

    def test_droll_stops_further_searches(self, duel):
        d = self.opponents_turn(duel, [DROLL], {"hand": [TERRAFORMING, TERRAFORMING]})
        d.activate(TERRAFORMING)
        d.select(PERFECT_WORLD)
        d.chain(DROLL, player=0)
        d.idle(player=1)

        assert not d.can_activate(TERRAFORMING)
        assert d.codes(0, "graveyard") == [DROLL]

    def test_fuwalos_draws_when_the_opponent_summons_from_the_extra_deck(self, duel):
        d = self.opponents_turn(duel, [FUWALOS],
                                {"monsters": [COMIC_CAT, RABBIT], "extra": [PROXY_F]},
                                my_deck=[TERRAFORMING] * 5)
        d.end_turn()
        d.chain(FUWALOS, player=0)
        d.idle(player=1)
        link_summon(d, PROXY_F, COMIC_CAT, RABBIT)
        d.settle()

        assert d.codes(0, "hand") == [TERRAFORMING]

    def test_purulia_draws_when_the_opponent_normal_summons(self, duel):
        d = self.opponents_turn(duel, [PURULIA], {"hand": [RABBIT]}, my_deck=[TERRAFORMING] * 5)
        d.end_turn()
        d.chain(PURULIA, player=0)
        d.idle(player=1)
        d.summon(RABBIT)
        d.settle()

        assert d.codes(0, "hand") == [TERRAFORMING]

    def test_mulcharmy_needs_an_empty_field(self, duel):
        d = duel(p0={"hand": [FUWALOS], "monsters": [GAZELLE]}, p1={"hand": [RABBIT]})
        d.pass_turn()
        d.idle(player=1)
        d.end_turn()

        assert FUWALOS not in d.chain_offers(0)

    def test_impermanence_from_the_hand_negates_a_monster(self, duel):
        d = self.opponents_turn(duel, [IMPERMANENCE], {"monsters": [RABBIT]})
        d.end_turn()
        d.chain(IMPERMANENCE, player=0)
        d.select(RABBIT)
        d.settle()

        assert d.card(1, "monsters", RABBIT)["status"] & STATUS_DISABLED

    def test_impermanence_stays_in_hand_when_i_control_a_card(self, duel):
        d = duel(p0={"hand": [IMPERMANENCE], "monsters": [GAZELLE]}, p1={"monsters": [RABBIT]})
        d.pass_turn()
        d.idle(player=1)
        d.end_turn()

        assert IMPERMANENCE not in d.chain_offers(0)
