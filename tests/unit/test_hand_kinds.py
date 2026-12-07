"""Unit tests for ranking builds against several hand traps by counting kinds of hand."""

import math

import pytest

from ygo_combo.hand_kinds import (
    NO_HAND_TRAP,
    NOTHING,
    CardClass,
    Cell,
    Fill,
    Kind,
    Measurement,
    Model,
    blank_mixes,
    kind_rows,
    linear,
    list_numbers,
    opposing_hands,
    set_column,
    share_kept,
    summarize,
    weighted_hands,
)

STARTS = ("starter",)
STARTER = CardClass("starter", True, True)
EXTENDER = CardClass("extender", False, False)
FUSION = CardClass("fusion", False, False)
BEAST = CardClass(None, True, True)         # a material that starts nothing
BRICK = CardClass(None, False, False)

ONE = Kind("starter", ("starter",))
TWO = Kind("starter, extender", ("extender", "starter"))
SENDS = Kind("extender", ("extender",), spare_monster=True)
FUSES = Kind("fusion, a starter", ("fusion",), materials=2, material_starts=True)
FUSES_COLD = Kind("fusion, no starter", ("fusion",), materials=2)

ASH, VEILER, DRAWS = "Ash", "Veiler", "Fuwalos"
OPPONENT = {ASH: 3, VEILER: 4, DRAWS: 3}


def hand(*classes):
    return summarize(classes, STARTS)


def cells(none, ash, veiler, used=0.0):
    return {NO_HAND_TRAP: Cell(none, used, 1, True), ASH: Cell(ash, used, 1, True),
            VEILER: Cell(veiler, used, 1, True)}


def model(kinds=(ONE, TWO), second_hit=0.5, unanswered=0.4, **rows):
    rows = rows or {"starter": cells(200, 10, 20), "starter, extender": cells(240, 120, 100)}
    return Model(kinds=kinds, rows=rows, opponent=OPPONENT, deck_size=40, draws=DRAWS,
                 second_hit=second_hit, unanswered_draws=unanswered, monster_roles=("starter",))


SEVENTEEN = {"Ash": 3, "Fuwalos": 3, "Ogre": 3, "Meister": 2, "Veiler": 4, "Droll": 1, "Nibiru": 1}


class TestOpposingHands:

    def test_chances_add_up_to_one(self):
        assert sum(chance for _, chance in opposing_hands(SEVENTEEN, 40)) == pytest.approx(1.0)

    def test_no_hand_trap_is_five_cards_from_the_rest_of_the_deck(self):
        chances = dict(opposing_hands(SEVENTEEN, 40))
        assert chances[()] == pytest.approx(math.comb(23, 5) / math.comb(40, 5))

    def test_one_combination_by_hand(self):
        chances = dict(opposing_hands(SEVENTEEN, 40))
        ways = math.comb(3, 2) * math.comb(1, 1) * math.comb(23, 2)
        assert chances[(("Ash", 2), ("Droll", 1))] == pytest.approx(ways / math.comb(40, 5))

    def test_the_seventeen_hand_traps_of_the_readme(self):
        """README, 'What the pilot changes': none in 5% of games, two or more in 72%."""
        by_count = [0.0] * 6
        for held, chance in opposing_hands(SEVENTEEN, 40):
            by_count[sum(copies for _, copies in held)] += chance
        assert by_count[0] == pytest.approx(0.051, abs=0.001)
        assert sum(by_count[2:]) == pytest.approx(0.72, abs=0.005)

    def test_more_hand_traps_than_cards_is_refused(self):
        with pytest.raises(ValueError):
            opposing_hands({"Ash": 41}, 40)


WEIGHTS = {"Ash": 1.0, "Veiler": 2.0, "Droll": 1 / 3}


class TestWeightedHands:

    def test_chances_add_up_to_one(self):
        assert sum(chance for _, chance in weighted_hands(WEIGHTS, 18, 40)) == pytest.approx(1.0)

    def test_the_number_held_is_counted_exactly_from_the_number_in_the_deck(self):
        held = [0.0] * 6
        for cards, chance in weighted_hands(WEIGHTS, 18, 40):
            held[sum(copies for _, copies in cards)] += chance
        for cards in range(6):
            assert held[cards] == pytest.approx(math.comb(18, cards) * math.comb(22, 5 - cards) / math.comb(40, 5))

    def test_which_card_each_is_follows_the_weights(self):
        chances = dict(weighted_hands(WEIGHTS, 18, 40))
        one = math.comb(18, 1) * math.comb(22, 4) / math.comb(40, 5)
        assert chances[(("Ash", 1),)] == pytest.approx(one * 1 / (10 / 3))
        assert chances[(("Droll", 1),)] == pytest.approx(chances[(("Ash", 1),)] / 3)
        two = math.comb(18, 2) * math.comb(22, 3) / math.comb(40, 5)
        assert chances[(("Ash", 1), ("Veiler", 1))] == pytest.approx(two * 2 * 0.3 * 0.6)

    def test_a_card_at_weight_zero_is_never_held(self):
        assert all("Nibiru" not in dict(cards) for cards, _ in weighted_hands({**WEIGHTS, "Nibiru": 0}, 18, 40))

    def test_no_hand_traps_in_the_deck(self):
        assert weighted_hands(WEIGHTS, 0, 40) == [((), 1.0)]

    def test_more_hand_traps_than_cards_or_a_weight_below_zero_is_refused(self):
        with pytest.raises(ValueError):
            weighted_hands(WEIGHTS, 41, 40)
        with pytest.raises(ValueError):
            weighted_hands({"Ash": -1.0}, 18, 40)

    def test_a_model_counts_against_the_hands_it_is_given(self):
        hands = weighted_hands({ASH: 1.0, VEILER: 1.0, DRAWS: 1.0}, 18, 40)
        given = Model(kinds=(ONE, TWO), rows={"starter": cells(200, 10, 20), "starter, extender": cells(240, 120, 100)},
                      opponent=OPPONENT, deck_size=40, draws=DRAWS, second_hit=0.5, unanswered_draws=0.4,
                      monster_roles=("starter",), hands=hands)
        assert given.chances()[0] == pytest.approx(math.comb(22, 5) / math.comb(40, 5))
        assert given.chances() != pytest.approx(model().chances())


class TestKind:
    def test_a_hand_holds_a_kind_whatever_else_it_holds(self):
        assert ONE.held_by(hand(STARTER, BRICK))
        assert TWO.held_by(hand(STARTER, EXTENDER, STARTER))
        assert not TWO.held_by(hand(STARTER, STARTER))

    def test_a_scored_hand_counts_only_when_it_is_exactly_the_kind(self):
        assert ONE.is_exactly(hand(STARTER))
        assert not ONE.is_exactly(hand(STARTER, BRICK))
        assert not ONE.is_exactly(hand(STARTER, STARTER))
        assert TWO.is_exactly(hand(EXTENDER, STARTER))

    def test_two_copies_of_a_role_need_two_cards(self):
        both = Kind("two starters", ("starter", "starter"))
        assert both.held_by(hand(STARTER, STARTER)) and not both.held_by(hand(STARTER))
        assert both.is_exactly(hand(STARTER, STARTER))

    def test_fusion_needs_its_materials(self):
        assert FUSES.held_by(hand(FUSION, STARTER, BEAST))
        assert not FUSES.held_by(hand(FUSION, STARTER))
        assert not FUSES.held_by(hand(FUSION, BEAST, BEAST))    # no material that starts
        assert FUSES_COLD.held_by(hand(FUSION, BEAST, BEAST))

    def test_a_scored_fusion_hand_goes_to_one_fusion_kind_only(self):
        warm, cold = hand(FUSION, STARTER, BEAST), hand(FUSION, BEAST, BEAST)
        assert FUSES.is_exactly(warm) and not FUSES_COLD.is_exactly(warm)
        assert FUSES_COLD.is_exactly(cold) and not FUSES.is_exactly(cold)
        assert not FUSES.is_exactly(hand(FUSION, FUSION, STARTER, BEAST))

    def test_from_file(self):
        kind = Kind.from_file({"name": "k", "roles": ["starter", "extender"], "spare_monster": True})
        assert kind.roles == ("extender", "starter") and kind.spare_monster and kind.row == "k"
        assert Kind.from_file({"name": "k", "roles": ["x"], "scored_as": "other"}).row == "other"


class TestKindRows:
    def test_means_over_the_hands_that_are_exactly_the_kind(self):
        rows = kind_rows([ONE, TWO], [
            Measurement(hand(STARTER), 4, True, {NO_HAND_TRAP: (200, 4), ASH: (10, 4)}),
            Measurement(hand(STARTER), 4, True, {NO_HAND_TRAP: (240, 3), ASH: (30, 2)}),
            Measurement(hand(STARTER, BRICK), 3, True, {NO_HAND_TRAP: (999, 3)}),
        ])
        assert set(rows) == {"starter"}
        assert rows["starter"][NO_HAND_TRAP] == (220, 0.5, 2, True)
        assert rows["starter"][ASH] == (20, 1.0, 2, True)

    def test_the_full_answer_search_is_used_where_there_is_one_column_by_column(self):
        rows = kind_rows([ONE], [
            Measurement(hand(STARTER), 4, False, {ASH: (10, 4), VEILER: (50, 4)}),
            Measurement(hand(STARTER), 4, True, {ASH: (90, 4)}),
        ])
        assert rows["starter"][ASH] == (90, 0, 1, True)
        assert rows["starter"][VEILER] == (50, 0, 1, False)

    def test_a_kind_scored_as_another_takes_no_hands_of_its_own(self):
        stand_in = Kind("fetcher", ("starter",), scored_as="starter")
        rows = kind_rows([stand_in], [Measurement(hand(STARTER), 4, True, {ASH: (10, 4)})])
        assert rows == {}


class TestShares:
    def test_share_kept_is_a_ratio_of_sums(self):
        assert share_kept([(10, 100), (40, 100), (0, 0)]) == pytest.approx(0.25)

    def test_nothing_to_take_a_share_of(self):
        with pytest.raises(ValueError):
            share_kept([(0, 0)])


class TestBlankMixes:
    def test_chances_add_up_and_match_the_count_by_hand(self):
        fill = Fill(answers=3, monsters=10, others=1)
        mixes = blank_mixes(fill, 2)
        assert sum(chance for _, _, chance in mixes) == pytest.approx(1.0)
        no_answer = sum(chance for answers, _, chance in mixes if answers == 0)
        assert no_answer == pytest.approx(math.comb(11, 2) / math.comb(14, 2))

    def test_a_blank_that_is_no_monster(self):
        mixes = blank_mixes(Fill(answers=0, monsters=1, others=1), 1)
        assert sorted(mixes) == [(0, False, 0.5), (0, True, 0.5)]

    def test_no_blanks(self):
        assert blank_mixes(Fill(3, 10, 1), 0) == [(0, False, 1.0)]


class TestOutcome:
    def test_no_hand_trap(self):
        assert model().outcome(ONE, {}, blanks=4, answers=0) == (200, 4)

    def test_several_cards_the_worst_alone_then_a_share_for_each_further_card(self):
        m = model()
        assert m.outcome(TWO, {ASH: 1}, 3, 0) == (120, 3)
        assert m.outcome(TWO, {ASH: 1, VEILER: 1}, 3, 0) == (50, 3)     # Veiler's 100, halved
        assert m.outcome(TWO, {ASH: 2, VEILER: 1}, 3, 0) == (25, 3)

    def test_a_set_of_cards_that_was_scored_is_read_as_scored(self):
        both = {**cells(240, 120, 100), set_column([VEILER, ASH]): Cell(90, 0.0, 1, True)}
        m = model(rows=None, **{"starter": cells(200, 10, 20), "starter, extender": both})
        assert m.outcome(TWO, {ASH: 1, VEILER: 1}, 3, 0) == (90, 3)
        assert m.outcome(TWO, {ASH: 1, VEILER: 2}, 3, 0) == (45, 3)     # the pair inside it, halved once
        assert m.outcome(ONE, {ASH: 1, VEILER: 1}, 3, 0) == (5, 3)      # this kind was not scored against it

    def test_an_unscored_set_is_the_worst_of_the_largest_scored_sets_inside_it(self):
        row = {**cells(240, 120, 100), set_column([ASH, VEILER]): Cell(90, 0.0, 1, True),
               set_column([VEILER, VEILER]): Cell(60, 1.0, 1, True)}
        cell, beyond = Model.against(row, [ASH, VEILER, VEILER])
        assert (cell.board, cell.used, beyond) == (60, 1.0, 1)
        assert Model.against(row, [ASH, ASH]) == (row[ASH], 1)

    def test_two_sets_with_the_same_board_are_told_apart_the_same_way_every_run(self):
        # Ash and Veiler leave the same board but used up different numbers of cards: which
        # one stands for Ash + Veiler must not depend on the order a set happens to come out in
        row = {NO_HAND_TRAP: Cell(200, 0.0, 1, True), ASH: Cell(50, 2.0, 1, True), VEILER: Cell(50, 0.0, 1, True)}
        assert Model.against(row, [ASH, VEILER]) == (row[ASH], 1)
        assert Model.against(row, [VEILER, ASH]) == (row[ASH], 1)

    def test_further_copies_of_a_card_used_once_a_turn_do_nothing(self):
        m = Model(kinds=(ONE, TWO), rows={"starter": cells(200, 10, 20), "starter, extender": cells(240, 120, 100)},
                  opponent=OPPONENT, deck_size=40, draws=DRAWS, second_hit=0.5, unanswered_draws=0.4,
                  monster_roles=("starter",), one_a_turn=frozenset({ASH}))
        assert m.outcome(TWO, {ASH: 3}, 3, 0) == (120, 3)
        assert m.outcome(TWO, {ASH: 2, VEILER: 2}, 3, 0) == (25, 3)     # Veiler's 100, two further cards

    def test_the_card_that_draws_is_negated_by_an_answer_which_is_then_not_kept(self):
        assert model().outcome(ONE, {DRAWS: 1}, blanks=4, answers=1) == (200, 3)

    def test_unanswered_it_takes_its_share_on_top_of_the_other_cards(self):
        m = model()
        assert m.outcome(ONE, {DRAWS: 1}, 4, 0) == (pytest.approx(80), 4)
        assert m.outcome(ONE, {DRAWS: 2, ASH: 1}, 4, 1) == (pytest.approx(4), 3)

    def test_cards_the_line_used_up_are_not_kept(self):
        m = model(rows=None, **{"starter": cells(200, 10, 20, used=1.5),
                                "starter, extender": cells(240, 120, 100)})
        assert m.outcome(ONE, {}, blanks=4, answers=0) == (200, 2.5)
        assert m.outcome(ONE, {}, blanks=1, answers=0) == (200, 0)

    def test_a_kind_with_no_scored_hand_is_refused(self):
        with pytest.raises(ValueError, match="starter, extender"):
            model(rows=None, starter=cells(200, 10, 20))


class TestWorth:
    FILL = Fill(answers=3, monsters=8, others=3)

    def test_parts_by_number_of_opposing_hand_traps_add_up_to_the_average(self):
        m = model()
        worth = m.worth(ONE, 4, self.FILL, False)
        expected = sum(
            mix * chance * m.outcome(ONE, dict(held), 4, answers)[0]
            for answers, _, mix in blank_mixes(self.FILL, 4)
            for held, chance in opposing_hands(OPPONENT, 40))
        assert sum(worth.board) == pytest.approx(expected)
        assert worth.board[0] == pytest.approx(200 * m.chances()[0])
        assert worth.value(linear(25)) == pytest.approx(sum(worth.board) + 25 * sum(worth.kept))
        assert sum(worth.levels) == pytest.approx(1.0)

    def test_nothing_to_play_keeps_every_blank(self):
        worth = model().worth(None, 3, self.FILL, False)
        assert sum(worth.board) == 0 and sum(worth.kept) == pytest.approx(3)

    def test_a_kind_that_sends_a_monster_needs_one(self):
        m = model(kinds=(SENDS,), rows=None, extender=cells(160, 0, 40))
        no_monster = Fill(answers=0, monsters=0, others=5)
        assert sum(m.worth(SENDS, 2, no_monster, False).board) == 0
        assert sum(m.worth(SENDS, 2, no_monster, True).board) > 0
        assert sum(m.worth(SENDS, 2, self.FILL, False).board) > 0

    def test_the_best_kind_is_judged_over_everything_the_opponent_may_hold(self):
        m = model()
        both = hand(STARTER, EXTENDER)
        assert m.best(both, 3, self.FILL, linear(25))[0] == TWO
        assert m.best(hand(STARTER), 4, self.FILL, linear(25))[0] == ONE
        assert m.best(hand(BRICK), 4, self.FILL, linear(25))[0] is None

    def test_a_curve_can_count_the_first_kept_card_for_more_than_the_rest(self):
        m = model(rows=None, **{"starter": cells(40, 0, 0), "starter, extender": cells(240, 120, 100)})
        flat, first = linear(50), (0, 150, 175, 190, 200, 201)
        nothing, starter = m.worth(None, 5, self.FILL, False), m.worth(ONE, 4, self.FILL, False)
        assert nothing.value(flat) == pytest.approx(250)
        assert nothing.value(first) == pytest.approx(201)
        # Every card the same: five kept cards beat a starter and four. The first worth most: they do not
        assert nothing.value(flat) > starter.value(flat)
        assert nothing.value(first) < starter.value(first)

    def test_cards_used_in_part_are_split_between_two_levels(self):
        m = model(rows=None, **{"starter": cells(200, 10, 20, used=1.5),
                                "starter, extender": cells(240, 120, 100)})
        worth = m.worth(ONE, 4, Fill(answers=0, monsters=8, others=6), False)
        assert worth.levels == pytest.approx((0, 0, 0.5, 0.5, 0, 0))
        assert worth.value((0, 10, 20, 40, 0, 0)) == pytest.approx(sum(worth.board) + 30)

    def test_the_best_kind_asked_twice_is_the_same_answer(self):
        counted = model()
        first = counted.best(hand(STARTER, EXTENDER), 3, self.FILL, linear(25))
        assert counted.best(hand(STARTER, EXTENDER), 3, self.FILL, linear(25)) is first
        assert counted.best(hand(STARTER, EXTENDER), 3, self.FILL, linear(10)) is not first
        assert first[0] is TWO

    def test_a_spare_monster_among_the_engine_cards(self):
        m = model()
        assert not m.spare(TWO, hand(STARTER, EXTENDER))     # the starter is the kind's own
        assert m.spare(TWO, hand(STARTER, EXTENDER, BEAST))


class TestListNumbers:
    FILL = Fill(answers=3, monsters=10, others=1)

    def numbers(self, m, classes, build, weights=(25.0,)):
        curves = {weight: linear(weight) for weight in weights}
        return list_numbers(m, classes, build, self.FILL, curves, STARTS)

    def test_kind_shares_add_up_and_count_the_hands(self):
        classes, build = [STARTER, BRICK, None], [6, 20, 14]
        numbers = self.numbers(model(kinds=(ONE,)), classes, build)[25.0]
        no_starter = math.comb(34, 5) / math.comb(40, 5)
        assert sum(numbers.kinds.values()) == pytest.approx(1.0)
        assert numbers.kinds[NOTHING] == pytest.approx(no_starter)
        assert numbers.kinds["starter"] == pytest.approx(1 - no_starter)
        assert numbers.value == pytest.approx(sum(numbers.board) + 25 * sum(numbers.kept))

    def test_cards_of_one_class_are_dealt_as_one_card(self):
        m = model(kinds=(ONE,))
        apart = self.numbers(m, [STARTER, STARTER, BRICK, BRICK, None], [3, 3, 12, 8, 14])[25.0]
        merged = self.numbers(m, [STARTER, BRICK, None], [6, 20, 14])[25.0]
        assert apart.value == pytest.approx(merged.value)
        assert apart.kinds["starter"] == pytest.approx(merged.kinds["starter"])

    def test_a_kept_card_weighs_what_it_is_given(self):
        numbers = self.numbers(model(kinds=(ONE,)), [STARTER, BRICK, None], [6, 20, 14], (0.0, 50.0))
        assert numbers[50.0].value - numbers[0.0].value == pytest.approx(50 * sum(numbers[50.0].kept))

    @pytest.mark.parametrize("copies, readme", [(1, 0.063), (2, 0.121), (3, 0.175)])
    def test_chimera_fusion_with_two_of_fifteen_monsters_as_counted_in_the_readme(self, copies, readme):
        """README, 'Steps 1 and 2, run': 6.3%, 12.1% and 17.5% of hands with one to three copies."""
        m = model(kinds=(FUSES_COLD,), rows=None, **{"fusion, no starter": cells(200, 60, 90)})
        fill = Fill(answers=3, monsters=10, others=40 - 15 - copies - 13)
        numbers = list_numbers(m, [BEAST, FUSION, None], [15, copies, fill.cards], fill,
                               {25.0: linear(25)}, STARTS)
        by_hand = sum(
            math.comb(copies, held) * math.comb(15, monsters) * math.comb(fill.cards, 5 - held - monsters)
            for held in range(1, copies + 1) for monsters in range(2, 6 - held)
        ) / math.comb(40, 5)
        assert numbers[25.0].kinds["fusion, no starter"] == pytest.approx(by_hand)
        assert by_hand == pytest.approx(readme, abs=0.0006)

    def test_the_fill_must_be_the_builds_non_engine_cards(self):
        with pytest.raises(ValueError):
            self.numbers(model(kinds=(ONE,)), [STARTER, None], [6, 10])
