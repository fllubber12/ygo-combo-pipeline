"""Unit tests for how scripts/count_hand_kinds.py reads scored hands (no engine, no card database)."""

import json
import math
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))

import count_hand_kinds as count

ASH, VEILER, IMPERM, MEISTER, DRAWS = "Ash", "Veiler", "Imperm", "Meister", "Fuwalos"
CONFIG = {"opponent": {"deck_size": 40, "hand_size": 5,
                       "cards": {ASH: 3, VEILER: 2, IMPERM: 2, MEISTER: 2, DRAWS: 3},
                       "same_as": {IMPERM: VEILER}, "one_a_turn": [ASH], "draws": DRAWS, "answer": ASH}}


def line(score: float, kept: int = 0) -> dict:
    return {"board_score": score, "non_engine_in_hand": kept}


def record(safe_after_ash: float = 150) -> dict:
    """A hand with a higher line that Ash ruins and a lower line that stands up to it."""
    return {
        "hand": ["Starter"], "best_line": "high", "opponent": "first",
        "lines": {"high": line(300), "safe": line(260)},
        "cards": {
            ASH: {"against": {"high": line(20), "safe": line(safe_after_ash)}},
            VEILER: {"against": {"high": line(100), "safe": {"offers": 0, "before": 260}}},
            MEISTER: {"against": {"high": line(280), "safe": line(250)}},
            DRAWS: {"against": {}},
        },
        "pairs": {
            f"{ASH} + {VEILER}": {"against": {"high": line(10), "safe": line(120)}},
            f"{VEILER} + {VEILER}": {"against": {"high": line(40), "safe": line(260)}},
        },
    }


class TestSetChances:
    def test_chances_add_up_and_the_drawing_card_is_left_out(self):
        chances = count.set_chances(CONFIG)
        assert sum(chances.values()) == pytest.approx(1)
        assert all(DRAWS not in hits for hits in chances)

    def test_a_card_scored_as_another_is_that_card_and_a_once_a_turn_card_is_held_once(self):
        chances = count.set_chances(CONFIG)
        assert all(IMPERM not in hits and hits.count(ASH) <= 1 for hits in chances)
        assert max(hits.count(VEILER) for hits in chances) == 4
        assert chances[()] > chances[(ASH, VEILER, VEILER, VEILER, VEILER)] > 0


class TestExpectedLine:
    def test_the_safer_line_is_taken_when_it_is_worth_more_over_what_they_may_hold(self):
        chances = count.set_chances(CONFIG)
        assert count.expected_line(record(), chances, CONFIG["opponent"], 25) == "safe"

    def test_the_higher_line_is_kept_when_the_safer_one_gives_up_more_than_it_saves(self):
        assert count.expected_line(record(), {(): 0.95, (ASH,): 0.05}, CONFIG["opponent"], 25) == "high"

    def test_a_tie_goes_to_the_best_line_with_no_hand_trap(self):
        assert count.expected_line(record(), {(MEISTER, MEISTER): 0.0}, CONFIG["opponent"], 25) == "high"

    def test_a_set_not_scored_counts_as_the_worst_scored_set_inside_it(self):
        # Ash + Veiler + Veiler: the pairs inside it are 10 and 40 on the high line, 120 and 260 on the safe one
        only = {(ASH, VEILER, VEILER): 1.0}
        assert count.expected_line(record(), only, CONFIG["opponent"], 25) == "safe"
        tied = record()
        tied["pairs"][f"{ASH} + {VEILER}"]["against"]["safe"] = line(5)
        assert count.expected_line(tied, only, CONFIG["opponent"], 25) == "high"


class TestReading:
    def test_each_reading_of_the_same_hand(self):
        hand, ash = record(), record()["cards"][ASH]
        assert count.reading("blind", 25, CONFIG)(hand, None) == (300, 300)
        assert count.reading("blind", 25, CONFIG)(hand, ash) == (20, 20)
        assert count.reading("aware", 25, CONFIG)(hand, ash) == (150, 150)
        expected = count.reading("expected", 25, CONFIG)
        assert expected(hand, None) == (260, 260)        # the ceiling given up
        assert expected(hand, ash) == (150, 150)
        assert expected(hand, hand["cards"][VEILER]) == (260, 260)      # never offered on that line


class TestFiles:
    def write(self, tmp_path, records, name="scored.json"):
        path = tmp_path / name
        path.write_text(json.dumps(records))
        return str(path)

    def test_a_set_is_a_column_under_the_names_it_is_scored_as(self, tmp_path):
        hand = record()
        hand["pairs"][f"{ASH} + {IMPERM}"] = hand["pairs"].pop(f"{ASH} + {VEILER}")
        found = count.measurements([self.write(tmp_path, [hand])], {}, {**CONFIG, "starting_roles": []}, 25)
        assert found[0].columns[f"{ASH} + {VEILER}"] == (10, 0)
        assert found[0].columns[f"{VEILER} + {VEILER}"] == (40, 0)
        assert found[0].columns[ASH] == (20, 0) and DRAWS not in found[0].columns

    def test_sets_of_the_other_opponent_are_not_columns(self, tmp_path):
        hand = record()
        del hand["opponent"]
        found = count.measurements([self.write(tmp_path, [hand])], {}, {**CONFIG, "starting_roles": []}, 25)
        assert set(found[0].columns) == {count.NO_HAND_TRAP, ASH, VEILER, MEISTER}

    def test_the_two_opponents_are_told_apart(self, tmp_path):
        old = record()
        del old["opponent"]
        paths = [self.write(tmp_path, [record()], "new.json"), self.write(tmp_path, [old], "old.json")]
        assert count.opponents_of(paths[:1]) == {"first"}
        assert count.opponents_of(paths) == {"first", "worst"}

    def test_a_further_card_is_measured_against_the_worst_set_one_smaller(self, tmp_path):
        share, as_scored, hands, sets = count.second_hit_share([self.write(tmp_path, [record()])], 25, CONFIG)
        # Ash + Veiler: 10 of the worse alone, 20. Veiler + Veiler: 40 of Veiler alone, 100.
        assert (hands, sets) == (1, 2)
        assert share == as_scored == pytest.approx(50 / 120)


class TestRecordsAlreadyRead:
    def write(self, tmp_path, records):
        path = tmp_path / "scored.json"
        path.write_text(json.dumps(records))
        return str(path)

    def test_a_hand_that_failed_is_left_out(self, tmp_path):
        path = self.write(tmp_path, [record(), {"hand": ["Starter"], "error": "the engine stopped"}])
        assert len(count.records_of([path])) == 1

    def test_hands_already_read_count_as_the_files_do(self, tmp_path):
        config = {**CONFIG, "starting_roles": []}
        path = self.write(tmp_path, [record(), record(40)])
        for which in ("blind", "aware", "expected"):
            assert (count.measurements_of(count.records_of([path]), {}, config, 25, which)
                    == count.measurements([path], {}, config, 25, which))
            assert (count.second_hit_share_of(count.records_of([path]), 25, CONFIG, which)
                    == count.second_hit_share([path], 25, CONFIG, which))

    def test_the_expected_line_of_a_hand_is_worked_out_for_that_hand_only(self):
        # Two hands read through one reading: the second must not be given the first one's line
        expected = count.reading("expected", 25, CONFIG)
        safe, high = record(), record()
        high["lines"]["safe"] = line(30)
        for entry in (*high["cards"].values(), *high["pairs"].values()):
            if "safe" in entry["against"]:
                entry["against"]["safe"] = line(0)
        assert expected(safe, None) == (260, 260)
        assert expected(high, None) == (300, 300)
        assert expected(safe, None) == (260, 260)


WEIGHTED = {"opponent": {**CONFIG["opponent"], "hand_traps": 18,
                         "weights": {ASH: 1, VEILER: 1, IMPERM: 1, MEISTER: 1, DRAWS: 1}}}


class TestOpponentByWeight:
    def test_a_card_scored_as_another_adds_its_weight_to_that_card(self):
        assert count.opposing_cards(WEIGHTED["opponent"]) == {ASH: 1, VEILER: 2, MEISTER: 1, DRAWS: 1}
        assert count.opposing_cards(CONFIG["opponent"]) == {ASH: 3, VEILER: 4, MEISTER: 2, DRAWS: 3}

    def test_the_number_held_follows_the_number_in_the_deck_not_the_card_list(self):
        none = dict(count.hands_of_opponent(WEIGHTED["opponent"]))[()]
        assert none == pytest.approx(math.comb(22, 5) / math.comb(40, 5))
        listed = dict(count.hands_of_opponent(CONFIG["opponent"]))[()]
        assert listed == pytest.approx(math.comb(28, 5) / math.comb(40, 5))

    def test_the_sets_that_can_be_used_on_a_line_still_add_up(self):
        chances = count.set_chances(WEIGHTED)
        assert sum(chances.values()) == pytest.approx(1)
        assert all(DRAWS not in hits and IMPERM not in hits and hits.count(ASH) <= 1 for hits in chances)
        # Of the cards left once the card that draws is set aside, Veiler with the card scored as it is
        # two in four and Meister one, so alone it is held twice as often
        assert chances[(VEILER,)] == pytest.approx(2 * chances[(MEISTER,)])
