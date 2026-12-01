"""Unit tests for the chain-prompt parser, Link Marker geometry and rule flags.

Layouts and values were read from ygopro-core (playerop.cpp, card.cpp,
ocgapi_constants.h).
"""

import struct

from ygo_combo.engine.bindings import CHAIN_PROMPT_TRIGGERS, DUEL_MODE_MR5
from ygo_combo.engine.board_capture import zones_pointed_to
from ygo_combo.enumeration.parsers import parse_select_chain

BOTTOM_LEFT, BOTTOM, BOTTOM_RIGHT, LEFT, RIGHT = 0x1, 0x2, 0x4, 0x8, 0x20


def chain_message(player, spe_count, forced, entries):
    data = struct.pack("<BBBII", player, spe_count, forced, 0, 0) + struct.pack("<I", len(entries))
    for code, con, loc, seq, pos, desc in entries:
        data += struct.pack("<IBBIIQB", code, con, loc, seq, pos, desc, 0)
    return data


class TestParseSelectChain:
    def test_reads_the_header_and_every_effect(self):
        message = chain_message(0, CHAIN_PROMPT_TRIGGERS, 0, [
            (69601012, 0, 0x04, 0, 1, 111),
            (23076639, 0, 0x10, 3, 1, 222),
        ])

        parsed = parse_select_chain(message)

        assert parsed["player"] == 0
        assert parsed["spe_count"] == CHAIN_PROMPT_TRIGGERS
        assert parsed["forced"] == 0
        assert parsed["count"] == 2
        assert [c["code"] for c in parsed["chains"]] == [69601012, 23076639]
        assert parsed["chains"][1] == {"code": 23076639, "con": 0, "loc": 0x10, "seq": 3,
                                       "pos": 1, "desc": 222}

    def test_empty_prompt(self):
        parsed = parse_select_chain(chain_message(1, 0, 0, []))

        assert parsed == {"player": 1, "count": 0, "spe_count": 0, "forced": 0, "chains": []}

    def test_forced_flag(self):
        parsed = parse_select_chain(chain_message(0, CHAIN_PROMPT_TRIGGERS, 1, [(1, 0, 4, 0, 1, 0)]))

        assert parsed["forced"] == 1


class TestZonesPointedTo:
    """Extra Monster Zone 5 sits above Main Monster Zone 1, zone 6 above zone 3."""

    def test_bottom_markers_from_the_left_extra_monster_zone(self):
        assert zones_pointed_to(5, BOTTOM_LEFT | BOTTOM_RIGHT) == {0, 2}
        assert zones_pointed_to(5, BOTTOM) == {1}

    def test_bottom_markers_from_the_right_extra_monster_zone(self):
        assert zones_pointed_to(6, BOTTOM_LEFT | BOTTOM_RIGHT) == {2, 4}

    def test_side_markers_from_a_main_monster_zone(self):
        assert zones_pointed_to(2, LEFT | RIGHT) == {1, 3}

    def test_side_markers_at_the_edge_of_the_field(self):
        assert zones_pointed_to(0, LEFT | RIGHT) == {1}
        assert zones_pointed_to(4, LEFT | RIGHT) == {3}

    def test_side_markers_in_an_extra_monster_zone_point_to_no_main_zone(self):
        assert zones_pointed_to(5, LEFT | RIGHT) == set()

    def test_bottom_markers_in_a_main_monster_zone_point_to_no_monster_zone(self):
        assert zones_pointed_to(2, BOTTOM_LEFT | BOTTOM | BOTTOM_RIGHT) == set()


def test_master_rule_5_flags_match_the_engine():
    """DUEL_MODE_MR5 in ocgapi_constants.h: PZONE | EMZONE | FSX_MMZONE |
    TRAP_MONSTERS_NOT_USE_ZONE | TRIGGER_ONLY_IN_LOCATION."""
    assert DUEL_MODE_MR5 == 0x800 | 0x2000 | 0x4000 | 0x8000 | 0x20000
