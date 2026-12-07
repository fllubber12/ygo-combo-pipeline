"""Unit tests for the recount across a grid of inputs and the ledger of deals (no engine)."""

import math

import pytest

from ygo_combo.hand_kinds import (
    NO_HAND_TRAP,
    CardClass,
    Cell,
    Fill,
    Kind,
    Model,
    linear,
    list_numbers,
    summarize,
)
from ygo_combo.input_grid import (
    DealTable,
    Decision,
    Valuer,
    band,
    deals_of,
    decisions_of,
    describe,
    gain,
    ledger,
    merged,
    reshape,
    reshaped,
    sign,
    verdict,
)

STARTS = ("starter",)
STARTER = CardClass("starter", True, True)
EXTENDER = CardClass("extender", False, False)
BRICK = CardClass(None, False, False)
ONE = Kind("starter", ("starter",))
TWO = Kind("starter, extender", ("extender", "starter"))
ASH, VEILER, DRAWS = "Ash", "Veiler", "Fuwalos"
CURVES = {"10": linear(10), "25": linear(25)}


def cells(none, ash, veiler, used=0.0):
    return {NO_HAND_TRAP: Cell(none, used, 1, True), ASH: Cell(ash, used, 1, True),
            VEILER: Cell(veiler, used, 1, True)}


def model(starter=200.0, pair=240.0):
    rows = {"starter": cells(starter, 10, 20), "starter, extender": cells(pair, 120, 100)}
    return Model(kinds=(ONE, TWO), rows=rows, opponent={ASH: 3, VEILER: 4, DRAWS: 3}, deck_size=40,
                 draws=DRAWS, second_hit=0.5, unanswered_draws=0.4, monster_roles=("starter",))


CLASSES = [STARTER, EXTENDER, BRICK, None]


def worth_in(a_model, fill):
    curve = CURVES["25"]

    def worth(summary, blanks):
        kind, found = a_model.best(summary, blanks, fill, curve)
        return found.value(curve), kind
    return worth


class TestReshape:
    def test_the_order_of_two_boards_is_kept_and_one_board_keeps_its_score(self):
        for power in (0.5, 2):
            shape = reshape(power, 250)
            assert shape(250) == pytest.approx(250)
            assert shape(40) < shape(90) < shape(250) < shape(300)

    def test_a_power_below_one_lifts_a_small_board_and_above_one_lowers_it(self):
        assert reshape(0.5, 250)(100) > 100 > reshape(2, 250)(100)

    def test_nothing_stays_nothing(self):
        assert reshape(0.5, 250)(0) == 0
        assert reshape(2, 250)(-5) == -5

    def test_a_power_or_fixed_board_of_zero_is_refused(self):
        with pytest.raises(ValueError):
            reshape(0, 250)
        with pytest.raises(ValueError):
            reshape(2, 0)


RECORD = {
    "hand": ["Starter"], "best_line": "high",
    "lines": {"high": {"board_score": 150.0, "non_engine_in_hand": 2},
              "safe": {"board_score": 100.0, "non_engine_in_hand": 0}},
    "cards": {ASH: {"against": {"high": {"board_score": 50.0, "non_engine_in_hand": 2},
                                "safe": {"offers": 0, "before": 100.0}}}},
    "pairs": {f"{ASH} + {VEILER}": {"against": {"high": {"board_score": 25.0, "non_engine_in_hand": 1}}}},
}


class TestReshaped:

    def test_the_board_is_reshaped_and_the_points_for_kept_cards_stay(self):
        shape = reshape(2, 100)
        changed = reshaped([RECORD], shape, 25)[0]
        assert changed["lines"]["high"]["board_score"] == pytest.approx(shape(100) + 50)
        assert changed["lines"]["safe"]["board_score"] == pytest.approx(shape(100))
        assert changed["cards"][ASH]["against"]["high"]["board_score"] == pytest.approx(shape(0) + 50)
        assert changed["pairs"][f"{ASH} + {VEILER}"]["against"]["high"]["board_score"] == pytest.approx(25.0)

    def test_a_line_the_card_was_never_offered_on_still_names_its_line(self):
        changed = reshaped([RECORD], reshape(0.5, 250), 25)[0]
        assert changed["cards"][ASH]["against"]["safe"]["before"] == changed["lines"]["safe"]["board_score"]

    def test_the_hands_read_from_the_file_are_not_changed(self):
        reshaped([RECORD], reshape(2, 100), 25)
        assert RECORD["lines"]["high"]["board_score"] == 150.0


class TestDeals:
    def test_chances_add_up_to_one(self):
        deals = deals_of(merged(CLASSES, (3, 2, 5, 30)), 5, STARTS)
        assert sum(deals.values()) == pytest.approx(1.0)

    def test_one_hand_by_hand(self):
        deals = deals_of(merged(CLASSES, (3, 2, 5, 30)), 5, STARTS)
        key = (summarize([STARTER, STARTER], STARTS), 3)
        assert deals[key] == pytest.approx(math.comb(3, 2) * math.comb(30, 3) / math.comb(40, 5))

    def test_cards_alike_in_class_are_one_card(self):
        apart = merged([STARTER, STARTER, None], (2, 1, 37))
        assert apart == merged([STARTER, None], (3, 37))

    def test_a_table_is_shared_by_lists_with_the_same_classes(self):
        table = DealTable(5, STARTS)
        first = table.of([STARTER, STARTER, None], (2, 1, 37))
        assert table.of([STARTER, None], (3, 37)) is first
        assert sum(first[1]) == pytest.approx(1.0)


class TestValuer:
    @pytest.mark.parametrize("build", [(3, 2, 5, 30), (9, 0, 0, 31), (1, 3, 10, 26)])
    def test_a_list_is_worth_what_the_counter_says_at_every_curve(self, build):
        fill = Fill(3, 10, build[-1] - 13)
        table = DealTable(5, STARTS)
        ours = Valuer(model(), table.keys, CURVES).list(table.of(CLASSES, build), fill)
        theirs = list_numbers(model(), CLASSES, build, fill, CURVES, STARTS)
        assert ours == pytest.approx({name: numbers.value for name, numbers in theirs.items()}, abs=1e-9)

    def test_a_hand_met_after_the_valuer_was_made_is_still_valued(self):
        table = DealTable(5, STARTS)
        valuer = Valuer(model(), table.keys, CURVES)
        fill = Fill(3, 10, 17)
        assert valuer.list(table.of(CLASSES, (3, 2, 5, 30)), fill)["25"] > 0


LISTS = [("a", {"X": x, "Y": y}, ()) for x in (0, 1, 2) for y in (0, 1)] + [("b", {"X": 0, "Y": 0}, ())]
CORES = {"a": {"X": 0, "Y": 0}, "b": {"X": 0, "Y": 0}}
VARY = {"X": [0, 1, 2], "Y": [0, 1]}


class TestDecisions:
    def by_name(self):
        return {decision.name: decision for decision in decisions_of(LISTS, CORES, VARY)}

    def test_a_further_copy_pairs_the_lists_that_differ_by_it_alone(self):
        second = self.by_name()["a: X, copy 2, for a non-engine card"]
        assert second.group == "copy"
        assert sorted(second.pairs) == [(2, 4), (3, 5)]     # (X1,Y0)->(X2,Y0) and (X1,Y1)->(X2,Y1)

    def test_a_swap_keeps_the_number_of_non_engine_cards(self):
        swap = self.by_name()["a: one more X for one Y"]
        assert swap.group == "swap"
        assert sorted(swap.pairs) == [(1, 2), (3, 4)]       # (X0,Y1)->(X1,Y0) and (X1,Y1)->(X2,Y0)

    def test_one_core_for_another_with_the_varied_cards_the_same(self):
        core = self.by_name()["the b core for the a core, the varied cards the same"]
        assert core.pairs == ((0, 6),)

    def test_a_decision_no_pair_of_lists_speaks_to_is_left_out(self):
        assert not any(name.startswith("b:") for name in self.by_name())

    def test_the_number_is_the_mean_over_the_pairs_with_its_smallest_and_largest(self):
        found = gain(Decision("d", "copy", ((0, 1), (2, 3))), [10.0, 13.0, 20.0, 19.0])
        assert found == (1.0, -1.0, 3.0)


AXES = {"weight": ["10", "25", "50"], "reading": ["blind", "aware"]}
HOME = {"weight": "25", "reading": "blind"}


def numbers(**cells):
    """Every cell at +1 except those named weight_reading=number."""
    found = {(weight, reading): 1.0 for weight in AXES["weight"] for reading in AXES["reading"]}
    for name, number in cells.items():
        found[tuple(name.split("_"))] = number
    return found


class TestVerdict:
    def test_a_sign_kept_in_every_cell_holds(self):
        found = verdict(numbers(**{"50_aware": 0.2}), AXES, HOME)
        assert found.holds and found.against == 0 and found.cells == 6
        assert (found.reference, found.low, found.high) == (1.0, 0.2, 1.0)

    def test_a_sign_that_turns_with_one_input_names_the_input_and_where(self):
        found = verdict(numbers(**{"50_blind": -2.0, "50_aware": -3.0}), AXES, HOME)
        assert not found.holds and found.against == 2
        assert found.alone == {"weight": ["50"]} and found.together is None

    def test_a_sign_that_turns_only_with_two_inputs_moved_says_so(self):
        found = verdict(numbers(**{"50_aware": -1.0}), AXES, HOME)
        assert not found.holds and found.alone == {} and found.together == ("50", "aware")

    def test_level_at_the_reference_cell_does_not_hold(self):
        found = verdict(numbers(**{"25_blind": 0.0}), AXES, HOME)
        assert not found.holds and found.against == 5

    def test_sign_treats_a_rounding_error_as_level(self):
        assert (sign(1e-12), sign(0.01), sign(-0.01)) == (0, 1, -1)

    def test_the_band_for_a_sign_that_holds_and_one_that_does_not(self):
        holds = band(verdict(numbers(**{"50_aware": 0.2}), AXES, HOME))
        assert "under 0.2" in holds and "from 1.0 up" in holds
        turns = band(verdict(numbers(**{"50_aware": -3.0}), AXES, HOME))
        assert turns.startswith("depends on the cell for any margin under 3.0")


class TestLedger:
    FIRST = (3, 2, 5, 30)
    SECOND = (3, 1, 5, 31)      # one extender fewer, one non-engine card more

    def rows(self, first=None, second=None):
        first, second = first or self.FIRST, second or self.SECOND
        fills = Fill(3, 10, first[-1] - 13), Fill(3, 10, second[-1] - 13)
        return ledger(merged(CLASSES, first), merged(CLASSES, second), worth_in(model(), fills[0]),
                      worth_in(model(), fills[1]), 5, STARTS), fills

    def test_the_rows_add_up_to_the_difference_between_the_lists_values(self):
        rows, fills = self.rows()
        values = [list_numbers(model(), CLASSES, build, fill, {"25": linear(25)}, STARTS)["25"].value
                  for build, fill in zip((self.FIRST, self.SECOND), fills)]
        assert sum(row.adds for row in rows) == pytest.approx(values[0] - values[1], abs=1e-9)
        assert sum(row.chance for row in rows) == pytest.approx(1.0)

    def test_seven_deals_in_eight_hold_no_card_that_differs_when_one_card_does(self):
        rows, _ = self.rows()
        same = [row for row in rows if row.drawn == 0]
        assert sum(row.chance for row in same) == pytest.approx(math.comb(39, 5) / math.comb(40, 5))
        assert all(row.first == row.second for row in same)
        assert all(row.first != row.second for row in rows if row.drawn)

    def test_a_deal_with_the_card_that_differs_is_a_different_hand_in_each_list(self):
        rows, _ = self.rows()
        row = next(row for row in rows if row.drawn and row.first == (summarize([STARTER, EXTENDER], STARTS), 3))
        assert row.second == (summarize([STARTER], STARTS), 4)
        assert (row.first_kind, row.second_kind) == ("starter, extender", "starter")

    def test_a_list_against_itself_adds_nothing(self):
        rows, _ = self.rows(self.FIRST, self.FIRST)
        assert all(row.adds == 0 and row.drawn == 0 for row in rows)

    def test_the_largest_rows_come_first(self):
        rows, _ = self.rows()
        assert [abs(row.adds) for row in rows] == sorted((abs(row.adds) for row in rows), reverse=True)

    def test_lists_of_different_sizes_are_refused(self):
        with pytest.raises(ValueError):
            ledger(merged(CLASSES, (3, 2, 5, 30)), merged(CLASSES, (3, 2, 5, 31)), None, None, 5, STARTS)


class TestDescribe:
    def test_a_hand_in_words(self):
        hand = summarize([STARTER, STARTER, EXTENDER, BRICK], STARTS)
        assert describe(hand, 1) == "extender, 2 starter, 1 other engine, 1 non-engine"
        assert describe(summarize([], STARTS), 0) == "nothing"
