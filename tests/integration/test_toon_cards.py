"""Engine tests: the Toon cards of the toon_chimera deck do what their text says.

Each test sets up one situation with ScriptedDuel and plays one line. The
expected behaviour in every test is the card's text as stored in cards.cdb,
quoted in the class docstring; passcodes are the ones in
config/toon_chimera_deck.json.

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

from ygo_combo.engine.bindings import (  # noqa: E402
    LOCATION_HAND, LOCATION_SZONE, MSG_SELECT_CARD, MSG_SELECT_EFFECTYN, POS_FACEDOWN_DEFENSE,
)
from ygo_combo.engine.scripted_duel import (  # noqa: E402
    STATUS_DISABLED, TYPE_TOON, ScriptedDuel,
)

TOON_WORLD = 15259703            # the name Perfect World takes in the Field Zone
PERFECT_WORLD = 7293697
TABLE_OF_CONTENTS = 89997728
TERRAFORMING = 73628505
BOOKMARK = 91500017
RABBIT = 45536531
COMIC_CAT = 72921536
EVIL_BOX = 8915275
FACELESS_MAGE = 34314989
ONE_FOR_ONE = 2295440
MIND_SCAN = 34298391
TOON_TERROR = 53094821
BIFROST = 32236916
GAZELLE = 23076639               # a non-Toon Level 4 used as a bystander
BIG_WINGED_BERFOMET = 55461744
IMPERMANENCE = 10045474
TYPHOON = 14883228
CHAOS_ANGEL, TOON_ULTIMATE_DRAGON, END_PUNISHER, TY_PHON = 22850702, 71808988, 60465049, 93039339
A_BAO_A_QU = 4731783

SET = POS_FACEDOWN_DEFENSE
TOON_DECK = [PERFECT_WORLD, PERFECT_WORLD, EVIL_BOX, COMIC_CAT, TOON_TERROR, MIND_SCAN,
             TABLE_OF_CONTENTS, BOOKMARK, FACELESS_MAGE, RABBIT, GAZELLE]
OPPONENT_DECK = [PERFECT_WORLD, TOON_TERROR, GAZELLE, GAZELLE, GAZELLE]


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
        p0.setdefault("deck", TOON_DECK)
        scripted = ScriptedDuel(lib, p0=p0, p1=p1)
        made.append(scripted)
        return scripted

    yield make
    for scripted in made:
        scripted.close()


def is_toon(duel, code):
    duel.settle()
    return bool(duel.card(0, "monsters", code)["type"] & TYPE_TOON)


class TestToonWorldThePerfectWorld:
    """This card's name becomes "Toon World" while in the Field Zone. Once per turn:
    You can add 1 "Toon" card, or 1 card that mentions a "Toon" card's name, from your
    Deck to your hand. You can only use this effect of "Toon World the Perfect World"
    thrice per turn. Before resolving another activated card or effect, you can banish
    1 Toon monster you control until immediately after that card/effect resolves, also
    you cannot banish monsters with that same original name with this effect of "Toon
    World the Perfect World" for the rest of this turn."""

    def test_name_is_toon_world_only_in_the_field_zone(self, duel):
        d = duel(p0={"hand": [PERFECT_WORLD, PERFECT_WORLD]})
        d.activate(PERFECT_WORLD)
        d.settle()

        assert d.card(0, "spells", PERFECT_WORLD)["name"] == TOON_WORLD
        assert d.card(0, "hand", PERFECT_WORLD)["name"] == PERFECT_WORLD

    def test_search_offers_toon_cards_and_cards_that_name_one(self, duel):
        d = duel(p0={"hand": [PERFECT_WORLD]})
        d.activate(PERFECT_WORLD)
        d.activate(PERFECT_WORLD, loc=LOCATION_SZONE)

        offered = set(d.select_offers())

        assert offered == {PERFECT_WORLD, EVIL_BOX, COMIC_CAT, TOON_TERROR, TABLE_OF_CONTENTS,
                           BOOKMARK, FACELESS_MAGE, RABBIT}
        assert MIND_SCAN not in offered     # mentions the "Toon" archetype, not a Toon card's name
        assert GAZELLE not in offered

    def test_search_adds_the_card_to_the_hand(self, duel):
        d = duel(p0={"hand": [PERFECT_WORLD]})
        d.activate(PERFECT_WORLD)
        d.activate(PERFECT_WORLD, loc=LOCATION_SZONE)
        d.select(EVIL_BOX)
        d.settle()

        assert EVIL_BOX in d.codes(0, "hand")

    def test_each_copy_searches_once_and_three_times_per_turn_in_total(self, duel):
        """A new copy replaces the old one and searches again; a fourth copy cannot."""
        d = duel(p0={"hand": [PERFECT_WORLD] * 4})
        searched = [TABLE_OF_CONTENTS, BOOKMARK, TOON_TERROR]
        for target in searched:
            d.activate(PERFECT_WORLD, loc=LOCATION_HAND)
            d.activate(PERFECT_WORLD, loc=LOCATION_SZONE)
            d.select(target)
            assert not d._matches(d.idle().data["activatable"], PERFECT_WORLD, LOCATION_SZONE)

        d.activate(PERFECT_WORLD, loc=LOCATION_HAND)

        assert not d._matches(d.idle().data["activatable"], PERFECT_WORLD, LOCATION_SZONE)
        assert d.codes(0, "hand") == sorted(searched)
        assert d.codes(0, "graveyard").count(PERFECT_WORLD) == 3

    def test_banishes_a_toon_monster_before_resolution_and_returns_it_after(self, duel):
        d = duel(p0={"hand": [TABLE_OF_CONTENTS], "field": PERFECT_WORLD, "monsters": [RABBIT]})
        d.activate(TABLE_OF_CONTENTS)
        prompt = d.yes()
        assert prompt.data["code"] == PERFECT_WORLD
        d.select(RABBIT)

        # Table of Contents is now resolving: its search prompt is up and Rabbit is gone
        assert d.select_offers()
        assert RABBIT in d.codes(0, "banished")
        assert RABBIT not in d.codes(0, "monsters")

        d.select(TOON_TERROR)
        d.settle()
        assert RABBIT in d.codes(0, "monsters")
        assert RABBIT not in d.codes(0, "banished")
        assert TOON_TERROR in d.codes(0, "hand")

    def test_banish_is_optional(self, duel):
        d = duel(p0={"hand": [TABLE_OF_CONTENTS], "field": PERFECT_WORLD, "monsters": [RABBIT]})
        d.activate(TABLE_OF_CONTENTS)
        d.no()
        d.select(TOON_TERROR)
        d.settle()

        assert not d.happened("MOVE", code=RABBIT)

    def test_only_toon_monsters_are_offered(self, duel):
        """Gazelle is not a Toon monster, so only Rabbit can be banished."""
        d = duel(p0={"hand": [TABLE_OF_CONTENTS], "field": PERFECT_WORLD, "monsters": [RABBIT, GAZELLE]})
        d.activate(TABLE_OF_CONTENTS)
        d.yes()

        assert d.select_offers() == [RABBIT]

    def test_same_name_cannot_be_banished_twice_in_a_turn(self, duel):
        d = duel(p0={"hand": [TABLE_OF_CONTENTS, TERRAFORMING], "field": PERFECT_WORLD,
                     "monsters": [RABBIT]})
        d.activate(TABLE_OF_CONTENTS)
        d.yes()
        d.select(RABBIT)
        d.select(TOON_TERROR)
        d.activate(TERRAFORMING)

        # Straight to Terraforming's own search: no banish question this time
        prompt = d._wait_for({MSG_SELECT_CARD, MSG_SELECT_EFFECTYN}, "see what Terraforming asks")
        assert prompt.msg_type == MSG_SELECT_CARD
        assert RABBIT in d.codes(0, "monsters")

    def test_a_different_toon_monster_can_still_be_banished_that_turn(self, duel):
        d = duel(p0={"hand": [TABLE_OF_CONTENTS, TERRAFORMING], "field": PERFECT_WORLD,
                     "monsters": [RABBIT, COMIC_CAT]})
        d.activate(TABLE_OF_CONTENTS)
        d.yes()
        d.select(RABBIT)
        d.select(TOON_TERROR)
        d.activate(TERRAFORMING)
        d.yes()

        assert d.select_offers() == [COMIC_CAT]

    def test_not_offered_for_its_own_search_effect(self, duel):
        d = duel(p0={"field": PERFECT_WORLD, "monsters": [RABBIT]})
        d.activate(PERFECT_WORLD)

        prompt = d._wait_for({MSG_SELECT_CARD, MSG_SELECT_EFFECTYN}, "see what the search asks")
        assert prompt.msg_type == MSG_SELECT_CARD

    def test_ignition_effect_can_be_used_again_after_the_monster_returns(self, duel):
        """Rabbit's "once per turn" is tied to the card on the field, so it resets."""
        d = duel(p0={"hand": [RABBIT, TABLE_OF_CONTENTS]})
        d.summon(RABBIT)
        d.activate(RABBIT)
        d.select(PERFECT_WORLD)
        d.option(1)                      # place it on the field
        assert not d.can_activate(RABBIT)

        d.activate(TABLE_OF_CONTENTS)
        d.yes()
        d.select(RABBIT)
        d.select(TOON_TERROR)

        assert d.can_activate(RABBIT)

    def test_dodges_an_opponents_targeting_effect(self, duel):
        """Infinite Impermanence targets Rabbit; Rabbit is banished for the resolution
        and comes back with its effects not negated."""
        d = duel(p0={"field": PERFECT_WORLD, "monsters": [RABBIT]},
                 p1={"hand": [IMPERMANENCE], "deck": OPPONENT_DECK})
        d.end_turn()
        d.idle(player=1)
        d.activate(IMPERMANENCE)
        d.select(RABBIT)                 # the opponent's target
        d.yes()                          # Perfect World's question to us
        d.select(RABBIT)
        d.settle()

        rabbit = d.card(0, "monsters", RABBIT)
        assert not rabbit["status"] & STATUS_DISABLED
        assert d.moved(RABBIT, "monsters", "banished") and d.moved(RABBIT, "banished", "monsters")

    def test_without_the_dodge_the_target_is_negated(self, duel):
        d = duel(p0={"field": PERFECT_WORLD, "monsters": [RABBIT]},
                 p1={"hand": [IMPERMANENCE], "deck": OPPONENT_DECK})
        d.end_turn()
        d.idle(player=1)
        d.activate(IMPERMANENCE)
        d.select(RABBIT)
        d.no()
        d.settle()

        assert d.card(0, "monsters", RABBIT)["status"] & STATUS_DISABLED


class TestFunnyDarkRabbit:
    """After this card is Normal or Special Summoned, you can Normal Summon 1 monster
    that mentions "Toon World" during your Main Phase this turn, in addition to your
    Normal Summon/Set (you can only gain this effect once per turn). This card is
    treated as a Toon monster while "Toon World" is on the field. Once per turn: You
    can add to your hand or place face-up on your field, 1 "Toon" Field or Continuous
    Spell from your Deck."""

    def test_places_perfect_world_from_the_deck(self, duel):
        d = duel(p0={"hand": [RABBIT]})
        d.summon(RABBIT)
        d.activate(RABBIT)
        assert set(d.select_offers()) == {PERFECT_WORLD}
        d.select(PERFECT_WORLD)
        d.option(1)
        d.settle()

        assert d.card(0, "spells", PERFECT_WORLD)["name"] == TOON_WORLD
        assert PERFECT_WORLD not in d.codes(0, "hand")

    def test_or_adds_it_to_the_hand(self, duel):
        d = duel(p0={"hand": [RABBIT]})
        d.summon(RABBIT)
        d.activate(RABBIT)
        d.select(PERFECT_WORLD)
        d.option(0)
        d.settle()

        assert PERFECT_WORLD in d.codes(0, "hand")
        assert d.codes(0, "spells") == []

    def test_is_a_toon_monster_only_while_toon_world_is_on_the_field(self, duel):
        d = duel(p0={"hand": [RABBIT]})
        d.summon(RABBIT)
        assert not is_toon(d, RABBIT)

        d.activate(RABBIT)
        d.select(PERFECT_WORLD)
        d.option(1)

        assert is_toon(d, RABBIT)

    def test_extra_normal_summon_is_only_for_monsters_that_mention_toon_world(self, duel):
        d = duel(p0={"hand": [RABBIT, COMIC_CAT, GAZELLE]})
        d.summon(RABBIT)

        summonable = [c["code"] for c in d.idle().data["summonable"]]

        assert summonable == [COMIC_CAT]

    def test_extra_normal_summon_is_gained_once_per_turn(self, duel):
        d = duel(p0={"hand": [RABBIT, RABBIT, COMIC_CAT]})
        d.summon(RABBIT)
        d.summon(RABBIT)                 # the extra summon, used on the second Rabbit

        assert d.idle().data["summonable"] == []


class TestComicCat:
    """This card is treated as a Toon monster while "Toon World" is on the field.
    During the Main Phase (Quick Effect): You can Tribute 1 monster (if you control
    "Toon World", you can Tribute 1 monster your opponent controls, even though you
    do not control it), and if you do, Special Summon 1 monster that mentions "Toon
    World" from your hand or Deck, ignoring its Summoning conditions. You can only
    use this effect of "Comic Cat" once per turn."""

    def tribute_offers(self, d):
        prompt = d._wait_for({MSG_SELECT_CARD}, "see the Tribute choices")
        return sorted((card["con"], card["code"]) for card in prompt.data["cards"])

    def test_tributes_my_monster_and_summons_from_the_deck(self, duel):
        d = duel(p0={"monsters": [COMIC_CAT, GAZELLE]})
        d.activate(COMIC_CAT)
        d.select(GAZELLE)
        assert set(d.select_offers()) == {RABBIT, FACELESS_MAGE, COMIC_CAT, EVIL_BOX}
        d.select(EVIL_BOX)
        d.settle()

        assert d.codes(0, "monsters") == sorted([COMIC_CAT, EVIL_BOX])
        assert d.codes(0, "graveyard") == [GAZELLE]

    def test_summons_from_the_hand_too(self, duel):
        d = duel(p0={"monsters": [COMIC_CAT, GAZELLE], "hand": [EVIL_BOX], "deck": [GAZELLE] * 5})
        d.activate(COMIC_CAT)
        d.select(GAZELLE)
        d.select(EVIL_BOX)
        d.settle()

        assert EVIL_BOX in d.codes(0, "monsters")

    def test_without_toon_world_the_opponents_monster_is_not_offered(self, duel):
        d = duel(p0={"monsters": [COMIC_CAT]}, p1={"monsters": [GAZELLE]})
        d.activate(COMIC_CAT)

        assert self.tribute_offers(d) == [(0, COMIC_CAT)]

    def test_with_toon_world_it_tributes_the_opponents_monster(self, duel):
        d = duel(p0={"field": PERFECT_WORLD, "monsters": [COMIC_CAT]}, p1={"monsters": [GAZELLE]})
        d.activate(COMIC_CAT)
        d.no()                           # Perfect World's banish question
        assert self.tribute_offers(d) == [(0, COMIC_CAT), (1, GAZELLE)]
        d.select(GAZELLE)
        d.select(EVIL_BOX)
        d.settle()

        assert d.codes(1, "monsters") == []
        assert d.codes(1, "graveyard") == [GAZELLE]
        assert d.codes(0, "monsters") == sorted([COMIC_CAT, EVIL_BOX])

    def test_is_a_quick_effect_in_the_opponents_main_phase(self, duel):
        d = duel(p0={"field": PERFECT_WORLD, "monsters": [COMIC_CAT]},
                 p1={"hand": [GAZELLE], "deck": OPPONENT_DECK})
        d.end_turn()
        d.idle(player=1)
        d.summon(GAZELLE)
        d.chain(COMIC_CAT, player=0)
        d.no()
        d.select(GAZELLE)
        d.select(EVIL_BOX)
        d.settle()

        assert d.codes(1, "monsters") == []
        assert EVIL_BOX in d.codes(0, "monsters")

    def test_is_not_offered_outside_the_main_phase(self, duel):
        """In the opponent's Draw and Standby Phases the only chain prompts offer nothing."""
        d = duel(p0={"field": PERFECT_WORLD, "monsters": [COMIC_CAT, GAZELLE]},
                 p1={"deck": OPPONENT_DECK})
        d.end_turn()
        offered_before_main = []
        while True:
            prompt = d.next_prompt()
            if prompt.name != "CHAIN":
                break
            if prompt.player == 0 and not d.happened("NEW_PHASE", phase=0x04)[1:]:
                offered_before_main += [c["code"] for c in prompt.data["chains"]]
            d.decline()

        assert COMIC_CAT not in offered_before_main

    def test_once_per_turn_even_after_leaving_and_returning(self, duel):
        """A "You can only use this effect of ... once per turn" limit follows the name."""
        d = duel(p0={"hand": [TABLE_OF_CONTENTS], "field": PERFECT_WORLD,
                     "monsters": [COMIC_CAT, GAZELLE]})
        d.activate(COMIC_CAT)
        d.no()
        d.select(GAZELLE)
        d.select(EVIL_BOX)
        d.activate(TABLE_OF_CONTENTS)
        d.yes()
        d.select(COMIC_CAT)
        d.select(TOON_TERROR)
        d.settle()

        assert COMIC_CAT in d.codes(0, "monsters")
        assert not d.can_activate(COMIC_CAT)

    def test_is_a_toon_monster_only_while_toon_world_is_on_the_field(self, duel):
        d = duel(p0={"hand": [PERFECT_WORLD], "monsters": [COMIC_CAT]})
        assert not is_toon(d, COMIC_CAT)

        d.activate(PERFECT_WORLD)

        assert is_toon(d, COMIC_CAT)


class TestEvilBox:
    """If you control "Toon World": You can Special Summon this card from your hand,
    then you can add to your hand or Set 1 "Toon" Trap from your Deck. You can only
    use this effect of "Evil Box" once per turn. This card is treated as a Toon
    monster while "Toon World" is on the field. Once per turn (Quick Effect): You can
    target 1 card in either GY; place it on the bottom of the Deck."""

    def test_cannot_be_summoned_without_toon_world(self, duel):
        d = duel(p0={"hand": [EVIL_BOX]})

        assert not d.can_activate(EVIL_BOX)

    def test_summons_itself_and_sets_toon_terror_from_the_deck(self, duel):
        d = duel(p0={"hand": [EVIL_BOX], "field": PERFECT_WORLD})
        d.activate(EVIL_BOX)
        d.yes()
        assert d.select_offers() == [TOON_TERROR]
        d.select(TOON_TERROR)
        d.option(1)
        d.settle()

        assert EVIL_BOX in d.codes(0, "monsters")
        terror = d.card(0, "spells", TOON_TERROR)
        assert terror["position"] & POS_FACEDOWN_DEFENSE
        assert is_toon(d, EVIL_BOX)

    def test_or_adds_the_trap_to_the_hand(self, duel):
        d = duel(p0={"hand": [EVIL_BOX], "field": PERFECT_WORLD})
        d.activate(EVIL_BOX)
        d.yes()
        d.select(TOON_TERROR)
        d.option(0)
        d.settle()

        assert TOON_TERROR in d.codes(0, "hand")

    def test_the_trap_is_optional(self, duel):
        d = duel(p0={"hand": [EVIL_BOX], "field": PERFECT_WORLD})
        d.activate(EVIL_BOX)
        d.no()
        d.settle()

        assert EVIL_BOX in d.codes(0, "monsters")
        assert TOON_TERROR in d.codes(0, "deck")

    def test_summon_effect_is_once_per_turn(self, duel):
        d = duel(p0={"hand": [EVIL_BOX, EVIL_BOX], "field": PERFECT_WORLD})
        d.activate(EVIL_BOX)
        d.no()

        assert not d.can_activate(EVIL_BOX, loc=LOCATION_HAND)

    def test_quick_effect_puts_a_graveyard_card_on_the_bottom_of_the_deck(self, duel):
        d = duel(p0={"monsters": [EVIL_BOX], "graveyard": [TERRAFORMING]},
                 p1={"graveyard": [GAZELLE], "deck": OPPONENT_DECK})
        d.activate(EVIL_BOX)
        assert set(d.select_offers()) == {TERRAFORMING, GAZELLE}
        d.select(GAZELLE)
        d.settle()

        assert d.codes(1, "graveyard") == []
        assert d.codes(1, "deck").count(GAZELLE) == OPPONENT_DECK.count(GAZELLE) + 1


class TestDarkEyesIllusionistFacelessMage:
    """You can discard this card, then activate 1 of these effects (but you can only
    use each of these effects of "Dark-Eyes Illusionist Faceless Mage" once per turn);
    - Place 1 "Mind Scan" from your hand or Deck face-up on your field.
    - Add 1 other monster from your GY to your hand that mentions "Toon World", then
      you can Special Summon it, ignoring its Summoning conditions."""

    def test_places_mind_scan_from_the_deck_face_up(self, duel):
        d = duel(p0={"hand": [FACELESS_MAGE]})
        d.activate(FACELESS_MAGE)
        d.option(0)
        d.select(MIND_SCAN)
        d.settle()

        assert d.card(0, "spells", MIND_SCAN)["position"] & 0x5      # face-up
        assert d.codes(0, "graveyard") == [FACELESS_MAGE]

    def test_places_mind_scan_from_the_hand(self, duel):
        d = duel(p0={"hand": [FACELESS_MAGE, MIND_SCAN], "deck": [GAZELLE] * 5})
        d.activate(FACELESS_MAGE)
        d.option(0)
        d.select(MIND_SCAN)
        d.settle()

        assert MIND_SCAN in d.codes(0, "spells")

    def test_recovers_a_toon_world_monster_and_summons_it(self, duel):
        d = duel(p0={"hand": [FACELESS_MAGE], "graveyard": [EVIL_BOX, GAZELLE], "deck": [GAZELLE] * 5})
        d.activate(FACELESS_MAGE)
        d.option(0)                       # the only option: Mind Scan is nowhere to place
        assert d.select_offers() == [EVIL_BOX]
        d.select(EVIL_BOX)
        d.yes()
        d.settle()

        assert d.codes(0, "monsters") == [EVIL_BOX]

    def test_recovered_monster_can_stay_in_the_hand(self, duel):
        d = duel(p0={"hand": [FACELESS_MAGE], "graveyard": [EVIL_BOX], "deck": [GAZELLE] * 5})
        d.activate(FACELESS_MAGE)
        d.option(0)
        d.select(EVIL_BOX)
        d.no()
        d.settle()

        assert d.codes(0, "hand") == [EVIL_BOX]

    def test_each_effect_once_per_turn(self, duel):
        d = duel(p0={"hand": [FACELESS_MAGE] * 3, "graveyard": [EVIL_BOX]})
        d.activate(FACELESS_MAGE)
        d.option(0)
        d.select(MIND_SCAN)
        d.activate(FACELESS_MAGE)
        d.option(0)
        d.select(EVIL_BOX)
        d.no()

        assert not d.can_activate(FACELESS_MAGE)


class TestMindScan:
    """While you have a "Toon" card in your field or GY, your opponent must keep their
    hand revealed, also you can look at their Set cards at any time. If you have a
    Toon monster and a "Toon" Spell in your field and/or GY: You can declare 1 card
    name that is not among the cards/effects activated in this Chain; negate the
    activated effects of cards with that original name until the end of this turn,
    while this card is face-up on the field. You can only use this effect of "Mind
    Scan" once per turn."""

    def test_declared_card_resolves_without_effect(self, duel):
        d = duel(p0={"field": PERFECT_WORLD, "monsters": [RABBIT], "spells": [MIND_SCAN]},
                 p1={"hand": [TERRAFORMING], "deck": OPPONENT_DECK})
        d.pass_turn()
        d.chain(MIND_SCAN, player=0)
        d.announce(TERRAFORMING)
        d.no()                           # Perfect World asks before Mind Scan resolves
        d.idle(player=1)
        d.activate(TERRAFORMING)
        d.no()                           # Perfect World's banish question
        d.settle()

        assert PERFECT_WORLD not in d.codes(1, "hand")
        assert d.codes(1, "graveyard") == [TERRAFORMING]

    def test_other_names_are_not_negated(self, duel):
        d = duel(p0={"field": PERFECT_WORLD, "monsters": [RABBIT], "spells": [MIND_SCAN]},
                 p1={"hand": [TERRAFORMING], "deck": OPPONENT_DECK})
        d.pass_turn()
        d.chain(MIND_SCAN, player=0)
        d.announce(TABLE_OF_CONTENTS)
        d.no()                           # Perfect World asks before Mind Scan resolves
        d.idle(player=1)
        d.activate(TERRAFORMING)
        d.no()
        d.select(PERFECT_WORLD)
        d.settle()

        assert PERFECT_WORLD in d.codes(1, "hand")

    def test_needs_both_a_toon_monster_and_a_toon_spell(self, duel):
        """With Toon World but no Toon monster, the effect is not available."""
        d = duel(p0={"field": PERFECT_WORLD, "monsters": [GAZELLE], "spells": [MIND_SCAN]})

        assert not d.can_activate(MIND_SCAN)

    def test_toon_monster_and_toon_spell_in_the_graveyard_count(self, duel):
        d = duel(p0={"spells": [MIND_SCAN], "graveyard": [TOON_ULTIMATE_DRAGON, TABLE_OF_CONTENTS]})

        assert d.can_activate(MIND_SCAN)


class TestToonTerror:
    """When a Spell/Trap Card, or monster effect, is activated, while you control both
    "Toon World" and a Toon monster(s): Negate the activation, and if you do, destroy
    that card. You can only activate 1 "Toon Terror" per turn."""

    def opponents_turn(self, duel, p0, p1_hand):
        d = duel(p0=p0, p1={"hand": p1_hand, "deck": OPPONENT_DECK})
        d.end_turn()
        d.idle(player=1)
        return d

    def test_negates_a_spell_and_destroys_it(self, duel):
        d = self.opponents_turn(
            duel, {"field": PERFECT_WORLD, "monsters": [RABBIT], "spells": [(TOON_TERROR, SET)]},
            [TERRAFORMING])
        d.activate(TERRAFORMING)
        d.chain(TOON_TERROR, player=0)
        d.no()                           # Perfect World asks before Toon Terror resolves
        d.settle()

        assert d.happened("CHAIN_NEGATED")
        assert d.codes(1, "graveyard") == [TERRAFORMING]
        assert PERFECT_WORLD not in d.codes(1, "hand")
        assert d.codes(0, "graveyard") == [TOON_TERROR]

    def test_negates_a_monster_effect_and_destroys_the_monster(self, duel):
        d = self.opponents_turn(
            duel, {"field": PERFECT_WORLD, "monsters": [RABBIT], "spells": [(TOON_TERROR, SET)]},
            [RABBIT])
        d.summon(RABBIT)
        d.activate(RABBIT)
        d.chain(TOON_TERROR, player=0)
        d.no()
        d.settle()

        assert d.happened("CHAIN_NEGATED")
        assert d.codes(1, "monsters") == []
        assert d.codes(1, "graveyard") == [RABBIT]

    def test_not_offered_without_a_toon_monster(self, duel):
        d = self.opponents_turn(
            duel, {"field": PERFECT_WORLD, "monsters": [GAZELLE], "spells": [(TOON_TERROR, SET)]},
            [TERRAFORMING])
        d.activate(TERRAFORMING)

        assert TOON_TERROR not in d.chain_offers(0)

    def test_not_offered_without_toon_world(self, duel):
        d = self.opponents_turn(
            duel, {"monsters": [TOON_ULTIMATE_DRAGON], "spells": [(TOON_TERROR, SET)]},
            [TERRAFORMING])
        d.activate(TERRAFORMING)

        assert TOON_TERROR not in d.chain_offers(0)

    def test_only_one_per_turn(self, duel):
        d = self.opponents_turn(
            duel, {"field": PERFECT_WORLD, "monsters": [RABBIT],
                   "spells": [(TOON_TERROR, SET), (TOON_TERROR, SET)]},
            [TERRAFORMING, TERRAFORMING])
        d.activate(TERRAFORMING)
        d.chain(TOON_TERROR, player=0)
        d.no()
        d.idle(player=1)
        d.activate(TERRAFORMING)

        assert TOON_TERROR not in d.chain_offers(0)


class TestToonBookmark:
    """Add 1 "Toon World", or 1 card that specifically lists the card "Toon World" in
    its text, from your Deck to your hand, except "Toon Bookmark". If a "Toon
    World(s)" you control would be destroyed by card effect, you can banish this card
    from your GY instead. You can only activate 1 "Toon Bookmark" per turn."""

    def test_search_offers_cards_that_list_toon_world(self, duel):
        d = duel(p0={"hand": [BOOKMARK]})
        d.activate(BOOKMARK)

        offered = set(d.select_offers())

        assert offered == {PERFECT_WORLD, EVIL_BOX, COMIC_CAT, TOON_TERROR, FACELESS_MAGE, RABBIT}
        assert BOOKMARK not in offered and TABLE_OF_CONTENTS not in offered

    def test_only_one_per_turn(self, duel):
        d = duel(p0={"hand": [BOOKMARK, BOOKMARK]})
        d.activate(BOOKMARK)
        d.select(COMIC_CAT)

        assert not d.can_activate(BOOKMARK)

    def test_protects_toon_world_from_destruction_by_banishing_itself(self, duel):
        d = duel(p0={"field": PERFECT_WORLD, "graveyard": [BOOKMARK]},
                 p1={"spells": [(TYPHOON, SET)], "deck": OPPONENT_DECK})
        d.end_turn()
        d.idle(player=1)
        d.activate(TYPHOON)
        d.select(PERFECT_WORLD)
        d.yes()                          # use Bookmark instead
        d.settle()

        assert PERFECT_WORLD in d.codes(0, "spells")
        assert d.codes(0, "banished") == [BOOKMARK]

    def test_without_it_toon_world_is_destroyed(self, duel):
        d = duel(p0={"field": PERFECT_WORLD},
                 p1={"spells": [(TYPHOON, SET)], "deck": OPPONENT_DECK})
        d.end_turn()
        d.idle(player=1)
        d.activate(TYPHOON)
        d.select(PERFECT_WORLD)
        d.settle()

        assert d.codes(0, "spells") == []
        assert d.codes(0, "graveyard") == [PERFECT_WORLD]


class TestSearchSpells:
    """Toon Table of Contents: Add 1 "Toon" card from your Deck to your hand.
    Terraforming: Add 1 Field Spell from your Deck to your hand.
    One for One: Send 1 monster from your hand to the GY; Special Summon 1 Level 1
    monster from your hand or Deck.
    Rainbow Bridge Bifrost: Banish 3 Level 10 or higher monsters from your Extra Deck,
    including a LIGHT Synchro Monster; add 1 Field Spell from your Deck to your hand.
    You can only activate 1 "Rainbow Bridge Bifrost" per turn."""

    def test_table_of_contents_offers_only_toon_cards(self, duel):
        d = duel(p0={"hand": [TABLE_OF_CONTENTS]})
        d.activate(TABLE_OF_CONTENTS)

        assert set(d.select_offers()) == {PERFECT_WORLD, TOON_TERROR, TABLE_OF_CONTENTS, BOOKMARK}

    def test_terraforming_offers_the_field_spell(self, duel):
        d = duel(p0={"hand": [TERRAFORMING]})
        d.activate(TERRAFORMING)
        assert set(d.select_offers()) == {PERFECT_WORLD}
        d.select(PERFECT_WORLD)
        d.settle()

        assert PERFECT_WORLD in d.codes(0, "hand")

    def test_one_for_one_summons_comic_cat_from_the_deck(self, duel):
        d = duel(p0={"hand": [ONE_FOR_ONE, GAZELLE]})
        d.activate(ONE_FOR_ONE)
        d.select(GAZELLE)                # cost
        assert set(d.select_offers()) == {COMIC_CAT}
        d.select(COMIC_CAT)
        d.settle()

        assert d.codes(0, "monsters") == [COMIC_CAT]
        assert GAZELLE in d.codes(0, "graveyard")

    def test_one_for_one_needs_a_monster_to_discard(self, duel):
        d = duel(p0={"hand": [ONE_FOR_ONE, TERRAFORMING]})

        assert not d.can_activate(ONE_FOR_ONE)

    def test_bifrost_banishes_the_three_level_10_monsters_and_searches(self, duel):
        extra = [CHAOS_ANGEL, TOON_ULTIMATE_DRAGON, END_PUNISHER, TY_PHON, A_BAO_A_QU]
        d = duel(p0={"hand": [BIFROST], "extra": extra})
        d.activate(BIFROST)
        d.select(CHAOS_ANGEL, TOON_ULTIMATE_DRAGON, END_PUNISHER)
        d.select(PERFECT_WORLD)
        d.settle()

        assert d.codes(0, "banished") == sorted([CHAOS_ANGEL, TOON_ULTIMATE_DRAGON, END_PUNISHER])
        assert PERFECT_WORLD in d.codes(0, "hand")

    def test_bifrost_does_not_count_the_rank_12_xyz_monster(self, duel):
        """TY-PHON has a Rank, not a Level, so without Chaos Angel the cost cannot be paid."""
        d = duel(p0={"hand": [BIFROST], "extra": [TOON_ULTIMATE_DRAGON, END_PUNISHER, TY_PHON]})

        assert not d.can_activate(BIFROST)

    def test_bifrost_needs_the_light_synchro(self, duel):
        d = duel(p0={"hand": [BIFROST],
                     "extra": [CHAOS_ANGEL, CHAOS_ANGEL, TOON_ULTIMATE_DRAGON]})

        assert not d.can_activate(BIFROST)
