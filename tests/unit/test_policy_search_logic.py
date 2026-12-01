"""Unit tests for the learning search's policy and waypoint logic (no engine needed)."""

import math

import pytest

from ygo_combo.search.policy_search import (
    PRIOR_NO, PRIOR_WEIGHTS, Line, Policy, Step, waypoints_reached,
)
from ygo_combo.types import Action


def step(key, legal):
    action = Action(action_type=key[-2], message_type=0, response_value=0, response_bytes=b"",
                    description=key[-1])
    return Step(action=action, key=key, legal_keys=tuple(legal))


A = ("idle", "ACTIVATE", "Activate A")
B = ("idle", "ACTIVATE", "Activate B")
PASS = ("idle", "PASS", "Pass (End Phase)")
NO = (1, 2, 0, "YES_NO", "Choose: No")


class TestWaypointsReached:
    def test_counts_waypoints_passed_in_order(self):
        line = ["Normal Summon Rabbit", "Select zone", "Activate Rabbit (field eff0)", "Select World"]

        assert waypoints_reached(["Normal Summon Rabbit", "Activate Rabbit", "Select World"], line) == 3

    def test_stops_at_the_first_waypoint_not_passed(self):
        line = ["Normal Summon Rabbit", "Select World"]

        assert waypoints_reached(["Normal Summon Rabbit", "Activate Rabbit", "Select World"], line) == 1

    def test_a_waypoint_passed_out_of_order_does_not_count(self):
        line = ["Select World", "Normal Summon Rabbit"]

        assert waypoints_reached(["Normal Summon Rabbit", "Select World"], line) == 1

    def test_one_action_passes_one_waypoint(self):
        assert waypoints_reached(["Activate Rabbit", "Activate Rabbit"], ["Activate Rabbit (field)"]) == 1

    def test_no_waypoints(self):
        assert waypoints_reached([], ["Activate Rabbit"]) == 0


class TestPolicy:
    def test_unseen_choices_start_at_their_prior(self):
        policy = Policy()

        assert policy.weight(A) == 0.0
        assert policy.weight(PASS) == PRIOR_WEIGHTS["PASS"]
        assert policy.weight(NO) == PRIOR_NO

    def test_passing_starts_out_unlikely(self):
        probabilities = Policy().probabilities([A, B, PASS])

        assert sum(probabilities) == pytest.approx(1.0)
        assert probabilities[0] == pytest.approx(probabilities[1])
        assert probabilities[2] < 0.02

    def test_bias_raises_one_option(self):
        plain = Policy().probabilities([A, B])
        biased = Policy().probabilities([A, B], bias=[0.0, 2.0])

        assert plain[1] == pytest.approx(0.5)
        assert biased[1] == pytest.approx(math.exp(2) / (1 + math.exp(2)))

    def test_adapting_makes_the_lines_choices_more_likely(self):
        policy = Policy()
        line = Line(steps=[step(A, [A, B, PASS])], reason="PASS")

        adapted = policy.adapted(line, alpha=1.0)

        assert adapted.probabilities([A, B, PASS])[0] > policy.probabilities([A, B, PASS])[0]
        assert adapted.weight(B) < policy.weight(B)
        assert policy.weights == {}                       # the original is untouched

    def test_adapting_keeps_the_total_weight_of_a_step(self):
        policy = Policy()
        before = sum(policy.weight(k) for k in (A, B, PASS))

        adapted = policy.adapted(Line(steps=[step(A, [A, B, PASS])], reason="PASS"), alpha=1.0)

        assert sum(adapted.weight(k) for k in (A, B, PASS)) == pytest.approx(before)

    def test_adapting_skips_forced_steps_and_steps_without_a_choice(self):
        line = Line(steps=[step(A, [A, B]), step(B, [B]), step(B, [A, B])], reason="PASS")

        adapted = Policy().adapted(line, alpha=1.0, skip=1)

        assert adapted.weight(A) == pytest.approx(-0.5)   # only the third step counted
        assert adapted.weight(B) == pytest.approx(0.5)

    def test_save_and_load(self, tmp_path):
        policy = Policy({A: 1.5, NO: -0.25})
        policy.save(tmp_path / "policy.json")

        assert Policy.load(tmp_path / "policy.json").weights == policy.weights


class TestLine:
    def test_a_line_that_did_not_finish_scores_as_invalid(self):
        line = Line(steps=[], reason="DECLARATION")

        assert not line.valid
        assert line.board_score < 0
