"""Engine tests: the learning search against several opponent hand traps.

What the opponent's cards do is checked card by card in test_hand_trap_interactions.py;
these tests check that the search offers them, uses them where it is told to, lets the
opponent pick a target, lets us answer, and that the opponent who cannot see our hand
uses each card at its first good chance.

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

from ygo_combo.engine import state  # noqa: E402
from ygo_combo.engine.duel_factory import load_deck_file, remove_hand_from_deck  # noqa: E402
from ygo_combo.engine.bindings import LOCATION_MZONE  # noqa: E402
from ygo_combo.search.first_chance import EFFECT, MONSTER, FirstChance, Use  # noqa: E402
from ygo_combo.search.policy_search import LinePlayer, PolicySearch, as_plan  # noqa: E402

CONFIG = Path(__file__).resolve().parents[2] / "config"
RABBIT, SWORDKNIGHT, GAZELLE = 45536531, 28954097, 23076639
ASH, FUWALOS, GHOST_OGRE, VEILER, DROLL, PURULIA = 14558127, 42141493, 59438930, 97268402, 94145021, 84192580
RABBIT_HAND = [RABBIT, ASH, ASH, GHOST_OGRE, GHOST_OGRE]
SWORDKNIGHT_WITH_ASH = [SWORDKNIGHT, ASH, GHOST_OGRE, GHOST_OGRE, PURULIA]
SWORDKNIGHT_WITHOUT_ASH = [SWORDKNIGHT, PURULIA, GHOST_OGRE, GHOST_OGRE, PURULIA]


@pytest.fixture(scope="module")
def deck():
    from ygo_combo.engine.interface import init_card_database, load_library, set_lib

    if not (CONFIG / "toon_chimera_deck.json").exists():
        pytest.skip("toon_chimera_deck.json not found")
    if not init_card_database():
        pytest.skip("Could not initialize card database")
    lib = load_library()
    set_lib(lib)
    main_deck, extra_deck = load_deck_file(CONFIG / "toon_chimera_deck.json")
    state.use_evaluation_config(CONFIG / "toon_chimera_evaluation.json")
    yield lib, main_deck, extra_deck
    state.use_evaluation_config(None)


def search_for(deck, hand, hand_trap, **options):
    lib, main_deck, extra_deck = deck
    player = LinePlayer(lib, remove_hand_from_deck(main_deck, hand), extra_deck, hand, hand_trap)
    return PolicySearch(player, seed=0, **options)


class TestPlan:
    def test_nothing_one_offer_or_several(self):
        assert as_plan(None) == ()
        assert as_plan(3) == ((3, 0),)
        assert as_plan([(3, 1), (7, 0)]) == ((3, 1), (7, 0))


class TestSeveralHandTraps:
    def test_every_card_the_opponent_holds_is_offered_under_its_own_name(self, deck):
        search = search_for(deck, RABBIT_HAND, [ASH, GHOST_OGRE])

        best = search.best_line(iterations=(15, 6))

        assert {offer.card for offer in best.offers} == {ASH, GHOST_OGRE}
        assert [offer.index for offer in best.offers] == list(range(len(best.offers)))
        assert best.interruptions == [] and best.interrupted is None

    def test_one_card_alone_can_be_asked_for(self, deck):
        search = search_for(deck, RABBIT_HAND, [ASH, GHOST_OGRE])
        best = search.best_line(iterations=(15, 6))

        worst = search.worst_interruption(best, iterations=(6, 3), card=GHOST_OGRE)

        assert [used.card for used in worst.interruptions] == [GHOST_OGRE]
        assert GHOST_OGRE in [card.code for card in worst.board.player1.graveyard]
        assert ASH not in [card.code for card in worst.board.player1.graveyard]

    def test_a_second_hand_trap_is_used_after_the_first(self, deck):
        search = search_for(deck, RABBIT_HAND, [ASH, GHOST_OGRE])
        best = search.best_line(iterations=(15, 6))
        after_one = search.worst_interruption(best, iterations=(6, 3), card=ASH)

        after_two = search.worst_interruption(after_one, iterations=(6, 3), card=GHOST_OGRE)

        if after_two is None:           # the answer to Ash Blossom left Ghost Ogre nothing to hit
            assert not [offer for offer in after_one.offers
                        if offer.card == GHOST_OGRE and offer.window > after_one.interrupted.window]
            return
        assert [used.card for used in after_two.interruptions] == [ASH, GHOST_OGRE]
        assert after_two.board_score <= after_one.board_score
        graveyard = [card.code for card in after_two.board.player1.graveyard]
        assert ASH in graveyard and GHOST_OGRE in graveyard


class TestOpponentsTarget:
    def test_effect_veiler_is_tried_on_each_monster_it_could_target(self, deck):
        search = search_for(deck, RABBIT_HAND, VEILER)
        best = search.best_line(iterations=(15, 6))
        offer = next(offer for offer in reversed(best.offers) if offer.card == VEILER)

        first = search.answer(best, offer, 0, iterations=(4, 2))

        assert first is not None and first.interrupted.card == VEILER
        assert first.interrupted.choices >= 1
        assert VEILER in [card.code for card in first.board.player1.graveyard]
        for choice in range(1, first.interrupted.choices):
            other = search.answer(best, offer, choice, iterations=(4, 2))
            assert other.interrupted.choice == choice

    def test_the_worst_target_is_the_one_kept(self, deck):
        search = search_for(deck, RABBIT_HAND, VEILER)
        best = search.best_line(iterations=(15, 6))

        worst = search.worst_interruption(best, iterations=(4, 2), most=4)

        assert worst is not None and worst.board_score <= best.board_score


class TestOtherSearchesAnswer:
    """The player's answer at each point is the best any search asked can find."""

    def lines(self, deck):
        """The same search twice over, so both start the answers from the same place."""
        alone, helped = (search_for(deck, RABBIT_HAND, ASH) for _ in range(2))
        best = alone.best_line(iterations=(15, 6))
        assert helped.best_line(iterations=(15, 6)).descriptions() == best.descriptions()
        return alone, helped, best

    def test_a_second_search_never_leaves_the_player_worse_off(self, deck):
        alone, helped, best = self.lines(deck)
        other = search_for(deck, RABBIT_HAND, ASH)
        other.rng.seed(7)

        without = alone.worst_interruption(best, iterations=(6, 3))
        with_other = helped.worst_interruption(best, iterations=(6, 3), helpers=[other])

        assert with_other is not None and without is not None
        assert helped.worth(with_other) >= alone.worth(without)
        assert [used.card for used in with_other.interruptions] == [ASH]

    def test_the_other_search_plays_some_of_the_answers(self, deck):
        _, helped, best = self.lines(deck)
        other = search_for(deck, RABBIT_HAND, ASH)
        played = other.player.lines_played

        helped.worst_interruption(best, iterations=(6, 3), helpers=[other])

        assert other.player.lines_played > played


class TestMulcharmyFuwalos:
    def fuwalos_first(self, search):
        best = search.best_line(iterations=(15, 6))
        offer = next(offer for offer in best.offers if offer.card == FUWALOS)
        return best, offer

    def test_the_cards_the_opponent_draws_are_counted(self, deck):
        search = search_for(deck, SWORDKNIGHT_WITHOUT_ASH, FUWALOS)
        best, offer = self.fuwalos_first(search)

        answered = search.answer(best, offer, 0, iterations=(15, 6))

        assert best.opponent_draws == 0
        assert answered.opponent_draws >= 1
        # Chimera the King can still take a card out of that hand in the End Phase
        assert 5 + answered.opponent_draws - 1 <= len(answered.board.player1.hand) <= 5 + answered.opponent_draws

    def test_a_price_on_draws_makes_the_search_give_fewer(self, deck):
        free = search_for(deck, SWORDKNIGHT_WITHOUT_ASH, FUWALOS)
        best, offer = self.fuwalos_first(free)
        dear = search_for(deck, SWORDKNIGHT_WITHOUT_ASH, FUWALOS, draw_price=200)

        without_price = free.answer(best, offer, 0, iterations=(15, 6))
        with_price = dear.answer(best, offer, 0, iterations=(15, 6))

        assert with_price.opponent_draws < without_price.opponent_draws

    def test_our_ash_blossom_can_answer_it(self, deck):
        search = search_for(deck, SWORDKNIGHT_WITH_ASH, FUWALOS, draw_price=200)
        best, offer = self.fuwalos_first(search)

        answered = search.answer(best, offer, 0, iterations=(15, 6))

        assert answered.steps[0].action.action_type == "CHAIN"
        assert "Ash Blossom & Joyous Spring" in answered.steps[0].action.description
        assert answered.opponent_draws == 0
        assert ASH in [card.code for card in answered.board.player0.graveyard]


class TestDeclaringACardName:
    def test_the_names_offered_are_the_hand_traps_the_opponent_still_holds(self, deck):
        player = search_for(deck, RABBIT_HAND, [ASH, ASH, VEILER]).player

        assert [action.card_code for action in player.declarations(used=[])] == [ASH, VEILER]
        assert [action.card_code for action in player.declarations(used=[ASH])] == [ASH, VEILER]
        assert [action.card_code for action in player.declarations(used=[ASH, ASH])] == [VEILER]
        assert player.declarations(used=[ASH, ASH, VEILER]) == []

    def test_with_no_hand_trap_there_is_nothing_to_declare(self, deck):
        assert search_for(deck, RABBIT_HAND, None).player.declarations(used=[]) == []


class TestOneWindowOneCard:
    def test_two_cards_offered_against_the_same_activation_are_the_same_window(self, deck):
        search = search_for(deck, RABBIT_HAND, [ASH, GHOST_OGRE])
        best = search.best_line(iterations=(15, 6))

        by_window = {}
        for offer in best.offers:
            by_window.setdefault(offer.window, set()).add(offer.card)

        assert {ASH, GHOST_OGRE} in by_window.values()

    def test_a_hand_trap_already_used_is_followed_only_by_later_windows(self, deck):
        search = search_for(deck, RABBIT_HAND, [ASH, GHOST_OGRE])
        best = search.best_line(iterations=(15, 6))
        after_one = search.worst_interruption(best, iterations=(6, 3), card=ASH)

        after_two = search.worst_interruption(after_one, iterations=(6, 3))

        if after_two is not None:
            first, second = after_two.interruptions
            assert second.window > first.window


class TestFirstChance:
    """The opponent who cannot see our hand (PolicySearch.first_chances)."""

    RULE = FirstChance([Use(ASH, EFFECT), Use(GHOST_OGRE, EFFECT), Use(VEILER, MONSTER)])

    def test_an_offer_says_what_it_answers(self, deck):
        search = search_for(deck, RABBIT_HAND, [ASH, VEILER])

        best = search.best_line(iterations=(15, 6))

        ash = [offer for offer in best.offers if offer.card == ASH]
        assert ash and all(offer.chained and offer.by == 0 for offer in ash)
        veiler = [offer for offer in best.offers if offer.card == VEILER]
        assert any(not offer.chained and offer.by == -1 for offer in veiler)     # after a summon
        assert any(offer.chained and offer.location == LOCATION_MZONE for offer in veiler)

    def test_ash_blossom_is_used_on_the_first_effect_it_can_negate(self, deck):
        search = search_for(deck, RABBIT_HAND, [ASH, VEILER])
        best = search.best_line(iterations=(15, 6))

        after = search.first_chances(best, self.RULE, [ASH], iterations=(6, 3))

        (used,) = after.interruptions
        assert used.card == ASH
        assert used.window == min(offer.window for offer in best.offers if offer.card == ASH)
        assert after.valid and after.steps[:used.step] == best.steps[:used.step]
        assert ASH in [card.code for card in after.board.player1.graveyard]

    def test_effect_veiler_waits_for_a_monster_to_activate_and_targets_it(self, deck):
        search = search_for(deck, RABBIT_HAND, [ASH, VEILER])
        best = search.best_line(iterations=(15, 6))

        after = search.first_chances(best, self.RULE, [VEILER], iterations=(6, 3))

        (used,) = after.interruptions
        assert used.chained and used.location == LOCATION_MZONE
        assert used.target == used.code
        assert all(offer.window >= used.window for offer in best.offers
                   if offer.card == VEILER and self.RULE.good(offer))
        assert any(offer.window < used.window for offer in best.offers if offer.card == VEILER)

    def test_two_cards_are_each_used_at_their_own_first_chance(self, deck):
        search = search_for(deck, RABBIT_HAND, [ASH, VEILER])
        best = search.best_line(iterations=(15, 6))

        after = search.first_chances(best, self.RULE, [ASH, VEILER], iterations=(6, 3))

        windows = [used.window for used in after.interruptions]
        assert windows == sorted(set(windows))
        assert after.interruptions[0].window == self.RULE.first(best, [ASH, VEILER]).window
        for at, used in enumerate(after.interruptions):
            assert self.RULE.good(used)
            assert used.target in (0, used.code)
            assert at == 0 or used.card != after.interruptions[at - 1].card

    def test_a_card_the_opponent_does_not_hold_is_not_used(self, deck):
        search = search_for(deck, RABBIT_HAND, [ASH, VEILER])
        best = search.best_line(iterations=(15, 6))

        assert search.first_chances(best, self.RULE, [], iterations=(6, 3)) is best

    def test_answers_already_found_are_not_searched_again(self, deck):
        search = search_for(deck, RABBIT_HAND, [ASH, VEILER])
        best = search.best_line(iterations=(15, 6))
        known = {}
        alone = search.first_chances(best, self.RULE, [ASH], iterations=(6, 3), known=known)
        played = search.player.lines_played

        again = search.first_chances(best, self.RULE, [ASH], iterations=(6, 3), known=known)
        both = search.first_chances(best, self.RULE, [ASH, VEILER], iterations=(6, 3), known=known)

        assert again is alone
        assert both.interruptions[0].window == self.RULE.first(best, [ASH, VEILER]).window
        if self.RULE.first(best, [ASH, VEILER]).card == ASH:
            assert len(known) <= 2
            assert search.player.lines_played - played <= 6 * 3 + 1

    def test_a_finished_answer_is_forgotten_and_found_the_same_again(self, deck):
        search = search_for(deck, RABBIT_HAND, [ASH, VEILER])
        best = search.best_line(iterations=(15, 6))
        remembered = search.player._points

        after = search.first_chances(best, self.RULE, [ASH, VEILER], iterations=(6, 3))

        assert after.interruptions
        assert set(search.player.memory) == {((), 400)}
        assert search.player._points == remembered
        again = search_for(deck, RABBIT_HAND, [ASH, VEILER])
        again.player.remember = False
        same = again.first_chances(again.best_line(iterations=(15, 6)), self.RULE, [ASH, VEILER], iterations=(6, 3))
        assert same.descriptions() == after.descriptions()
