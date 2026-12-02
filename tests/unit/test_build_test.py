"""Unit tests for testing builds directly: decks, paired deals and their summary."""

import pytest

from ygo_combo.build_test import (
    board_without_kept_cards, build_deck, check_build, deal_positions, dealt_hand_name, hand_at,
    paired_difference, scored_hand, summarize,
)

BASE = [1, 1, 2, 3, 3, 3, 4, 5, 6, 7]


class TestBuildDeck:
    def test_no_changes_is_the_base_list(self):
        assert build_deck(BASE, {}) == BASE

    def test_an_added_card_takes_the_place_of_a_cut_one(self):
        assert build_deck(BASE, {9: 1, 2: -1}) == [1, 1, 9, 3, 3, 3, 4, 5, 6, 7]

    def test_the_last_copies_of_a_card_are_the_ones_cut(self):
        assert build_deck(BASE, {9: 2, 3: -2}) == [1, 1, 2, 3, 9, 9, 4, 5, 6, 7]

    def test_additions_go_in_the_order_they_are_written(self):
        first = build_deck(BASE, {8: 2, 1: -2})
        second = build_deck(BASE, {8: 2, 9: 1, 1: -2, 7: -1})

        assert first == [8, 8, 2, 3, 3, 3, 4, 5, 6, 7]
        assert second == [8, 8, 2, 3, 3, 3, 4, 5, 6, 9]
        assert sum(a != b for a, b in zip(first, second)) == 1

    def test_more_added_than_cut_grows_the_deck_at_the_end(self):
        assert build_deck(BASE, {9: 2, 2: -1}) == [1, 1, 9, 3, 3, 3, 4, 5, 6, 7, 9]

    def test_more_cut_than_added_closes_the_gaps(self):
        assert build_deck(BASE, {1: -2, 9: 1}) == [9, 2, 3, 3, 3, 4, 5, 6, 7]

    def test_cutting_more_copies_than_the_list_has_is_an_error(self):
        with pytest.raises(ValueError, match="Cannot cut 2 of 2"):
            build_deck(BASE, {2: -2})

    def test_the_base_list_is_not_changed(self):
        base = list(BASE)
        build_deck(base, {9: 1, 2: -1})

        assert base == BASE


class TestDeals:
    def test_every_deal_is_five_different_places_in_the_deck(self):
        for places in deal_positions(40, 500, seed=3):
            assert len(set(places)) == 5
            assert all(0 <= place < 40 for place in places)

    def test_the_same_seed_deals_the_same_places(self):
        assert deal_positions(40, 50, seed=1) == deal_positions(40, 50, seed=1)
        assert deal_positions(40, 50, seed=1) != deal_positions(40, 50, seed=2)

    def test_dealing_more_keeps_the_earlier_deals(self):
        assert deal_positions(40, 200)[:50] == deal_positions(40, 50)

    def test_a_deck_smaller_than_a_hand_cannot_deal(self):
        with pytest.raises(ValueError):
            deal_positions(4, 1)

    def test_two_builds_get_the_same_hand_unless_the_deal_takes_a_changed_card(self):
        deck = list(range(100, 140))
        build = build_deck(deck, {999: 3, 100: -1, 107: -1, 139: -1})
        changed = {0, 7, 39}

        differing = 0
        for places in deal_positions(40, 1000):
            mine, theirs = hand_at(build, places), hand_at(deck, places)
            if changed & set(places):
                differing += 1
                assert mine != theirs
                assert mine.count(999) == len(changed & set(places))
            else:
                assert mine == theirs
        # 1 - C(37,5)/C(40,5) = 33.8% of deals take at least one of three places
        assert 280 < differing < 400

    def test_a_hand_is_sorted_so_the_same_cards_are_the_same_hand(self):
        assert hand_at([5, 4, 3, 2, 1, 0], (0, 2, 4, 1, 3)) == [1, 2, 3, 4, 5]

    def test_every_card_is_dealt_about_equally_often(self):
        seen = [0] * 40
        for places in deal_positions(40, 8000):
            for place in places:
                seen[place] += 1
        # each place expects 1000; five standard deviations is about 150
        assert min(seen) > 850 and max(seen) < 1150


class TestCheckBuild:
    SPACE = {"deck_size": {"min": 4, "max": 5},
             "cards": {"A": {"min": 1, "max": 3}, "B": {"min": 0, "max": 1}, "C": {"min": 1, "max": 1}}}
    NAMES = {1: "A", 2: "B", 3: "C", 4: "D"}

    def test_a_build_inside_every_limit_has_no_problems(self):
        assert check_build([1, 1, 2, 3], self.NAMES, self.SPACE) == []

    def test_each_broken_limit_is_reported(self):
        problems = check_build([1, 1, 1, 1, 2, 2, 4], self.NAMES, self.SPACE)

        assert "7 cards, outside 4 to 5" in problems
        assert "D is not in the build space" in problems
        assert "4 A, outside 1 to 3" in problems
        assert "2 B, outside 0 to 1" in problems
        assert "0 C, outside 1 to 1" in problems


def record(score, brick=False, kept=0, after=0, offered=True, trap=True):
    entry = {"board_score": score + 25 * kept, "brick": brick, "kept_card_weight": 25,
             "evaluation": {"non_engine_in_hand": kept}}
    if trap:
        entry["hand_trap"] = "Ash Blossom & Joyous Spring"
        entry["against_hand_trap"] = None if not offered else {
            "board_score": after + 25 * kept, "brick": after == 0,
            "evaluation": {"non_engine_in_hand": kept}}
    return entry


class TestSummary:
    def test_cards_kept_in_hand_are_taken_off_the_board(self):
        assert board_without_kept_cards(record(200, kept=3)) == 200

    def test_a_dealt_hand_is_named_by_all_its_cards_in_name_order(self):
        assert dealt_hand_name(["Zeta", "Alpha", "Alpha"]) == "Alpha + Alpha + Zeta"

    def test_a_repeated_deal_counts_each_time_and_an_unscored_one_not_at_all(self):
        results = {"a": record(100, after=0), "b": record(0, brick=True, after=0)}

        summary = summarize(["a", "a", "b", "missing"], results)

        assert summary["deals"] == 4
        assert summary["scored"] == 3
        assert summary["board"][0] == pytest.approx(200 / 3)
        assert summary["brick"][0] == pytest.approx(1 / 3)

    def test_a_hand_trap_never_offered_leaves_the_hand_as_it_was(self):
        results = {"a": record(120, offered=False), "b": record(200, after=40)}

        summary = summarize(["a", "b"], results)

        assert summary["board_after_hand_trap"][0] == pytest.approx(80)
        assert summary["brick_after_hand_trap"][0] == 0

    def test_without_a_hand_trap_there_are_no_hand_trap_measures(self):
        summary = summarize(["a"], {"a": record(120, trap=False)})

        assert "board_after_hand_trap" not in summary
        assert summary["board"] == (120, 0.0)

    def test_the_standard_error_is_of_the_mean(self):
        results = {name: record(score, trap=False) for name, score in (("a", 100), ("b", 200), ("c", 300))}

        mean, error = summarize(["a", "b", "c"], results)["board"]

        assert mean == 200
        assert error == pytest.approx(100 / 3 ** 0.5)

    def test_builds_are_compared_deal_by_deal(self):
        base = {"x": record(100, trap=False), "y": record(0, brick=True, trap=False),
                "z": record(50, trap=False)}
        build = {"x": record(100, trap=False), "w": record(180, trap=False)}

        difference = paired_difference(["x", "w", "unscored"], build, ["x", "y", "z"], base)

        assert difference["deals"] == 2
        assert difference["differing"] == 1
        assert difference["board"][0] == pytest.approx(90)
        assert difference["brick"][0] == pytest.approx(-0.5)


class TestScoredHand:
    """A result-file record as the climb's table keeps it."""

    RECORD = {"board_score": 290.0, "brick": False, "kept_card_weight": 15,
              "evaluation": {"non_engine_in_hand": 2}}

    def test_kept_cards_count_at_the_weight_given_whatever_the_hand_was_scored_with(self):
        measures = scored_hand(self.RECORD, kept_weight=25)

        assert (measures.board, measures.score) == (260, 310)

    def test_a_hand_scored_without_a_hand_trap_has_no_numbers_after_it(self):
        measures = scored_hand(self.RECORD, kept_weight=25)

        assert (measures.board_after_trap, measures.brick_after_trap, measures.score_after_trap) == \
            (None, None, None)

    def test_after_the_hand_trap_the_cards_kept_then_are_the_ones_counted(self):
        record = {**self.RECORD, "hand_trap": "Ash", "against_hand_trap": {
            "board_score": 85.0, "brick": False, "evaluation": {"non_engine_in_hand": 3}}}

        measures = scored_hand(record, kept_weight=25)

        assert (measures.board_after_trap, measures.brick_after_trap, measures.score_after_trap) == \
            (40, False, 115)

    def test_a_hand_the_hand_trap_was_never_used_on_ends_as_it_did(self):
        record = {**self.RECORD, "hand_trap": "Ash", "against_hand_trap": None}

        measures = scored_hand(record, kept_weight=25)

        assert (measures.board_after_trap, measures.brick_after_trap, measures.score_after_trap) == \
            (260, False, 310)
