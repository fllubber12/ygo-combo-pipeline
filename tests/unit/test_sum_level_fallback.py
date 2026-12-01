"""Unit tests for the level fallback used when MSG_SELECT_SUM carries no level.

When the engine sends sum_param 0 for a card, its level must come from card data.
That has to work for any card in cards.cdb, not only cards listed in
config/verified_cards.json.
"""

import sqlite3
import struct

import pytest

from src.ygo_combo.engine import interface
from src.ygo_combo.enumeration import parsers

VERIFIED_CARD = 60764609      # In config/verified_cards.json with level 6
UNVERIFIED_CARD = 999000001   # Only in the test card database
PENDULUM_CARD = 999000002     # Level field also carries pendulum scales
UNKNOWN_CARD = 999000009      # In neither


@pytest.fixture
def card_db(monkeypatch):
    """Point the engine's card database at a small in-memory one."""
    conn = sqlite3.connect(":memory:")
    conn.row_factory = sqlite3.Row
    conn.execute("CREATE TABLE datas (id INTEGER PRIMARY KEY, level INTEGER)")
    conn.execute("INSERT INTO datas VALUES (?, ?)", (UNVERIFIED_CARD, 4))
    # level 7 in the low byte, scales in the two high bytes
    conn.execute("INSERT INTO datas VALUES (?, ?)", (PENDULUM_CARD, (3 << 24) | (3 << 16) | 7))
    monkeypatch.setattr(interface, "get_card_db", lambda: conn)
    yield conn
    conn.close()


def card_11(code, sum_param):
    return struct.pack("<IBBBI", code, 0, 2, 0, sum_param)


def card_18(code, sum_param):
    return struct.pack("<IBBIII", code, 0, 2, 0, 0, sum_param)


def card_16(code, sum_param):
    return struct.pack("<IBBII", code, 0, 2, 0, sum_param) + b"\x00\x00"


PARSERS = [
    (parsers._parse_sum_card_11byte, card_11),
    (parsers._parse_sum_card_18byte, card_18),
    (parsers._parse_sum_card_16byte, card_16),
]


@pytest.mark.parametrize("parse, build", PARSERS)
class TestSumLevelFallback:
    """Each MSG_SELECT_SUM card format resolves a missing level the same way."""

    def test_level_from_message_is_used(self, card_db, parse, build):
        card, _ = parse(build(UNVERIFIED_CARD, 8), 0, 0)

        assert card["level"] == 8

    def test_verified_card_uses_verified_level(self, card_db, parse, build):
        card, _ = parse(build(VERIFIED_CARD, 0), 0, 0)

        assert card["level"] == 6

    def test_unverified_card_uses_card_database(self, card_db, parse, build):
        card, _ = parse(build(UNVERIFIED_CARD, 0), 0, 0)

        assert card["level"] == 4
        assert card["value"] == 4

    def test_pendulum_scales_are_not_part_of_the_level(self, card_db, parse, build):
        card, _ = parse(build(PENDULUM_CARD, 0), 0, 0)

        assert card["level"] == 7

    def test_unknown_card_does_not_raise(self, card_db, parse, build):
        card, _ = parse(build(UNKNOWN_CARD, 0), 0, 0)

        assert card["level"] == 0

    def test_no_card_database_does_not_raise(self, monkeypatch, parse, build):
        monkeypatch.setattr(interface, "get_card_db", lambda: None)

        card, _ = parse(build(UNVERIFIED_CARD, 0), 0, 0)

        assert card["level"] == 0
