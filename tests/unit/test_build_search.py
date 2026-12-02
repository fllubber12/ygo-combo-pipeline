"""Unit tests for finding the best builds from scored hands with exact probabilities."""

import math

import pytest

from ygo_combo.build_search import (
    BLANK, FROM_PART, MEASURED, OTHER_DECK, UNKNOWN, HandTable, Measures, Space, best_by_value,
    build_metrics, build_value, hands_of, neighbours, unmeasured_hands,
)

# Starter is fetched once, Twice can be fetched twice, Spell is never fetched
SPACE = Space(types=("Starter", "Twice", "Spell", BLANK), low=(1, 0, 0, 2), high=(3, 3, 1, 9),
              caps=(1, 2, 0, 0), min_size=6, max_size=8)
STARTER, TWICE, SPELL, X = range(4)


def scored(board, brick=False, after=None):
    return Measures(board, brick, after, None if after is None else after == 0)


class TestSpace:
    FILE = {
        "deck_size": {"min": 40, "max": 60},
        "deck_copies": {"_default": 1, "B": 2},
        "cards": {
            "A": {"min": 1, "max": 3, "group": "toon"},
            "B": {"min": 0, "max": 3, "group": "other engine"},
            "Trap 1": {"min": 3, "max": 3, "group": "non-engine"},
            "Trap 2": {"min": 0, "max": 3, "group": "non-engine"},
            "Material": {"min": 0, "max": 3, "group": "non-engine (Fiend)"},
        },
    }

    def test_non_engine_cards_become_one_blank_and_other_candidates_are_left_out(self):
        space = Space.from_file(self.FILE)

        assert space.types == ("A", "B", BLANK)
        assert space.low == (1, 0, 3)
        assert space.high == (3, 3, 6)
        assert space.caps == (1, 2, 0)

    def test_a_build_outside_a_limit_is_not_allowed(self):
        assert SPACE.allowed((1, 0, 0, 5))
        assert not SPACE.allowed((0, 1, 0, 5))      # no Starter
        assert not SPACE.allowed((1, 0, 0, 4))      # five cards
        assert not SPACE.allowed((3, 3, 1, 2))      # nine cards
        assert not SPACE.allowed((1, 0, 2, 4))      # two of a card limited to one

    def test_the_context_counts_what_is_left_up_to_what_can_matter(self):
        build = (2, 3, 1, 4)

        assert SPACE.context(build, (X, X, X, X, X)) == (1, 2, 0)
        assert SPACE.context(build, (STARTER, STARTER, X, X, X)) == (0, 2, 0)
        assert SPACE.context(build, (TWICE, TWICE, SPELL, X, X)) == (1, 1, 0)

    def test_a_card_held_beyond_the_deck_leaves_none_behind(self):
        assert SPACE.context((1, 0, 0, 5), (TWICE, X, X, X, X)) == (1, 0, 0)

    def test_a_hand_from_names_treats_every_unknown_name_as_a_blank(self):
        assert SPACE.hand(["Some Trap", "Twice", "Starter", "Other Trap", "Twice"]) == (0, 1, 1, 3, 3)

    def test_a_build_is_described_by_its_changes(self):
        assert SPACE.describe((2, 0, 1, 4), base=(1, 1, 1, 4)) == "+1 Starter, -1 Twice"
        assert SPACE.describe((1, 1, 1, 4), base=(1, 1, 1, 4)) == "no changes"


class TestHands:
    @pytest.mark.parametrize("build", [(1, 0, 0, 5), (3, 3, 1, 1), (2, 1, 1, 4), (1, 3, 0, 2)])
    def test_the_ways_of_every_hand_add_up_to_all_deals(self, build):
        hands = hands_of(build)

        assert sum(ways for _, ways in hands) == math.comb(sum(build), 5)
        assert len({hand for hand, _ in hands}) == len(hands)
        assert all(len(hand) == 5 and list(hand) == sorted(hand) for hand, _ in hands)

    def test_a_hand_is_counted_by_the_copies_it_can_be_made_from(self):
        ways = dict(hands_of((2, 0, 0, 4)))

        assert ways[(STARTER, X, X, X, X)] == 2 * 1         # either Starter, all four blanks
        assert ways[(STARTER, STARTER, X, X, X)] == 1 * 4   # both Starters, any three blanks
        assert (X, X, X, X, X) not in ways          # only four blanks


class TestHandValue:
    def test_an_unscored_hand_with_nothing_scored_inside_it_is_an_unknown_brick(self):
        value = HandTable().value(SPACE, (STARTER, X, X, X, X), (0, 0, 0))

        assert (value.board, value.brick, value.source) == (0.0, True, UNKNOWN)

    def test_a_hand_scored_in_this_context_is_measured(self):
        table = HandTable()
        table.add((STARTER, X, X, X, X), (0, 0, 0), scored(200, after=40))

        value = table.value(SPACE, (STARTER, X, X, X, X), (0, 0, 0))

        assert (value.board, value.board_after_trap, value.source) == (200, 40, MEASURED)

    def test_a_hand_scored_only_with_another_deck_uses_the_nearest_one(self):
        table = HandTable()
        table.add((X, X, X, X, X), (1, 0, 0), scored(10))
        table.add((X, X, X, X, X), (1, 2, 0), scored(90))

        value = table.value(SPACE, (X, X, X, X, X), (1, 1, 0))

        assert value.source == OTHER_DECK
        assert value.board == 10        # equally near: the lower context, not the better score

    def test_a_hand_is_worth_at_least_the_best_hand_inside_it(self):
        table = HandTable()
        table.add((STARTER, X, X, X, X), (0, 1, 0), scored(200))
        table.add((STARTER, TWICE, X, X, X), (0, 0, 0), scored(120))

        value = table.value(SPACE, (STARTER, TWICE, X, X, X), (0, 0, 0))

        assert (value.board, value.source) == (200, MEASURED)

    def test_the_hand_inside_is_looked_up_with_its_card_back_in_the_deck(self):
        table = HandTable()
        # Starter alone, scored with a Twice left to fetch and with none
        table.add((STARTER, X, X, X, X), (0, 1, 0), scored(200))
        table.add((STARTER, X, X, X, X), (0, 0, 0), scored(50))

        # Holding the only Twice: inside it is Starter alone with that Twice in the Deck
        value = table.value(SPACE, (STARTER, TWICE, X, X, X), (0, 0, 0))

        assert (value.board, value.source) == (200, FROM_PART)

    def test_a_hand_is_a_brick_only_if_everything_known_about_it_is(self):
        table = HandTable()
        table.add((TWICE, X, X, X, X), (1, 0, 0), scored(0, brick=True))
        table.add((SPELL, X, X, X, X), (1, 1, 0), scored(0, brick=True))
        both = (TWICE, SPELL, X, X, X)

        assert table.value(SPACE, both, (1, 0, 0)).brick
        table.add(both, (1, 0, 0), scored(150))
        assert not table.value(SPACE, both, (1, 0, 0)).brick

    def test_scored_more_than_once_the_best_of_each_number_is_kept(self):
        table = HandTable()
        hand, context = (STARTER, X, X, X, X), (0, 0, 0)
        table.add(hand, context, scored(200, after=10))
        table.add(hand, context, scored(150, after=90))
        table.add(hand, context, scored(180, after=30))

        assert table.entries[(hand, context)] == scored(200, after=90)
        assert len(table) == 1

    def test_a_run_without_a_hand_trap_keeps_the_earlier_after_trap_numbers(self):
        table = HandTable()
        hand, context = (STARTER, X, X, X, X), (0, 0, 0)
        table.add(hand, context, scored(150, after=40))
        table.add(hand, context, scored(210))

        assert table.entries[(hand, context)] == Measures(210, False, 40, False)

    def test_a_hand_one_run_played_is_not_a_brick(self):
        table = HandTable()
        hand, context = (STARTER, X, X, X, X), (0, 0, 0)
        table.add(hand, context, scored(0, brick=True))
        table.add(hand, context, scored(60))
        table.add(hand, context, scored(0, brick=True))

        assert table.entries[(hand, context)] == scored(60)

    def test_a_new_score_replaces_a_remembered_value(self):
        table = HandTable()
        build, hand = (1, 0, 0, 5), (STARTER, X, X, X, X)
        table.add(hand, SPACE.context(build, hand), scored(100))
        assert table.value_in(SPACE, build, hand).board == 100

        table.add(hand, SPACE.context(build, hand), scored(180))

        assert table.value_in(SPACE, build, hand).board == 180

    def test_value_in_a_build_is_the_value_in_that_builds_context(self):
        table = HandTable()
        table.add((STARTER, X, X, X, X), (0, 0, 0), scored(50))
        table.add((STARTER, X, X, X, X), (1, 0, 0), scored(120))

        assert table.value_in(SPACE, (1, 0, 0, 5), (STARTER, X, X, X, X)).board == 50
        assert table.value_in(SPACE, (2, 0, 0, 4), (STARTER, X, X, X, X)).board == 120
        # A third copy changes nothing: one left behind is all that can matter
        assert table.value_in(SPACE, (3, 0, 0, 3), (STARTER, X, X, X, X)).board == 120


class TestHandScore:
    """A hand's full score: its board plus the points for non-engine cards kept in hand."""

    def test_a_hand_scored_without_kept_cards_scores_its_board(self):
        table = HandTable(kept_weight=25)
        table.add((STARTER, X, X, X, X), (0, 0, 0), scored(200, after=40))

        value = table.value(SPACE, (STARTER, X, X, X, X), (0, 0, 0))

        assert (value.score, value.score_after_trap) == (200, 40)

    def test_a_measured_hand_keeps_its_own_score(self):
        table = HandTable(kept_weight=25)
        table.add((STARTER, X, X, X, X), (0, 0, 0), Measures(200, False, 40, False, 300, 115))

        value = table.value(SPACE, (STARTER, X, X, X, X), (0, 0, 0))

        assert (value.board, value.score, value.score_after_trap) == (200, 300, 115)

    def test_a_hand_valued_from_a_hand_inside_it_loses_the_kept_points_of_the_swapped_cards(self):
        table = HandTable(kept_weight=25)
        # Starter and four blanks, all four kept in both cases
        table.add((STARTER, X, X, X, X), (0, 1, 0), Measures(200, False, 40, False, 300, 140))

        # One of those blanks is a Twice here, so at most three were kept
        value = table.value(SPACE, (STARTER, TWICE, X, X, X), (0, 0, 0))

        assert (value.board, value.score, value.score_after_trap) == (200, 275, 115)

    def test_swapped_cards_never_take_a_score_below_the_board(self):
        table = HandTable(kept_weight=25)
        # One blank kept; the other three were spent
        table.add((STARTER, X, X, X, X), (0, 1, 0), Measures(200, False, 40, False, 225, 65))

        value = table.value(SPACE, (STARTER, TWICE, TWICE, X, X), (0, 0, 0))

        assert (value.score, value.score_after_trap) == (200, 40)

    def test_the_best_score_wins_even_from_a_lower_board(self):
        table = HandTable(kept_weight=25)
        table.add((STARTER, X, X, X, X), (0, 1, 0), Measures(200, False, None, None, 300, None))
        # The larger hand's own search spent two blanks for ten more points of board
        table.add((STARTER, TWICE, X, X, X), (0, 0, 0), Measures(210, False, None, None, 235, None))

        value = table.value(SPACE, (STARTER, TWICE, X, X, X), (0, 0, 0))

        assert (value.board, value.score) == (210, 275)

    def test_scored_more_than_once_the_best_score_is_kept(self):
        table = HandTable(kept_weight=25)
        hand, context = (STARTER, X, X, X, X), (0, 0, 0)
        table.add(hand, context, Measures(200, False, 40, False, 250, 140))
        table.add(hand, context, Measures(210, False, 30, False, 235, 80))

        assert table.entries[(hand, context)] == Measures(210, False, 40, False, 250, 140)

    def test_a_build_averages_its_hands_scores(self):
        table = HandTable(kept_weight=25)
        table.add((X, X, X, X, X), (1, 0, 0), Measures(0, True, 0, True, 125, 125))
        table.add((STARTER, X, X, X, X), (0, 0, 0), Measures(200, False, 50, False, 300, 150))

        metrics = build_metrics(SPACE, (1, 0, 0, 5), table)

        assert metrics["board"] == pytest.approx(200 * 5 / 6)
        assert metrics["score"] == pytest.approx((125 + 300 * 5) / 6)
        assert metrics["score_after_trap"] == pytest.approx((125 + 150 * 5) / 6)

    def test_without_a_hand_trap_there_is_no_score_after_it(self):
        table = HandTable()
        table.add((STARTER, X, X, X, X), (0, 0, 0), scored(200))

        metrics = build_metrics(SPACE, (1, 0, 0, 5), table)

        assert metrics["score"] == pytest.approx(200 * 5 / 6)
        assert "score_after_trap" not in metrics


class TestBuildValue:
    """One number for a build: its average score, with the hand trap held part of the time."""

    def test_the_value_mixes_the_two_scores_by_the_chance_of_the_hand_trap(self):
        numbers = {"score": 300.0, "score_after_trap": 100.0}

        assert build_value(numbers, 0.0) == 300
        assert build_value(numbers, 1.0) == 100
        assert build_value(numbers, 0.25) == pytest.approx(250)

    def test_without_a_score_after_the_hand_trap_the_value_is_the_score(self):
        assert build_value({"score": 300.0}, 0.4) == 300

    def test_the_best_build_of_each_size_and_non_engine_count_is_kept_best_first(self):
        def numbers(size, non_engine, score, bricks=0.0):
            return {"deck_size": size, "non_engine": non_engine, "score": score, "brick_rate": bricks}

        metrics = {"a": numbers(40, 12, 250), "b": numbers(40, 12, 260), "c": numbers(40, 13, 255),
                   "d": numbers(41, 12, 270), "e": numbers(40, 13, 240)}

        assert best_by_value(metrics, 0.0, limit=10) == ["d", "b", "c"]
        assert best_by_value(metrics, 0.0, limit=2) == ["d", "b"]

    def test_equal_values_go_to_the_build_that_bricks_less(self):
        metrics = {"a": {"deck_size": 40, "non_engine": 12, "score": 250, "brick_rate": 0.02},
                   "b": {"deck_size": 40, "non_engine": 12, "score": 250, "brick_rate": 0.01}}

        assert best_by_value(metrics, 0.0, limit=10) == ["b"]


class TestBuildMetrics:
    def table(self):
        table = HandTable()
        table.add((X, X, X, X, X), (1, 0, 0), scored(0, brick=True, after=0))
        table.add((STARTER, X, X, X, X), (0, 0, 0), scored(200, after=50))
        return table

    def test_every_hand_is_weighted_by_its_exact_chance(self):
        # One Starter and five blanks: 5 of the 6 hands hold the Starter
        metrics = build_metrics(SPACE, (1, 0, 0, 5), self.table())

        assert metrics["deck_size"] == 6
        assert metrics["non_engine"] == 5
        assert metrics["brick_rate"] == pytest.approx(1 / 6)
        assert metrics["board"] == pytest.approx(200 * 5 / 6)
        assert metrics["board_after_trap"] == pytest.approx(50 * 5 / 6)
        assert metrics["measured"] == pytest.approx(1.0)

    def test_the_share_of_deals_valued_each_way_adds_up_to_one(self):
        metrics = build_metrics(SPACE, (2, 1, 0, 4), self.table())

        assert sum(metrics[source] for source in ("measured", "other_deck", "from_part", "unknown")) == \
            pytest.approx(1.0)
        assert metrics["measured"] == 0     # a second Starter left behind is a new context
        assert metrics["other_deck"] > 0    # Starter alone, scored with no Starter left behind
        assert metrics["from_part"] > 0     # Starter with Twice, valued as Starter alone
        assert metrics["unknown"] == 0      # every hand has at least the all-blank hand inside it

    def test_without_a_hand_trap_there_are_no_after_trap_numbers(self):
        table = HandTable()
        table.add((STARTER, X, X, X, X), (0, 0, 0), scored(200))

        assert "board_after_trap" not in build_metrics(SPACE, (1, 0, 0, 5), table)

    def test_unmeasured_hands_are_the_ones_not_scored_in_the_builds_own_context(self):
        build = (1, 0, 0, 5)
        table = self.table()
        assert list(unmeasured_hands(SPACE, build, table)) == []

        hands = {hand: chance for chance, hand, _ in unmeasured_hands(SPACE, (1, 1, 0, 4), table)}

        # The Starter hand is unmeasured here too: this build leaves a Twice behind it
        assert (STARTER, X, X, X, X) in hands
        assert (STARTER, TWICE, X, X, X) in hands
        assert sum(hands.values()) == pytest.approx(1.0)

    def test_a_hand_given_up_on_is_not_asked_for_again(self):
        build, table = (1, 0, 0, 5), HandTable()
        hand = (STARTER, X, X, X, X)
        table.gave_up.add((hand, SPACE.context(build, hand)))

        assert [h for _, h, _ in unmeasured_hands(SPACE, build, table)] == [(X, X, X, X, X)]


class TestNeighbours:
    def test_every_neighbour_is_allowed_and_one_change_away(self):
        build = (2, 1, 0, 4)

        found = neighbours(SPACE, build)

        assert len(set(found)) == len(found)
        for other in found:
            assert SPACE.allowed(other)
            assert sum(abs(a - b) for a, b in zip(build, other)) in (1, 2)

    def test_a_full_deck_can_only_cut_or_swap_and_a_smallest_one_only_add_or_swap(self):
        assert all(sum(other) <= 8 for other in neighbours(SPACE, (3, 2, 1, 2)))
        assert all(sum(other) >= 6 for other in neighbours(SPACE, (1, 0, 0, 5)))

    def test_additions_cuts_and_swaps_are_all_found(self):
        found = set(neighbours(SPACE, (2, 1, 0, 4)))

        assert (3, 1, 0, 4) in found        # a copy added
        assert (2, 0, 0, 4) in found        # a copy cut
        assert (1, 2, 0, 4) in found        # one swapped for another
        assert (2, 1, 0, 3) in found        # a blank cut
