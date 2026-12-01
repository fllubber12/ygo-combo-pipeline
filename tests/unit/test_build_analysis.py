"""Unit tests for comparing builds from the scores of their hands."""

import json

import pytest

from ygo_combo.build_analysis import HandOutcome, OutcomeTable, build_metrics, pareto_front

TABLE = OutcomeTable([
    HandOutcome(("Starter",), 200, False),
    HandOutcome(("Searcher",), 150, False),
    HandOutcome(("Piece A",), 0, True),
    HandOutcome(("Piece B",), 0, True),
    HandOutcome(("Piece A", "Piece B"), 180, False),
    HandOutcome(("Piece A", "Starter"), 260, False),
])


class TestOutcomeTable:
    def test_a_hand_is_worth_its_best_combination(self):
        assert TABLE.value(["Starter", "Searcher", "Blank", "Blank", "Blank"]) == (200, False)

    def test_two_cards_that_only_work_together(self):
        assert TABLE.value(["Piece A", "Blank", "Blank", "Blank", "Blank"]) == (0, True)
        assert TABLE.value(["Piece A", "Piece B", "Blank", "Blank", "Blank"]) == (180, False)

    def test_a_pair_can_beat_its_best_single(self):
        assert TABLE.value(["Piece A", "Starter", "Blank", "Blank", "Blank"]) == (260, False)

    def test_a_working_combination_beats_a_brick_with_a_higher_score(self):
        table = OutcomeTable([HandOutcome(("X",), 90, True), HandOutcome(("Y",), 40, False)])

        assert table.value(["X", "Y"]) == (40, False)

    def test_unknown_cards_count_for_nothing(self):
        assert TABLE.value(["Blank"] * 5) == (0.0, True)

    def test_the_better_of_two_scores_for_the_same_cards_is_kept(self):
        table = OutcomeTable([HandOutcome(("X",), 50, False), HandOutcome(("X",), 120, False)])

        assert table.value(["X"]) == (120, False)

    def test_reads_result_files_and_takes_the_kept_card_bonus_off(self, tmp_path):
        path = tmp_path / "one_card.json"
        path.write_text(json.dumps({"Starter": {
            "hand": ["Starter", "Blank", "Blank", "Blank", "Blank"], "board_score": 260,
            "brick": False, "evaluation": {"non_engine_in_hand": 4}}}))

        table = OutcomeTable.from_results([path], filler=["Blank"], kept_card_weight=15)

        assert table.value(["Starter"]) == (200, False)
        assert table.engine_cards() == {"Starter"}

    def test_an_entry_scored_with_another_weight_uses_its_own(self, tmp_path):
        path = tmp_path / "one_card.json"
        path.write_text(json.dumps({"Starter": {
            "hand": ["Starter", "Blank", "Blank", "Blank", "Blank"], "board_score": 300,
            "brick": False, "evaluation": {"non_engine_in_hand": 4}, "kept_card_weight": 25}}))

        table = OutcomeTable.from_results([path], filler=["Blank"], kept_card_weight=15)

        assert table.value(["Starter"]) == (200, False)


class TestBuildMetrics:
    def test_counts_size_and_non_engine(self):
        metrics = build_metrics({"Starter": 3, "Blank": 37}, TABLE, non_engine=["Blank"], samples=100)

        assert metrics["deck_size"] == 40
        assert metrics["non_engine"] == 37

    def test_brick_rate_matches_the_odds_of_not_drawing_the_starter(self):
        # P(no Starter in 5 of 40 with 3 copies) = C(37,5)/C(40,5)
        expected = (37 * 36 * 35 * 34 * 33) / (40 * 39 * 38 * 37 * 36)
        metrics = build_metrics({"Starter": 3, "Blank": 37}, TABLE, non_engine=["Blank"],
                                samples=40000, seed=1)

        assert metrics["brick_rate"] == pytest.approx(expected, abs=0.01)
        assert metrics["mean_score_when_live"] == 200
        assert metrics["mean_score"] == pytest.approx(200 * (1 - expected), abs=2.5)

    def test_the_same_seed_gives_the_same_result(self):
        build = {"Starter": 3, "Piece A": 3, "Blank": 34}

        assert build_metrics(build, TABLE, [], samples=500, seed=7) == build_metrics(
            build, TABLE, [], samples=500, seed=7)

    def test_a_deck_smaller_than_a_hand_is_refused(self):
        with pytest.raises(ValueError):
            build_metrics({"Starter": 3}, TABLE, [])


class TestParetoFront:
    ROWS = [
        {"name": 1, "score": 10, "bricks": 0.20},
        {"name": 2, "score": 12, "bricks": 0.25},
        {"name": 3, "score": 9, "bricks": 0.22},      # beaten by 1 on both
        {"name": 4, "score": 12, "bricks": 0.30},     # beaten by 2
    ]

    def test_keeps_the_rows_nothing_beats(self):
        front = pareto_front(self.ROWS, maximize=["score"], minimize=["bricks"])

        assert [row["name"] for row in front] == [1, 2]

    def test_rows_equal_on_every_measure_are_all_kept(self):
        rows = [{"score": 1, "bricks": 0.5}, {"score": 1, "bricks": 0.5}]

        assert len(pareto_front(rows, maximize=["score"], minimize=["bricks"])) == 2

    def test_one_measure_keeps_only_the_best(self):
        assert [row["name"] for row in pareto_front(self.ROWS, minimize=["bricks"])] == [1]
