"""
Unit tests for enumeration/handlers.py.

Tests the MessageHandlerMixin class using a test harness that mocks
the expected attributes and methods from the host class.
"""

import struct
import pytest
from typing import List, Dict, Any, Optional
from unittest.mock import patch

from ygo_combo.engine.bindings import CHAIN_PROMPT_TRIGGERS
from ygo_combo.enumeration.handlers import (
    MessageHandlerMixin, automatic_chain_response, is_trigger_choice, monster_zone_choices,
)
from ygo_combo.types import Action


# Mock get_card_name for all tests
def mock_get_card_name(code):
    """Return a predictable name for testing."""
    return f"Card_{code}"


class HandlerHarness(MessageHandlerMixin):
    """Test harness that provides all dependencies expected by MessageHandlerMixin.

    Expected Attributes (from handlers.py docstring):
        - lib: The CFFI library handle
        - dedupe_intermediate: bool - Whether to dedupe intermediate states
        - transposition_table: TranspositionTable instance
        - intermediate_states_pruned: int - Counter for pruned states
        - verbose: bool - Enable verbose logging
        - prioritize_cards: set - Card codes to prioritize
        - prioritize_order: list - Order of prioritized cards
        - failed_at_context: dict - Context hash -> set of failed card codes

    Expected Methods:
        - log(msg, depth): Log a message at given depth
        - _recurse(action_history): Continue enumeration with action history
        - _record_terminal(action_history, reason): Record a terminal state
        - _compute_select_card_context(select_data): Compute context hash
        - _mark_card_failed_at_context(context_hash, card_code): Mark card failed
    """

    def __init__(
        self,
        dedupe_intermediate: bool = False,
        verbose: bool = False,
        prioritize_cards: Optional[set] = None,
        prioritize_order: Optional[list] = None,
    ):
        # Required attributes
        self.lib = None  # Not needed for simple handlers
        self.dedupe_intermediate = dedupe_intermediate
        self.transposition_table = MockTranspositionTable()
        self.intermediate_states_pruned = 0
        self.verbose = verbose
        self.prioritize_cards = prioritize_cards or set()
        self.prioritize_order = prioritize_order or []
        self.failed_at_context = {}

        # Test tracking
        self.recorded_recurses: List[List[Action]] = []
        self.recorded_terminals: List[tuple] = []
        self.log_messages: List[str] = []
        self.marked_failed: List[tuple] = []  # (context_hash, card_code)

    def log(self, msg: str, depth: int) -> None:
        """Record log messages for test assertions."""
        self.log_messages.append(f"[{depth}] {msg}")

    def _recurse(self, action_history: List[Action]) -> None:
        """Record the action history for test assertions."""
        self.recorded_recurses.append(action_history.copy())

    def _record_terminal(self, action_history: List[Action], reason: str) -> None:
        """Record terminal states for test assertions."""
        self.recorded_terminals.append((action_history.copy(), reason))

    def _compute_select_card_context(self, select_data: dict) -> int:
        """Return a simple hash for testing."""
        return hash(str(sorted(select_data.items())))

    def _mark_card_failed_at_context(self, context_hash: int, card_code: int) -> None:
        """Track marked failures for test assertions."""
        self.marked_failed.append((context_hash, card_code))
        if context_hash not in self.failed_at_context:
            self.failed_at_context[context_hash] = set()
        self.failed_at_context[context_hash].add(card_code)


class MockTranspositionTable:
    """Mock transposition table for testing."""

    def __init__(self):
        self.stored = {}

    def lookup(self, state_hash):
        return self.stored.get(state_hash)

    def store(self, state_hash, entry):
        self.stored[state_hash] = entry


# =============================================================================
# Tests for _handle_select_position
# =============================================================================

class TestHandleSelectPosition:
    """Tests for _handle_select_position - always selects ATK position."""

    def test_always_returns_attack_position(self):
        """Handler should always select face-up ATK position (0x1)."""
        harness = HandlerHarness()
        action_history = []
        msg_data = {}  # Unused by this handler

        harness._handle_select_position(None, action_history, msg_data)

        assert len(harness.recorded_recurses) == 1
        recorded = harness.recorded_recurses[0]
        assert len(recorded) == 1

        action = recorded[0]
        assert action.action_type == "SELECT_POSITION"
        assert action.response_value == 0x1
        assert struct.unpack("<I", action.response_bytes)[0] == 0x1
        assert "ATK" in action.description

    def test_appends_to_existing_history(self):
        """Handler should append action to existing action history."""
        harness = HandlerHarness()
        existing_action = Action(
            action_type="ACTIVATE",
            message_type=0,
            response_value=0,
            response_bytes=b"",
            description="Previous action",
        )
        action_history = [existing_action]

        harness._handle_select_position(None, action_history, {})

        assert len(harness.recorded_recurses) == 1
        recorded = harness.recorded_recurses[0]
        assert len(recorded) == 2
        assert recorded[0] is existing_action
        assert recorded[1].action_type == "SELECT_POSITION"

    def test_no_terminal_recorded(self):
        """Position selection should not record terminal state."""
        harness = HandlerHarness()
        harness._handle_select_position(None, [], {})

        assert len(harness.recorded_terminals) == 0


# =============================================================================
# Tests for _handle_yes_no
# =============================================================================

class TestHandleYesNo:
    """Tests for _handle_yes_no - branches on Yes and No."""

    def test_branches_yes_and_no(self):
        """Handler should create branches for both Yes and No."""
        harness = HandlerHarness()
        msg_type = 15  # MSG_SELECT_YESNO

        harness._handle_yes_no(None, [], {}, msg_type)

        assert len(harness.recorded_recurses) == 2

        # First branch is Yes
        yes_action = harness.recorded_recurses[0][0]
        assert yes_action.action_type == "YES_NO"
        assert yes_action.response_value == 1
        assert struct.unpack("<I", yes_action.response_bytes)[0] == 1
        assert "Yes" in yes_action.description

        # Second branch is No
        no_action = harness.recorded_recurses[1][0]
        assert no_action.action_type == "YES_NO"
        assert no_action.response_value == 0
        assert struct.unpack("<I", no_action.response_bytes)[0] == 0
        assert "No" in no_action.description

    def test_yes_explored_first(self):
        """Yes should be explored before No (order matters for pruning)."""
        harness = HandlerHarness()

        harness._handle_yes_no(None, [], {}, 15)

        first_value = harness.recorded_recurses[0][0].response_value
        second_value = harness.recorded_recurses[1][0].response_value
        assert first_value == 1  # Yes first
        assert second_value == 0  # No second

    def test_preserves_message_type(self):
        """Handler should preserve the message type in the action."""
        harness = HandlerHarness()
        msg_type = 14  # MSG_SELECT_EFFECTYN

        harness._handle_yes_no(None, [], {}, msg_type)

        assert harness.recorded_recurses[0][0].message_type == 14
        assert harness.recorded_recurses[1][0].message_type == 14

    def test_logs_both_branches(self):
        """Handler should log both Yes and No branches."""
        harness = HandlerHarness()

        harness._handle_yes_no(None, [], {}, 15)

        assert any("Yes" in msg for msg in harness.log_messages)
        assert any("No" in msg for msg in harness.log_messages)

    def test_no_terminal_recorded(self):
        """Yes/No selection should not record terminal state."""
        harness = HandlerHarness()
        harness._handle_yes_no(None, [], {}, 15)

        assert len(harness.recorded_terminals) == 0


# =============================================================================
# Tests for _handle_select_option
# =============================================================================

class TestHandleSelectOption:
    """Tests for _handle_select_option - iterates over available options."""

    def test_branches_on_each_option(self):
        """Handler should create a branch for each option."""
        harness = HandlerHarness()
        msg_data = {
            "count": 3,
            "options": [
                {"desc": 100},
                {"desc": 200},
                {"desc": 300},
            ]
        }

        harness._handle_select_option(None, [], msg_data)

        assert len(harness.recorded_recurses) == 3

        for i, recorded in enumerate(harness.recorded_recurses):
            action = recorded[0]
            assert action.action_type == "SELECT_OPTION"
            assert action.response_value == i
            assert struct.unpack("<I", action.response_bytes)[0] == i

    def test_includes_desc_in_description(self):
        """Handler should include option desc in the action description."""
        harness = HandlerHarness()
        msg_data = {
            "count": 2,
            "options": [
                {"desc": 12345},
                {"desc": 67890},
            ]
        }

        harness._handle_select_option(None, [], msg_data)

        assert "12345" in harness.recorded_recurses[0][0].description
        assert "67890" in harness.recorded_recurses[1][0].description

    def test_handles_missing_options_list(self):
        """Handler should work when options list is shorter than count."""
        harness = HandlerHarness()
        msg_data = {
            "count": 3,
            "options": [{"desc": 100}]  # Only one option provided
        }

        harness._handle_select_option(None, [], msg_data)

        # Should still create 3 branches
        assert len(harness.recorded_recurses) == 3
        # Missing options should use desc=0
        assert "desc=0" in harness.recorded_recurses[2][0].description

    def test_handles_none_msg_data(self):
        """Handler should handle None msg_data with defaults."""
        harness = HandlerHarness()

        harness._handle_select_option(None, [], None)

        # Default count is 2
        assert len(harness.recorded_recurses) == 2

    def test_handles_empty_msg_data(self):
        """Handler should handle empty msg_data with defaults."""
        harness = HandlerHarness()

        harness._handle_select_option(None, [], {})

        # Default count is 2
        assert len(harness.recorded_recurses) == 2

    def test_logs_option_count(self):
        """Handler should log the number of available options."""
        harness = HandlerHarness()
        msg_data = {"count": 4, "options": []}

        harness._handle_select_option(None, [], msg_data)

        assert any("4 options" in msg for msg in harness.log_messages)

    def test_logs_each_branch(self):
        """Handler should log each option branch."""
        harness = HandlerHarness()
        msg_data = {"count": 2, "options": []}

        harness._handle_select_option(None, [], msg_data)

        assert any("Option 0" in msg for msg in harness.log_messages)
        assert any("Option 1" in msg for msg in harness.log_messages)


# =============================================================================
# Tests for _handle_legacy_message_12
# =============================================================================

class TestHandleLegacyMessage12:
    """Tests for _handle_legacy_message_12 - legacy Yes/No prompt."""

    def test_branches_yes_and_no(self):
        """Handler should create branches for both Yes (1) and No (0)."""
        harness = HandlerHarness()

        harness._handle_legacy_message_12(None, [], {})

        assert len(harness.recorded_recurses) == 2

        # First branch is Yes (1)
        yes_action = harness.recorded_recurses[0][0]
        assert yes_action.action_type == "LEGACY_12"
        assert yes_action.response_value == 1
        assert yes_action.message_type == 12

        # Second branch is No (0)
        no_action = harness.recorded_recurses[1][0]
        assert no_action.action_type == "LEGACY_12"
        assert no_action.response_value == 0

    def test_yes_explored_first(self):
        """Yes should be explored before No."""
        harness = HandlerHarness()

        harness._handle_legacy_message_12(None, [], {})

        assert harness.recorded_recurses[0][0].response_value == 1
        assert harness.recorded_recurses[1][0].response_value == 0


# =============================================================================
# Tests for _handle_select_place
# =============================================================================

def no_linked_zones(lib, duel, player):
    """Stand-in for linked_main_zones: no Link Monster points anywhere."""
    return set()


ALL_MONSTER_ZONES_TAKEN = 0x7F
ALL_SPELL_ZONES_TAKEN = 0x1F00
EXTRA_MONSTER_ZONES_TAKEN = 0x60
MAIN_MONSTER_ZONES_TAKEN = 0x1F


@patch('ygo_combo.enumeration.handlers.linked_main_zones', no_linked_zones)
class TestHandleSelectPlace:
    """Tests for _handle_select_place - zone selection from flag bitfield.

    A set bit means the zone cannot be chosen: bits 0-6 are Monster Zones (5 and 6
    the Extra Monster Zones), bits 8-12 Spell & Trap Zones.
    """

    def zones(self, harness):
        return [struct.unpack("<BBB", history[0].response_bytes)[1:]
                for history in harness.recorded_recurses]

    def test_selects_first_available_szone(self):
        """A Spell/Trap placement goes to the first free Spell & Trap Zone."""
        harness = HandlerHarness()
        msg_data = {"player": 0, "flag": ALL_MONSTER_ZONES_TAKEN}

        harness._handle_select_place(None, [], msg_data)

        assert len(harness.recorded_recurses) == 1
        action = harness.recorded_recurses[0][0]
        assert action.action_type == "SELECT_PLACE"
        player, location, sequence = struct.unpack("<BBB", action.response_bytes)
        assert player == 0
        assert location == 0x08  # S/T zone
        assert sequence == 0  # First available

    def test_selects_monster_zone_when_szone_full(self):
        """A monster placement goes to the first free Main Monster Zone."""
        harness = HandlerHarness()
        msg_data = {"player": 0, "flag": ALL_SPELL_ZONES_TAKEN}

        harness._handle_select_place(None, [], msg_data)

        assert self.zones(harness) == [(0x04, 0)]

    def test_skips_occupied_szone(self):
        """Handler should skip occupied S/T zones."""
        harness = HandlerHarness()
        # Zone 0 occupied (bit 8 set), zones 1-4 available
        msg_data = {"player": 0, "flag": ALL_MONSTER_ZONES_TAKEN | 0x100}

        harness._handle_select_place(None, [], msg_data)

        assert self.zones(harness) == [(0x08, 1)]

    def test_skips_occupied_monster_zone(self):
        harness = HandlerHarness()
        msg_data = {"player": 0, "flag": ALL_SPELL_ZONES_TAKEN | 0x3}

        harness._handle_select_place(None, [], msg_data)

        assert self.zones(harness) == [(0x04, 2)]

    def test_uses_extra_monster_zone_when_no_main_zone_is_allowed(self):
        """A Link Summon with nothing pointing anywhere may only use zones 5 and 6."""
        harness = HandlerHarness()
        msg_data = {"player": 0, "flag": ALL_SPELL_ZONES_TAKEN | MAIN_MONSTER_ZONES_TAKEN}

        harness._handle_select_place(None, [], msg_data)

        assert self.zones(harness) == [(0x04, 5)]

    def test_prefers_main_zone_over_extra_monster_zone(self):
        """A Fusion Monster may use either; it does not take the Extra Monster Zone."""
        harness = HandlerHarness()
        msg_data = {"player": 0, "flag": ALL_SPELL_ZONES_TAKEN}

        harness._handle_select_place(None, [], msg_data)

        assert self.zones(harness) == [(0x04, 0)]

    def test_branches_on_linked_and_unlinked_zone(self):
        """With a Link Monster pointing to zone 2, try zone 2 and one unlinked zone."""
        harness = HandlerHarness()
        msg_data = {"player": 0, "flag": ALL_SPELL_ZONES_TAKEN | EXTRA_MONSTER_ZONES_TAKEN}

        with patch('ygo_combo.enumeration.handlers.linked_main_zones', lambda lib, duel, player: {2}):
            harness._handle_select_place(None, [], msg_data)

        assert self.zones(harness) == [(0x04, 2), (0x04, 0)]

    def test_respects_player_field(self):
        """Handler should use the player value from msg_data."""
        harness = HandlerHarness()
        msg_data = {"player": 1, "flag": 0}

        harness._handle_select_place(None, [], msg_data)

        action = harness.recorded_recurses[0][0]
        player, _, _ = struct.unpack("<BBB", action.response_bytes)
        assert player == 1

    def test_no_branch_when_nothing_is_selectable(self):
        harness = HandlerHarness()
        msg_data = {"player": 0, "flag": 0xFFFFFFFF}

        harness._handle_select_place(None, [], msg_data)

        assert harness.recorded_recurses == []

    def test_logs_flag_value(self):
        """Handler should log the flag value."""
        harness = HandlerHarness()
        msg_data = {"player": 0, "flag": 0x1234}

        harness._handle_select_place(None, [], msg_data)

        assert any("0x00001234" in msg for msg in harness.log_messages)


# =============================================================================
# Tests for trigger-effect prompts (MSG_SELECT_CHAIN)
# =============================================================================

def chain_prompt(player=0, spe_count=CHAIN_PROMPT_TRIGGERS, forced=0, codes=(111, 222)):
    return {"player": player, "spe_count": spe_count, "forced": forced, "count": len(codes),
            "chains": [{"code": code, "desc": code * 16} for code in codes]}


class TestIsTriggerChoice:
    """Which chain prompts the enumerator treats as decisions."""

    def test_simultaneous_triggers_of_the_turn_player_are_a_decision(self):
        assert is_trigger_choice(chain_prompt())

    def test_a_response_window_is_not(self):
        assert not is_trigger_choice(chain_prompt(spe_count=0))
        assert not is_trigger_choice(chain_prompt(spe_count=2))

    def test_the_opponents_prompt_is_not(self):
        assert not is_trigger_choice(chain_prompt(player=1))

    def test_an_empty_prompt_is_not(self):
        assert not is_trigger_choice(chain_prompt(codes=()))


class TestAutomaticChainResponse:
    def test_declines_when_nothing_is_forced(self):
        assert automatic_chain_response(chain_prompt(spe_count=0)) == struct.pack("<i", -1)

    def test_takes_the_first_effect_when_one_is_forced(self):
        assert automatic_chain_response(chain_prompt(spe_count=0, forced=1)) == struct.pack("<i", 0)


@patch('ygo_combo.enumeration.handlers.get_card_name', mock_get_card_name)
class TestHandleChain:
    """Tests for _handle_chain - which simultaneous triggers to activate."""

    def test_branches_on_each_trigger_and_on_declining(self):
        harness = HandlerHarness()

        harness._handle_chain(None, [], chain_prompt(codes=(111, 222)))

        actions = [history[0] for history in harness.recorded_recurses]
        assert [a.action_type for a in actions] == ["CHAIN", "CHAIN", "CHAIN_DECLINE"]
        assert [a.response_bytes for a in actions] == [
            struct.pack("<i", 0), struct.pack("<i", 1), struct.pack("<i", -1)]
        assert actions[0].card_code == 111 and actions[1].card_code == 222

    def test_forced_triggers_cannot_be_declined(self):
        harness = HandlerHarness()

        harness._handle_chain(None, [], chain_prompt(forced=1))

        assert [h[0].action_type for h in harness.recorded_recurses] == ["CHAIN", "CHAIN"]

    def test_two_copies_of_the_same_trigger_are_one_branch(self):
        harness = HandlerHarness()

        harness._handle_chain(None, [], chain_prompt(codes=(111, 111)))

        assert [h[0].action_type for h in harness.recorded_recurses] == ["CHAIN", "CHAIN_DECLINE"]


class TestMonsterZoneChoices:
    def test_no_link_monster_gives_the_first_main_zone(self):
        assert monster_zone_choices([0, 1, 2, 3, 4, 5, 6], set()) == [0]

    def test_linked_zone_first_then_one_unlinked(self):
        assert monster_zone_choices([0, 1, 2, 3, 4], {2, 4}) == [2, 0]

    def test_only_linked_zones_free(self):
        assert monster_zone_choices([0, 2], {0, 2}) == [0]

    def test_extra_monster_zone_only_as_a_last_resort(self):
        assert monster_zone_choices([5, 6], set()) == [5]


# =============================================================================
# Tests for setting Traps from the hand (MSG_IDLE)
# =============================================================================

@patch('ygo_combo.enumeration.handlers.get_card_name', mock_get_card_name)
class TestHandleIdleSet:
    """Traps (and Quick-Play Spells) in hand can be Set; other Spells are not Set."""

    TRAP, SPELL = 500, 600

    def idle(self, sset):
        return {"activatable": [], "spsummon": [], "summonable": [], "mset": [], "to_ep": 1,
                "sset": [{"code": code, "con": 0, "loc": 2, "seq": i} for i, code in enumerate(sset)]}

    def run(self, sset):
        harness = HandlerHarness()
        with patch('ygo_combo.enumeration.handlers.is_set_for_later', lambda code: code == self.TRAP):
            harness._handle_idle(None, [], self.idle(sset))
        return [history[0] for history in harness.recorded_recurses]

    def test_a_trap_is_offered_as_a_set(self):
        actions = self.run([self.SPELL, self.TRAP])

        assert [a.action_type for a in actions] == ["SSET"]
        assert actions[0].card_code == self.TRAP
        assert actions[0].response_bytes == struct.pack("<I", (1 << 16) | 4)

    def test_two_copies_are_one_branch(self):
        assert len(self.run([self.TRAP, self.TRAP])) == 1

    def test_spells_are_not_set(self):
        assert self.run([self.SPELL]) == []


# =============================================================================
# Tests for _handle_select_card
# =============================================================================

@patch('ygo_combo.enumeration.handlers.get_card_name', mock_get_card_name)
class TestHandleSelectCardSingleSelection:
    """Tests for _handle_select_card with min=max=1 (single card selection)."""

    def test_single_card_one_branch(self):
        """Single card available should create one branch."""
        harness = HandlerHarness()
        select_data = {
            "cards": [{"code": 12345}],
            "min": 1,
            "max": 1,
        }

        harness._handle_select_card(None, [], select_data)

        assert len(harness.recorded_recurses) == 1
        action = harness.recorded_recurses[0][0]
        assert action.action_type == "SELECT_CARD"
        assert action.card_code == 12345
        assert "Card_12345" in action.description

    def test_two_unique_cards_two_branches(self):
        """Two different cards should create two branches."""
        harness = HandlerHarness()
        select_data = {
            "cards": [{"code": 111}, {"code": 222}],
            "min": 1,
            "max": 1,
        }

        harness._handle_select_card(None, [], select_data)

        assert len(harness.recorded_recurses) == 2
        codes = [r[0].card_code for r in harness.recorded_recurses]
        assert 111 in codes
        assert 222 in codes

    def test_deduplication_same_code_one_branch(self):
        """Two copies of same card (same code) should create one branch."""
        harness = HandlerHarness()
        select_data = {
            "cards": [
                {"code": 12345},  # First copy
                {"code": 12345},  # Second copy (same card)
            ],
            "min": 1,
            "max": 1,
        }

        harness._handle_select_card(None, [], select_data)

        # Should only create ONE branch due to deduplication
        assert len(harness.recorded_recurses) == 1
        assert harness.recorded_recurses[0][0].card_code == 12345

    def test_deduplication_mixed_cards(self):
        """Mix of unique and duplicate cards should dedupe correctly."""
        harness = HandlerHarness()
        select_data = {
            "cards": [
                {"code": 111},
                {"code": 222},
                {"code": 111},  # Duplicate of first
                {"code": 333},
                {"code": 222},  # Duplicate of second
            ],
            "min": 1,
            "max": 1,
        }

        harness._handle_select_card(None, [], select_data)

        # Should create 3 branches (111, 222, 333)
        assert len(harness.recorded_recurses) == 3
        codes = [r[0].card_code for r in harness.recorded_recurses]
        assert sorted(codes) == [111, 222, 333]

    def test_uses_first_index_for_duplicates(self):
        """When deduping, should use the first occurrence's index."""
        harness = HandlerHarness()
        select_data = {
            "cards": [
                {"code": 999},  # Index 0
                {"code": 111},  # Index 1
                {"code": 999},  # Index 2 (duplicate, should be ignored)
            ],
            "min": 1,
            "max": 1,
        }

        harness._handle_select_card(None, [], select_data)

        # Find the action for code 999
        action_999 = None
        for r in harness.recorded_recurses:
            if r[0].card_code == 999:
                action_999 = r[0]
                break

        # The response should use index 0, not index 2
        assert action_999 is not None
        assert action_999.response_value == [0]


@patch('ygo_combo.enumeration.handlers.get_card_name', mock_get_card_name)
class TestHandleSelectCardPrioritization:
    """Tests for _handle_select_card priority sorting."""

    def test_priority_cards_explored_first(self):
        """Cards in prioritize_cards should be explored before others."""
        harness = HandlerHarness(
            prioritize_cards={222},  # Prioritize card 222
            prioritize_order=[222],
        )
        select_data = {
            "cards": [{"code": 111}, {"code": 222}, {"code": 333}],
            "min": 1,
            "max": 1,
        }

        harness._handle_select_card(None, [], select_data)

        # First branch should be the prioritized card
        first_code = harness.recorded_recurses[0][0].card_code
        assert first_code == 222

    def test_priority_order_respected(self):
        """Multiple prioritized cards should follow prioritize_order."""
        harness = HandlerHarness(
            prioritize_cards={111, 333},
            prioritize_order=[333, 111],  # 333 before 111
        )
        select_data = {
            "cards": [{"code": 111}, {"code": 222}, {"code": 333}],
            "min": 1,
            "max": 1,
        }

        harness._handle_select_card(None, [], select_data)

        codes = [r[0].card_code for r in harness.recorded_recurses]
        # 333 should come before 111, both before 222
        assert codes.index(333) < codes.index(111)
        assert codes.index(111) < codes.index(222)

    def test_non_priority_cards_maintain_order(self):
        """Non-prioritized cards should maintain original order."""
        harness = HandlerHarness(
            prioritize_cards={999},  # Card not in list
            prioritize_order=[999],
        )
        select_data = {
            "cards": [{"code": 111}, {"code": 222}, {"code": 333}],
            "min": 1,
            "max": 1,
        }

        harness._handle_select_card(None, [], select_data)

        codes = [r[0].card_code for r in harness.recorded_recurses]
        # Original order should be preserved
        assert codes == [111, 222, 333]


@patch('ygo_combo.enumeration.handlers.get_card_name', mock_get_card_name)
class TestHandleSelectCardFailedFiltering:
    """Tests for _handle_select_card failed card filtering."""

    def test_failed_cards_excluded(self):
        """Cards that led to SELECT_SUM_CANCEL should be excluded."""
        harness = HandlerHarness()

        # Create action history with a SELECT_CARD -> SELECT_SUM_CANCEL pattern
        select_action = Action(
            action_type="SELECT_CARD",
            message_type=0,
            response_value=[0],
            response_bytes=b"",
            description="Select Card_111",
            card_code=111,  # This card led to cancel
        )
        cancel_action = Action(
            action_type="SELECT_SUM_CANCEL",
            message_type=0,
            response_value=-1,
            response_bytes=b"",
            description="Cancel",
        )
        action_history = [select_action, cancel_action]

        select_data = {
            "cards": [{"code": 111}, {"code": 222}, {"code": 333}],
            "min": 1,
            "max": 1,
        }

        harness._handle_select_card(None, action_history, select_data)

        # Card 111 should be excluded
        codes = [r[-1].card_code for r in harness.recorded_recurses]
        assert 111 not in codes
        assert 222 in codes
        assert 333 in codes
        assert len(harness.recorded_recurses) == 2

    def test_non_failed_cards_included(self):
        """Cards without SELECT_SUM_CANCEL should not be excluded."""
        harness = HandlerHarness()

        # SELECT_CARD without a following SELECT_SUM_CANCEL
        select_action = Action(
            action_type="SELECT_CARD",
            message_type=0,
            response_value=[0],
            response_bytes=b"",
            description="Select Card_111",
            card_code=111,
        )
        other_action = Action(
            action_type="SELECT_SUM",  # Not CANCEL
            message_type=0,
            response_value=[0],
            response_bytes=b"",
            description="Sum select",
        )
        action_history = [select_action, other_action]

        select_data = {
            "cards": [{"code": 111}, {"code": 222}],
            "min": 1,
            "max": 1,
        }

        harness._handle_select_card(None, action_history, select_data)

        # Card 111 should NOT be excluded
        codes = [r[-1].card_code for r in harness.recorded_recurses]
        assert 111 in codes


@patch('ygo_combo.enumeration.handlers.get_card_name', mock_get_card_name)
class TestHandleSelectCardMultiSelect:
    """Tests for _handle_select_card with multi-card selection (min < max)."""

    def test_multi_select_creates_combinations(self):
        """Multi-select should create branches for each valid combination."""
        harness = HandlerHarness()
        select_data = {
            "cards": [{"code": 111}, {"code": 222}, {"code": 333}],
            "min": 2,
            "max": 2,
        }

        harness._handle_select_card(None, [], select_data)

        # C(3,2) = 3 combinations
        assert len(harness.recorded_recurses) == 3

    def test_multi_select_range(self):
        """Multi-select with min != max should create all valid sizes."""
        harness = HandlerHarness()
        select_data = {
            "cards": [{"code": 111}, {"code": 222}, {"code": 333}],
            "min": 1,
            "max": 2,
        }

        harness._handle_select_card(None, [], select_data)

        # 3 single selections + 3 pairs = 6 total
        assert len(harness.recorded_recurses) == 6

    def test_multi_select_deduplication(self):
        """Multi-select should deduplicate by card code."""
        harness = HandlerHarness()
        select_data = {
            "cards": [
                {"code": 111},
                {"code": 111},  # Duplicate
                {"code": 222},
            ],
            "min": 2,
            "max": 2,
        }

        harness._handle_select_card(None, [], select_data)

        # Only 2 unique codes, so only C(2,2) = 1 combination
        assert len(harness.recorded_recurses) == 1

    def test_multi_select_excludes_failed_cards(self):
        """Multi-select should exclude failed cards from combinations."""
        harness = HandlerHarness()

        # Mark card 111 as failed
        failed_select = Action(
            action_type="SELECT_CARD",
            message_type=0,
            response_value=[0],
            response_bytes=b"",
            description="",
            card_code=111,
        )
        cancel = Action(
            action_type="SELECT_SUM_CANCEL",
            message_type=0,
            response_value=-1,
            response_bytes=b"",
            description="",
        )

        select_data = {
            "cards": [{"code": 111}, {"code": 222}, {"code": 333}],
            "min": 2,
            "max": 2,
        }

        harness._handle_select_card(None, [failed_select, cancel], select_data)

        # Only 222 and 333 available, so C(2,2) = 1 combination
        assert len(harness.recorded_recurses) == 1


@patch('ygo_combo.enumeration.handlers.get_card_name', mock_get_card_name)
class TestHandleSelectCardContextHash:
    """Tests for context hash tracking in _handle_select_card."""

    def test_action_includes_context_hash(self):
        """SELECT_CARD action should include context_hash for backtracking."""
        harness = HandlerHarness()
        select_data = {
            "cards": [{"code": 12345}],
            "min": 1,
            "max": 1,
        }

        harness._handle_select_card(None, [], select_data)

        action = harness.recorded_recurses[0][0]
        assert action.context_hash is not None

    def test_same_data_same_hash(self):
        """Same select_data should produce same context hash."""
        harness = HandlerHarness()
        select_data = {
            "cards": [{"code": 111}, {"code": 222}],
            "min": 1,
            "max": 1,
        }

        harness._handle_select_card(None, [], select_data)

        # All actions from same call should have same context hash
        hashes = [r[0].context_hash for r in harness.recorded_recurses]
        assert len(set(hashes)) == 1  # All same


# =============================================================================
# Integration Tests
# =============================================================================

class TestActionHistoryChaining:
    """Tests that verify action history is properly maintained."""

    def test_multiple_handlers_chain_correctly(self):
        """Actions from multiple handler calls should chain correctly."""
        harness = HandlerHarness()

        # Simulate: position -> yes/no sequence
        harness._handle_select_position(None, [], {})
        first_action = harness.recorded_recurses[0][0]

        harness.recorded_recurses.clear()
        harness._handle_yes_no(None, [first_action], {}, 15)

        # Check that yes/no branches include the position action
        for recorded in harness.recorded_recurses:
            assert len(recorded) == 2
            assert recorded[0] is first_action
            assert recorded[1].action_type == "YES_NO"

    def test_action_history_not_mutated(self):
        """Original action history should not be mutated."""
        harness = HandlerHarness()
        original = [Action(
            action_type="TEST",
            message_type=0,
            response_value=0,
            response_bytes=b"",
            description="Original",
        )]
        original_copy = original.copy()

        harness._handle_yes_no(None, original, {}, 15)

        # Original should be unchanged
        assert len(original) == 1
        assert original == original_copy


# =============================================================================
# Tests for _handle_select_sum
# =============================================================================
# The engine's protocol (ygopro-core playerop.cpp): the selection cannot be
# cancelled, and the response has the same format as MSG_SELECT_CARD
# (int32 0, uint32 count, then uint32 indices into can_select).

def sum_actions(harness):
    """The first action of every branch the handler explored."""
    return [history[-1] for history in harness.recorded_recurses]


@patch('ygo_combo.enumeration.handlers.get_card_name', mock_get_card_name)
class TestHandleSelectSumBranches:
    """Tests for which selections _handle_select_sum explores."""

    def test_exact_mode_single_valid_combo(self):
        """Two cards that add up to the target give one branch."""
        harness = HandlerHarness()
        msg_data = {
            "can_select": [{"code": 111, "value": 6}, {"code": 222, "value": 6}],
            "target_sum": 12, "select_mode": 0, "min": 1, "max": 2,
        }

        harness._handle_select_sum(None, [], msg_data)

        actions = sum_actions(harness)
        assert [a.action_type for a in actions] == ["SELECT_SUM"]
        assert actions[0].response_value == [0, 1]

    def test_exact_mode_multiple_valid_combos(self):
        """Every distinct selection that reaches the target is explored."""
        harness = HandlerHarness()
        msg_data = {
            "can_select": [
                {"code": 111, "value": 4}, {"code": 222, "value": 2}, {"code": 333, "value": 2},
            ],
            "target_sum": 4, "select_mode": 0, "min": 1, "max": 3,
        }

        harness._handle_select_sum(None, [], msg_data)

        assert sorted(a.response_value for a in sum_actions(harness)) == [[0], [1, 2]]

    def test_at_least_mode_skips_surplus_cards(self):
        """In at-least mode a selection with a card it does not need is not legal."""
        harness = HandlerHarness()
        msg_data = {
            "can_select": [
                {"code": 111, "value": 3}, {"code": 222, "value": 2}, {"code": 333, "value": 4},
            ],
            "target_sum": 4, "select_mode": 1, "min": 0, "max": 0,
        }

        harness._handle_select_sum(None, [], msg_data)

        assert sorted(a.response_value for a in sum_actions(harness)) == [[0, 1], [2]]

    def test_must_select_cards_count_toward_the_sum(self):
        """Cards the engine forces in are added to the total, not to the response."""
        harness = HandlerHarness()
        msg_data = {
            "must_select": [{"code": 999, "value": 2}],
            "can_select": [{"code": 111, "value": 6}, {"code": 222, "value": 4}],
            "target_sum": 8, "select_mode": 0, "min": 1, "max": 2,
        }

        harness._handle_select_sum(None, [], msg_data)

        assert [a.response_value for a in sum_actions(harness)] == [[0]]

    def test_no_cancel_branch(self):
        """Sum selection cannot be cancelled, so no cancel branch is explored."""
        harness = HandlerHarness()
        msg_data = {
            "can_select": [{"code": 111, "value": 6}],
            "target_sum": 6, "select_mode": 0, "min": 1, "max": 1,
        }

        harness._handle_select_sum(None, [], msg_data)

        assert all(a.action_type == "SELECT_SUM" for a in sum_actions(harness))
        assert harness.marked_failed == []

    def test_no_valid_selection_explores_nothing(self):
        """If nothing reaches the target there is no branch (and no guess)."""
        harness = HandlerHarness()
        msg_data = {
            "can_select": [{"code": 111, "value": 3}, {"code": 222, "value": 4}],
            "target_sum": 10, "select_mode": 0, "min": 1, "max": 2,
        }

        harness._handle_select_sum(None, [], msg_data)

        assert harness.recorded_recurses == []

    def test_history_is_extended(self):
        """Each branch continues from the actions taken so far."""
        harness = HandlerHarness()
        earlier = Action(action_type="ACTIVATE", message_type=11, response_value=0,
                         response_bytes=b"", description="earlier")
        msg_data = {
            "can_select": [{"code": 111, "value": 6}],
            "target_sum": 6, "select_mode": 0, "min": 1, "max": 1,
        }

        harness._handle_select_sum(None, [earlier], msg_data)

        assert harness.recorded_recurses[0][0] is earlier
        assert len(harness.recorded_recurses[0]) == 2


@patch('ygo_combo.enumeration.handlers.get_card_name', mock_get_card_name)
class TestHandleSelectSumDeduplication:
    """Tests for deduplication by card code in _handle_select_sum."""

    def test_same_cards_by_code_explored_once(self):
        """Selecting either copy of the same card leads to the same state."""
        harness = HandlerHarness()
        msg_data = {
            "can_select": [
                {"code": 111, "value": 6}, {"code": 111, "value": 6}, {"code": 111, "value": 6},
            ],
            "target_sum": 12, "select_mode": 0, "min": 1, "max": 3,
        }

        harness._handle_select_sum(None, [], msg_data)

        assert len(sum_actions(harness)) == 1

    def test_different_cards_are_separate_branches(self):
        harness = HandlerHarness()
        msg_data = {
            "can_select": [
                {"code": 111, "value": 6}, {"code": 222, "value": 6}, {"code": 333, "value": 6},
            ],
            "target_sum": 12, "select_mode": 0, "min": 1, "max": 3,
        }

        harness._handle_select_sum(None, [], msg_data)

        assert len(sum_actions(harness)) == 3


@patch('ygo_combo.enumeration.handlers.get_card_name', mock_get_card_name)
class TestHandleSelectSumResponseFormat:
    """Tests for the bytes sent back to the engine."""

    def test_response_is_type_count_and_u32_indices(self):
        harness = HandlerHarness()
        msg_data = {
            "can_select": [
                {"code": 111, "value": 3}, {"code": 222, "value": 2}, {"code": 333, "value": 9},
            ],
            "target_sum": 5, "select_mode": 0, "min": 1, "max": 3,
        }

        harness._handle_select_sum(None, [], msg_data)

        response = sum_actions(harness)[0].response_bytes
        assert response == struct.pack("<iIII", 0, 2, 0, 1)

    def test_must_select_cards_are_not_in_the_response(self):
        """Indices refer to can_select only; forced cards are implicit."""
        harness = HandlerHarness()
        msg_data = {
            "must_select": [{"code": 999, "value": 2}],
            "can_select": [{"code": 111, "value": 4}, {"code": 222, "value": 6}],
            "target_sum": 8, "select_mode": 0, "min": 1, "max": 2,
        }

        harness._handle_select_sum(None, [], msg_data)

        assert sum_actions(harness)[0].response_bytes == struct.pack("<iII", 0, 1, 1)

    def test_description_names_cards_and_sum(self):
        harness = HandlerHarness()
        msg_data = {
            "can_select": [{"code": 111, "value": 6}, {"code": 222, "value": 6}],
            "target_sum": 12, "select_mode": 0, "min": 1, "max": 2,
        }

        harness._handle_select_sum(None, [], msg_data)

        assert sum_actions(harness)[0].description == "Sum select: Card_111, Card_222 (sum=12)"


# =============================================================================
# Tests for _handle_idle
# =============================================================================

class MockIntermediateState:
    """Mock IntermediateState for testing transposition table behavior."""

    def __init__(self, hash_value=12345):
        self._hash_value = hash_value

    def zobrist_hash(self):
        return self._hash_value


@patch('ygo_combo.enumeration.handlers.get_card_name', mock_get_card_name)
class TestHandleIdleBranching:
    """Tests for _handle_idle branching on different action types."""

    def test_branches_on_activatable(self):
        """Handler should create one branch per activatable card."""
        harness = HandlerHarness()
        idle_data = {
            "activatable": [
                {"code": 111, "loc": 2, "desc": 0},
                {"code": 222, "loc": 4, "desc": 1},
            ],
            "spsummon": [],
            "summonable": [],
            "to_ep": False,
        }

        harness._handle_idle(None, [], idle_data)

        # Should have 2 branches for activatable cards
        assert len(harness.recorded_recurses) == 2
        action_types = [r[0].action_type for r in harness.recorded_recurses]
        assert action_types == ["ACTIVATE", "ACTIVATE"]

    def test_branches_on_spsummon(self):
        """Handler should create one branch per special summon."""
        harness = HandlerHarness()
        idle_data = {
            "activatable": [],
            "spsummon": [
                {"code": 333},
                {"code": 444},
                {"code": 555},
            ],
            "summonable": [],
            "to_ep": False,
        }

        harness._handle_idle(None, [], idle_data)

        assert len(harness.recorded_recurses) == 3
        action_types = [r[0].action_type for r in harness.recorded_recurses]
        assert action_types == ["SPSUMMON", "SPSUMMON", "SPSUMMON"]

    def test_branches_on_summonable(self):
        """Handler should create one branch per normal summon."""
        harness = HandlerHarness()
        idle_data = {
            "activatable": [],
            "spsummon": [],
            "summonable": [{"code": 666}],
            "to_ep": False,
        }

        harness._handle_idle(None, [], idle_data)

        assert len(harness.recorded_recurses) == 1
        assert harness.recorded_recurses[0][0].action_type == "SUMMON"
        assert harness.recorded_recurses[0][0].card_code == 666

    def test_pass_when_to_ep_true(self):
        """Handler should create PASS terminal when to_ep is true."""
        harness = HandlerHarness()
        idle_data = {
            "activatable": [],
            "spsummon": [],
            "summonable": [],
            "to_ep": True,
        }

        harness._handle_idle(None, [], idle_data)

        # PASS should be recorded as terminal, not recurse
        assert len(harness.recorded_terminals) == 1
        action = harness.recorded_terminals[0][0][0]  # (history, reason)[0][0]
        assert action.action_type == "PASS"
        assert "End Phase" in action.description


@patch('ygo_combo.enumeration.handlers.get_card_name', mock_get_card_name)
class TestHandleIdleActionFormat:
    """Tests for _handle_idle action response formats."""

    def test_activate_action_format(self):
        """ACTIVATE action should have correct response format."""
        harness = HandlerHarness()
        idle_data = {
            "activatable": [{"code": 12345, "loc": 2, "desc": 3}],
            "spsummon": [],
            "summonable": [],
            "to_ep": False,
        }

        harness._handle_idle(None, [], idle_data)

        action = harness.recorded_recurses[0][0]
        assert action.action_type == "ACTIVATE"
        assert action.card_code == 12345
        assert action.card_name == "Card_12345"
        # Response: (index << 16) | 5 (IDLE_RESPONSE_ACTIVATE)
        expected_value = (0 << 16) | 5
        assert action.response_value == expected_value
        assert struct.unpack("<I", action.response_bytes)[0] == expected_value

    def test_spsummon_action_format(self):
        """SPSUMMON action should have response_value = (i << 16) | 1."""
        harness = HandlerHarness()
        idle_data = {
            "activatable": [],
            "spsummon": [{"code": 111}, {"code": 222}],
            "summonable": [],
            "to_ep": False,
        }

        harness._handle_idle(None, [], idle_data)

        # Check second SPSUMMON (index 1)
        action = harness.recorded_recurses[1][0]
        assert action.action_type == "SPSUMMON"
        expected_value = (1 << 16) | 1  # index 1, SPSUMMON type
        assert action.response_value == expected_value
        assert struct.unpack("<I", action.response_bytes)[0] == expected_value

    def test_summon_action_format(self):
        """SUMMON action should have response_value = (i << 16) | 0."""
        harness = HandlerHarness()
        idle_data = {
            "activatable": [],
            "spsummon": [],
            "summonable": [{"code": 333}, {"code": 444}],
            "to_ep": False,
        }

        harness._handle_idle(None, [], idle_data)

        # Check second SUMMON (index 1)
        action = harness.recorded_recurses[1][0]
        assert action.action_type == "SUMMON"
        expected_value = (1 << 16) | 0  # index 1, SUMMON type
        assert action.response_value == expected_value
        assert struct.unpack("<I", action.response_bytes)[0] == expected_value


@patch('ygo_combo.enumeration.handlers.get_card_name', mock_get_card_name)
class TestHandleIdleDeduplication:
    """Tests for _handle_idle transposition table deduplication."""

    @patch('ygo_combo.enumeration.handlers.IntermediateState')
    def test_deduplication_enabled_skips_duplicate_state(self, mock_state_class):
        """Handler should skip processing when state is already in transposition table."""
        harness = HandlerHarness(dedupe_intermediate=True)

        # Set up mock to return a state with known hash
        mock_state = MockIntermediateState(hash_value=99999)
        mock_state_class.from_engine.return_value = mock_state

        # Pre-populate transposition table with this hash
        harness.transposition_table.stored[99999] = "existing_entry"

        idle_data = {
            "activatable": [{"code": 111, "loc": 2, "desc": 0}],
            "spsummon": [],
            "summonable": [],
            "to_ep": False,
        }

        harness._handle_idle(None, [], idle_data)

        # Should return early - no branches created
        assert len(harness.recorded_recurses) == 0
        assert harness.intermediate_states_pruned == 1

    @patch('ygo_combo.enumeration.handlers.IntermediateState')
    def test_deduplication_disabled_no_pruning(self, mock_state_class):
        """Handler should not prune when dedupe_intermediate is False."""
        harness = HandlerHarness(dedupe_intermediate=False)

        idle_data = {
            "activatable": [{"code": 111, "loc": 2, "desc": 0}],
            "spsummon": [],
            "summonable": [],
            "to_ep": False,
        }

        harness._handle_idle(None, [], idle_data)

        # Should process - IntermediateState.from_engine never called
        mock_state_class.from_engine.assert_not_called()
        assert len(harness.recorded_recurses) == 1

    @patch('ygo_combo.enumeration.handlers.IntermediateState')
    def test_stores_state_in_transposition_table(self, mock_state_class):
        """Handler should store new states in transposition table."""
        harness = HandlerHarness(dedupe_intermediate=True)

        mock_state = MockIntermediateState(hash_value=77777)
        mock_state_class.from_engine.return_value = mock_state

        idle_data = {
            "activatable": [{"code": 111, "loc": 2, "desc": 0}],
            "spsummon": [],
            "summonable": [],
            "to_ep": False,
        }

        harness._handle_idle(None, [], idle_data)

        # State should be stored
        assert 77777 in harness.transposition_table.stored
        # Branch should be created
        assert len(harness.recorded_recurses) == 1


# =============================================================================
# Tests for _handle_select_unselect_card
# =============================================================================

@patch('ygo_combo.enumeration.handlers.get_card_name', mock_get_card_name)
class TestHandleSelectUnselectCardBasic:
    """Tests for _handle_select_unselect_card basic functionality."""

    def test_branches_on_each_unique_card(self):
        """Handler should create one branch per unique card code."""
        harness = HandlerHarness()
        msg_data = {
            "finishable": 0,
            "select_cards": [
                {"code": 111},
                {"code": 222},
                {"code": 333},
            ],
            "unselect_cards": [],
        }

        harness._handle_select_unselect_card(None, [], msg_data)

        assert len(harness.recorded_recurses) == 3
        codes = [r[0].card_code for r in harness.recorded_recurses]
        assert set(codes) == {111, 222, 333}

    def test_finish_option_when_finishable_with_unselect(self):
        """Handler should create finish branch when finishable=True with unselect cards."""
        harness = HandlerHarness()
        msg_data = {
            "finishable": 1,
            "select_cards": [{"code": 111}],
            "unselect_cards": [{"code": 999}],  # Has unselect cards
        }

        harness._handle_select_unselect_card(None, [], msg_data)

        # Should have finish + select branches
        assert len(harness.recorded_recurses) == 2
        action_types = [r[0].action_type for r in harness.recorded_recurses]
        assert "SELECT_UNSELECT_FINISH" in action_types
        assert "SELECT_UNSELECT_SELECT" in action_types

        # Finish should be first
        assert harness.recorded_recurses[0][0].action_type == "SELECT_UNSELECT_FINISH"
        assert harness.recorded_recurses[0][0].response_value == -1

    def test_no_finish_when_not_finishable(self):
        """Handler should not create finish branch when finishable=False."""
        harness = HandlerHarness()
        msg_data = {
            "finishable": 0,
            "select_cards": [{"code": 111}],
            "unselect_cards": [{"code": 999}],
        }

        harness._handle_select_unselect_card(None, [], msg_data)

        # Only select branches
        assert len(harness.recorded_recurses) == 1
        assert harness.recorded_recurses[0][0].action_type == "SELECT_UNSELECT_SELECT"


@patch('ygo_combo.enumeration.handlers.get_card_name', mock_get_card_name)
class TestHandleSelectUnselectCardDeduplication:
    """Tests for _handle_select_unselect_card deduplication behavior."""

    def test_duplicate_codes_one_branch(self):
        """Duplicate card codes should create only one branch."""
        harness = HandlerHarness()
        msg_data = {
            "finishable": 0,
            "select_cards": [
                {"code": 111},
                {"code": 111},  # Duplicate
                {"code": 222},
                {"code": 111},  # Another duplicate
            ],
            "unselect_cards": [],
        }

        harness._handle_select_unselect_card(None, [], msg_data)

        # Should dedupe to 2 unique codes
        assert len(harness.recorded_recurses) == 2
        codes = [r[0].card_code for r in harness.recorded_recurses]
        assert set(codes) == {111, 222}

    def test_response_format_correct(self):
        """Response should be struct.pack('<ii', 1, index)."""
        harness = HandlerHarness()
        msg_data = {
            "finishable": 0,
            "select_cards": [
                {"code": 111},
                {"code": 222},  # index 1
            ],
            "unselect_cards": [],
        }

        harness._handle_select_unselect_card(None, [], msg_data)

        # Check second card response (index 1)
        action = harness.recorded_recurses[1][0]
        assert action.action_type == "SELECT_UNSELECT_SELECT"
        count, index = struct.unpack("<ii", action.response_bytes)
        assert count == 1
        assert index == 1  # Second card


# =============================================================================
# Tests for _handle_select_tribute
# =============================================================================

@patch('ygo_combo.enumeration.handlers.get_card_name', mock_get_card_name)
class TestHandleSelectTributeBasic:
    """Tests for _handle_select_tribute basic functionality."""

    @patch('ygo_combo.enumeration.handlers.find_valid_tribute_combinations')
    def test_creates_tribute_branches(self, mock_find_combos):
        """Handler should create one branch per valid tribute combination."""
        mock_find_combos.return_value = [[0], [1], [0, 1]]

        harness = HandlerHarness()
        msg_data = {
            "cards": [
                {"index": 0, "code": 111, "release_param": 1},
                {"index": 1, "code": 222, "release_param": 1},
            ],
            "min": 1,
            "max": 2,
            "cancelable": False,
        }

        harness._handle_select_tribute(None, [], msg_data)

        # Should have 3 branches (3 unique combos)
        assert len(harness.recorded_recurses) == 3
        action_types = [r[0].action_type for r in harness.recorded_recurses]
        assert all(t == "SELECT_TRIBUTE" for t in action_types)

    @patch('ygo_combo.enumeration.handlers.find_valid_tribute_combinations')
    def test_cancel_when_cancelable(self, mock_find_combos):
        """Handler should create cancel branch when cancelable=True."""
        mock_find_combos.return_value = [[0]]

        harness = HandlerHarness()
        msg_data = {
            "cards": [{"index": 0, "code": 111, "release_param": 1}],
            "min": 1,
            "max": 1,
            "cancelable": True,
        }

        harness._handle_select_tribute(None, [], msg_data)

        # Should have tribute + cancel
        assert len(harness.recorded_recurses) == 2
        action_types = [r[0].action_type for r in harness.recorded_recurses]
        assert "SELECT_TRIBUTE" in action_types
        assert "SELECT_TRIBUTE_CANCEL" in action_types

    @patch('ygo_combo.enumeration.handlers.find_valid_tribute_combinations')
    def test_no_cancel_when_not_cancelable(self, mock_find_combos):
        """Handler should not create cancel branch when cancelable=False."""
        mock_find_combos.return_value = [[0]]

        harness = HandlerHarness()
        msg_data = {
            "cards": [{"index": 0, "code": 111, "release_param": 1}],
            "min": 1,
            "max": 1,
            "cancelable": False,
        }

        harness._handle_select_tribute(None, [], msg_data)

        # Only tribute branch
        assert len(harness.recorded_recurses) == 1
        assert harness.recorded_recurses[0][0].action_type == "SELECT_TRIBUTE"


@patch('ygo_combo.enumeration.handlers.get_card_name', mock_get_card_name)
class TestHandleSelectTributeDeduplication:
    """Tests for _handle_select_tribute deduplication behavior."""

    @patch('ygo_combo.enumeration.handlers.find_valid_tribute_combinations')
    def test_dedupe_by_sorted_codes(self, mock_find_combos):
        """Same card codes should produce one branch (deduplication)."""
        # Two combos with same codes but different indices
        mock_find_combos.return_value = [[0, 2], [1, 3]]  # Both produce (111, 111)

        harness = HandlerHarness()
        msg_data = {
            "cards": [
                {"index": 0, "code": 111, "release_param": 1},
                {"index": 1, "code": 111, "release_param": 1},
                {"index": 2, "code": 111, "release_param": 1},
                {"index": 3, "code": 111, "release_param": 1},
            ],
            "min": 2,
            "max": 2,
            "cancelable": False,
        }

        harness._handle_select_tribute(None, [], msg_data)

        # Should dedupe to 1 branch (all same codes)
        assert len(harness.recorded_recurses) == 1
        assert harness.recorded_recurses[0][0].action_type == "SELECT_TRIBUTE"

    @patch('ygo_combo.enumeration.handlers.find_valid_tribute_combinations')
    def test_different_codes_different_branches(self, mock_find_combos):
        """Different card codes should produce separate branches."""
        mock_find_combos.return_value = [[0], [1]]  # Different codes

        harness = HandlerHarness()
        msg_data = {
            "cards": [
                {"index": 0, "code": 111, "release_param": 1},
                {"index": 1, "code": 222, "release_param": 1},
            ],
            "min": 1,
            "max": 1,
            "cancelable": False,
        }

        harness._handle_select_tribute(None, [], msg_data)

        # 2 unique code combos
        assert len(harness.recorded_recurses) == 2


@patch('ygo_combo.enumeration.handlers.get_card_name', mock_get_card_name)
class TestHandleSelectTributeFallback:
    """Tests for _handle_select_tribute fallback behavior."""

    @patch('ygo_combo.enumeration.handlers.find_valid_tribute_combinations')
    def test_fallback_when_no_valid_combos(self, mock_find_combos):
        """Handler should create fallback when no valid combos and not cancelable."""
        mock_find_combos.return_value = []  # No valid combos

        harness = HandlerHarness()
        msg_data = {
            "cards": [
                {"index": 0, "code": 111, "release_param": 1},
                {"index": 1, "code": 222, "release_param": 1},
            ],
            "min": 1,
            "max": 2,
            "cancelable": False,
        }

        harness._handle_select_tribute(None, [], msg_data)

        assert len(harness.recorded_recurses) == 1
        assert harness.recorded_recurses[0][0].action_type == "SELECT_TRIBUTE_FALLBACK"
        assert "Fallback" in harness.recorded_recurses[0][0].description

    @patch('ygo_combo.enumeration.handlers.find_valid_tribute_combinations')
    def test_no_fallback_when_cancelable(self, mock_find_combos):
        """Handler should not create fallback when cancelable (cancel option exists)."""
        mock_find_combos.return_value = []  # No valid combos

        harness = HandlerHarness()
        msg_data = {
            "cards": [{"index": 0, "code": 111, "release_param": 1}],
            "min": 1,
            "max": 1,
            "cancelable": True,
        }

        harness._handle_select_tribute(None, [], msg_data)

        # Should have cancel only, no fallback
        assert len(harness.recorded_recurses) == 1
        assert harness.recorded_recurses[0][0].action_type == "SELECT_TRIBUTE_CANCEL"
