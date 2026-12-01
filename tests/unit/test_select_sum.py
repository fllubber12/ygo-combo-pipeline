"""Unit tests for MSG_SELECT_SUM: message parsing and the engine's selection rules.

The message layout and the rules follow ygopro-core's playerop.cpp
(field::process(Processors::SelectSum) and select_sum_check1). The two
CAPTURED_* messages are real engine output, recorded while Ritual Summoning a
Level 4 monster with Level 3, 2 and 4 monsters available as tributes.
"""

import struct

import pytest

from ygo_combo.enumeration.parsers import parse_select_sum
from ygo_combo.enumeration.sum_utils import (
    card_sum_values,
    find_valid_sum_combinations,
    is_valid_at_least_sum,
    is_valid_exact_sum,
)

LOCATION_HAND = 0x02
LOCATION_MZONE = 0x04

# All three tributes in the hand
CAPTURED_ALL_IN_HAND = bytes.fromhex(
    "00 01 04 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 03 00 00 00"
    " 60 80 00 00 00 02 01 00 00 00 0a 00 00 00 03 00 00 00"
    " ac 8b 0b 00 00 02 02 00 00 00 0a 00 00 00 02 00 00 00"
    " 69 62 08 00 00 02 03 00 00 00 0a 00 00 00 04 00 00 00"
)
# One tribute already Normal Summoned
CAPTURED_ONE_ON_FIELD = bytes.fromhex(
    "00 01 04 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 03 00 00 00"
    " ac 8b 0b 00 00 02 01 00 00 00 0a 00 00 00 02 00 00 00"
    " 69 62 08 00 00 02 02 00 00 00 0a 00 00 00 04 00 00 00"
    " 60 80 00 00 00 04 00 00 00 00 01 00 00 00 03 00 00 00"
)


def build_message(player, mode, target, minimum, maximum, must, can):
    """Build a MSG_SELECT_SUM body; cards are (code, location, sequence, sum_param)."""
    def cards(entries):
        out = struct.pack("<I", len(entries))
        for code, location, sequence, sum_param in entries:
            out += struct.pack("<IBBIII", code, player, location, sequence, 0x1, sum_param)
        return out
    return struct.pack("<BBIII", player, mode, target, minimum, maximum) + cards(must) + cards(can)


# =============================================================================
# Parsing
# =============================================================================

class TestParseCapturedMessages:
    """Parse messages recorded from the engine."""

    def test_header(self):
        result = parse_select_sum(CAPTURED_ALL_IN_HAND)

        assert result["player"] == 0
        assert result["select_mode"] == 1      # at least
        assert result["target_sum"] == 4
        assert result["min"] == 0
        assert result["max"] == 0
        assert result["must_count"] == 0
        assert result["can_count"] == 3
        assert "_parse_error" not in result

    def test_cards_carry_their_levels(self):
        result = parse_select_sum(CAPTURED_ALL_IN_HAND)

        assert [(c["code"], c["value"]) for c in result["can_select"]] == [
            (32864, 3), (756652, 2), (549481, 4),
        ]
        assert all(c["location"] == LOCATION_HAND for c in result["can_select"])
        assert [c["sequence"] for c in result["can_select"]] == [1, 2, 3]
        assert [c["index"] for c in result["can_select"]] == [0, 1, 2]

    def test_card_locations(self):
        result = parse_select_sum(CAPTURED_ONE_ON_FIELD)

        assert [(c["code"], c["location"], c["value"]) for c in result["can_select"]] == [
            (756652, LOCATION_HAND, 2), (549481, LOCATION_HAND, 4), (32864, LOCATION_MZONE, 3),
        ]

    def test_whole_message_is_consumed(self):
        result = parse_select_sum(CAPTURED_ALL_IN_HAND)

        # header 18 + can_count 4 + 3 cards of 18 bytes
        assert result["_raw_len"] == 18 + 4 + 3 * 18 == len(CAPTURED_ALL_IN_HAND)

    def test_legal_selections_for_the_captured_message(self):
        """Tribute the Level 4 alone, or the Level 3 and Level 2 together."""
        result = parse_select_sum(CAPTURED_ALL_IN_HAND)

        combos = find_valid_sum_combinations(
            result["must_select"], result["can_select"], result["target_sum"],
            min_select=result["min"], max_select=result["max"], mode=result["select_mode"],
        )

        assert sorted(combos) == [[0, 1], [2]]


class TestParseSyntheticMessages:
    """Parse messages built to the same layout."""

    def test_exact_mode_with_must_select(self):
        msg = build_message(0, 0, 8, 1, 2, must=[(900, LOCATION_MZONE, 0, 2)],
                            can=[(100, LOCATION_HAND, 0, 6), (200, LOCATION_HAND, 1, 4)])

        result = parse_select_sum(msg)

        assert (result["select_mode"], result["target_sum"]) == (0, 8)
        assert (result["min"], result["max"]) == (1, 2)
        assert [(c["code"], c["value"]) for c in result["must_select"]] == [(900, 2)]
        assert [(c["code"], c["value"]) for c in result["can_select"]] == [(100, 6), (200, 4)]

    def test_second_value_is_the_high_half_of_sum_param(self):
        msg = build_message(0, 0, 6, 1, 1, must=[], can=[(100, LOCATION_HAND, 0, (6 << 16) | 4)])

        card = parse_select_sum(msg)["can_select"][0]

        assert card["value"] == 4
        assert card["level2"] == 6
        assert card_sum_values(card) == (4, 6)

    def test_player_one(self):
        msg = build_message(1, 0, 4, 1, 1, must=[], can=[(100, LOCATION_HAND, 0, 4)])

        assert parse_select_sum(msg)["player"] == 1

    def test_accepts_a_stream(self):
        import io

        result = parse_select_sum(io.BytesIO(CAPTURED_ALL_IN_HAND))

        assert result["can_count"] == 3

    def test_truncated_message_reports_an_error(self):
        result = parse_select_sum(CAPTURED_ALL_IN_HAND[:30])

        assert "_parse_error" in result
        assert result["can_select"] == []


# =============================================================================
# Selection rules
# =============================================================================

class TestExactSum:
    """select_sum_check1: values must add up to exactly the target."""

    @pytest.mark.parametrize("values, target, expected", [
        ([(6, 0), (6, 0)], 12, True),
        ([(6, 0), (6, 0)], 11, False),
        ([(4, 0)], 4, True),
        ([(4, 6)], 6, True),             # second value used
        ([(2, 4), (6, 0)], 10, True),    # 4 + 6
        ([(2, 4), (6, 0)], 8, True),     # 2 + 6
        ([(2, 4), (6, 0)], 9, False),
        ([], 0, False),                  # nothing selected is never valid
        ([], 5, False),
        ([(5, 0), (5, 0)], 5, False),    # the second card would be surplus
    ])
    def test_exact(self, values, target, expected):
        assert is_valid_exact_sum(values, target) is expected


class TestAtLeastSum:
    """Reach the target with no card that could be left out."""

    @pytest.mark.parametrize("values, target, expected", [
        ([(4, 0)], 4, True),
        ([(6, 0)], 4, True),             # overshooting with one card is fine
        ([(3, 0)], 4, False),            # short
        ([(3, 0), (2, 0)], 4, True),
        ([(3, 0), (4, 0)], 4, False),    # the 3 is surplus
        ([(3, 0), (2, 0), (4, 0)], 4, False),
        ([], 4, False),
        ([(2, 5)], 4, True),             # counts as 5
        ([(2, 5), (2, 0)], 4, True),     # 2 + 2, and neither alone is certain to do it
    ])
    def test_at_least(self, values, target, expected):
        assert is_valid_at_least_sum(values, target) is expected
