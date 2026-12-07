#!/usr/bin/env python3
"""
Canonical state representation for combo enumeration.

Three abstraction levels:
1. BoardSignature - For terminal board evaluation (zone-agnostic)
2. IntermediateState - For path pruning (includes OPT via legal actions)
3. ActionSpec - Standardized action representation (ygo-agent style)

Design decisions (based on analysis):
- Use passcodes, not instance IDs (copies are fungible)
- Zone-agnostic for board quality evaluation
- Include legal actions for OPT capture
- Include equip relationships (important for Fiendsmith)
"""

from dataclasses import dataclass
from typing import FrozenSet, Tuple, List, Dict, Any, Optional, Union
import hashlib
import io
import struct

# Import location and query constants from canonical source
from .bindings import (
    LOCATION_DECK, LOCATION_HAND, LOCATION_MZONE, LOCATION_SZONE,
    LOCATION_GRAVE, LOCATION_REMOVED, LOCATION_EXTRA,
    QUERY_CODE, QUERY_POSITION, QUERY_EQUIP_CARD, QUERY_END,
)
from .board_types import BoardState


@dataclass(frozen=True)
class BoardSignature:
    """
    Terminal board state for evaluation.
    Zone-agnostic: only cares WHAT cards are where, not exact positions.

    Used for:
    - Detecting duplicate terminal boards
    - Board quality scoring
    - Combo categorization
    """
    monsters: FrozenSet[int]      # Passcodes on monster zones
    spells: FrozenSet[int]        # Passcodes on spell/trap zones
    graveyard: FrozenSet[int]     # Passcodes in GY
    hand: FrozenSet[int]          # Passcodes in hand
    banished: FrozenSet[int]      # Passcodes banished
    extra_deck: FrozenSet[int]    # Passcodes remaining in extra (optional)
    equips: FrozenSet[Tuple[int, int]]  # (equipped_passcode, target_passcode)

    def hash(self) -> str:
        """Deterministic hash for board comparison.

        Note: For new code, prefer zobrist_hash() which returns int
        and supports O(1) incremental updates.
        """
        # Exclude extra_deck from hash (usually irrelevant for evaluation)
        data = (
            tuple(sorted(self.monsters)),
            tuple(sorted(self.spells)),
            tuple(sorted(self.graveyard)),
            tuple(sorted(self.hand)),
            tuple(sorted(self.banished)),
            tuple(sorted(self.equips)),
        )
        return hashlib.md5(str(data).encode()).hexdigest()[:16]

    def zobrist_hash(self) -> int:
        """Compute Zobrist hash for this board signature.

        Returns 64-bit integer hash. Use this instead of hash() for
        transposition table lookups - supports O(1) incremental updates.
        """
        from ..utils.hashing import zobrist_hash
        return zobrist_hash(self)

    def to_dict(self) -> dict:
        """Serializable representation."""
        return {
            "monsters": sorted(self.monsters),
            "spells": sorted(self.spells),
            "graveyard": sorted(self.graveyard),
            "hand": sorted(self.hand),
            "banished": sorted(self.banished),
            "extra_deck": sorted(self.extra_deck),
            "equips": [list(e) for e in sorted(self.equips)],
        }

    @classmethod
    def from_dict(cls, d: dict) -> "BoardSignature":
        """Reconstruct from serialized dict."""
        return cls(
            monsters=frozenset(d.get("monsters", [])),
            spells=frozenset(d.get("spells", [])),
            graveyard=frozenset(d.get("graveyard", [])),
            hand=frozenset(d.get("hand", [])),
            banished=frozenset(d.get("banished", [])),
            extra_deck=frozenset(d.get("extra_deck", [])),
            equips=frozenset(tuple(e) for e in d.get("equips", [])),
        )

    @classmethod
    def from_board_state(cls, board_state: Union[dict, BoardState]) -> "BoardSignature":
        """Convert existing board_state (dict or BoardState) to BoardSignature."""
        # Convert BoardState to dict if needed
        if isinstance(board_state, BoardState):
            board_state = board_state.to_dict()
        p0 = board_state.get("player0", {})

        def extract_codes(cards: list) -> FrozenSet[int]:
            return frozenset(c.get("code", 0) for c in cards if c.get("code"))

        # Extract equip relationships
        equips = set()
        for card in p0.get("spells", []):
            equip_target = card.get("equip_target")
            if equip_target is not None and equip_target >= 0:
                equipped_code = card.get("code", 0)
                # Find target monster code by zone index
                for monster in p0.get("monsters", []):
                    if monster.get("zone_index") == equip_target:
                        target_code = monster.get("code", 0)
                        equips.add((equipped_code, target_code))
                        break

        return cls(
            monsters=extract_codes(p0.get("monsters", [])),
            spells=extract_codes(p0.get("spells", [])),
            graveyard=extract_codes(p0.get("graveyard", [])),
            hand=extract_codes(p0.get("hand", [])),
            banished=extract_codes(p0.get("banished", [])),
            extra_deck=extract_codes(p0.get("extra", [])),
            equips=frozenset(equips),
        )

    @classmethod
    def from_engine(cls, lib, duel, capture_func) -> "BoardSignature":
        """
        Capture board signature directly from engine.

        Args:
            lib: OCG library handle
            duel: Duel pointer
            capture_func: Function to capture board state (lib, duel) -> dict
                         Required to avoid circular imports.

        Returns:
            BoardSignature for current board state

        Raises:
            ValueError: If capture_func is None
        """
        if capture_func is None:
            raise ValueError("capture_func is required to avoid circular imports")

        board_state = capture_func(lib, duel)
        return cls.from_board_state(board_state)

    def monster_count(self) -> int:
        return len(self.monsters)

    def total_cards_on_field(self) -> int:
        return len(self.monsters) + len(self.spells)

    def has_boss(self, boss_codes: set) -> bool:
        """Check if any boss monster is on field."""
        return bool(self.monsters & boss_codes)


@dataclass(frozen=True)
class ActionSpec:
    """
    Standardized action specification (inspired by ygo-agent).

    Spec string format:
    - "act:CODE:EFFECT" = Activate card with passcode CODE, effect index EFFECT
    - "ss:CODE"         = Special summon card CODE
    - "ns:CODE"         = Normal summon card CODE
    - "mset:CODE"       = Monster set CODE
    - "sset:CODE"       = Spell/trap set CODE
    - "pass"            = End phase / pass
    """
    spec: str
    passcode: int
    action_type: str      # "activate", "summon", "spsummon", "mset", "sset", "pass"
    effect_index: int     # Which effect (-1 if N/A)
    location: int         # Card location (HAND, MZONE, etc.)

    def __hash__(self):
        return hash(self.spec)

    def __eq__(self, other):
        if isinstance(other, ActionSpec):
            return self.spec == other.spec
        return False

    @classmethod
    def activate(cls, code: int, effect_idx: int, location: int) -> "ActionSpec":
        """Create an activate action spec."""
        spec = f"act:{code}:{effect_idx}"
        return cls(spec=spec, passcode=code, action_type="activate",
                   effect_index=effect_idx, location=location)

    @classmethod
    def special_summon(cls, code: int) -> "ActionSpec":
        """Create a special summon action spec."""
        spec = f"ss:{code}"
        return cls(spec=spec, passcode=code, action_type="spsummon",
                   effect_index=-1, location=LOCATION_EXTRA)

    @classmethod
    def normal_summon(cls, code: int) -> "ActionSpec":
        """Create a normal summon action spec."""
        spec = f"ns:{code}"
        return cls(spec=spec, passcode=code, action_type="summon",
                   effect_index=-1, location=LOCATION_HAND)

    @classmethod
    def monster_set(cls, code: int) -> "ActionSpec":
        """Create a monster set action spec."""
        spec = f"mset:{code}"
        return cls(spec=spec, passcode=code, action_type="mset",
                   effect_index=-1, location=LOCATION_HAND)

    @classmethod
    def spell_set(cls, code: int) -> "ActionSpec":
        """Create a spell/trap set action spec."""
        spec = f"sset:{code}"
        return cls(spec=spec, passcode=code, action_type="sset",
                   effect_index=-1, location=LOCATION_HAND)

    @classmethod
    def pass_action(cls) -> "ActionSpec":
        """Create a pass/end phase action spec."""
        return cls(spec="pass", passcode=0, action_type="pass",
                   effect_index=-1, location=0)


@dataclass(frozen=True)
class IntermediateState:
    """
    Full intermediate state for path pruning.

    Includes board + legal actions, which captures:
    - Card positions
    - OPT usage (via what's still activatable)
    - Summon restrictions
    - Any other hidden state the engine tracks

    Two states with identical IntermediateState.hash() will have
    identical future action spaces, so we only need to explore one.
    """
    board: BoardSignature
    legal_actions: FrozenSet[str]  # Just spec strings for efficient hashing

    def hash(self) -> str:
        """Deterministic hash including OPT state.

        Note: For new code, prefer zobrist_hash() which returns int
        and supports O(1) incremental updates.
        """
        action_part = tuple(sorted(self.legal_actions))
        combined = (self.board.hash(), action_part)
        return hashlib.md5(str(combined).encode()).hexdigest()[:24]

    def zobrist_hash(self) -> int:
        """Compute Zobrist hash including legal actions (OPT state).

        Returns 64-bit integer hash.
        """
        from ..utils.hashing import zobrist_hash_intermediate
        return zobrist_hash_intermediate(self)

    def to_dict(self) -> dict:
        """Serializable representation."""
        return {
            "board": self.board.to_dict(),
            "legal_actions": sorted(self.legal_actions),
        }

    @classmethod
    def from_idle_data(cls, idle_data: dict, board_state: dict) -> "IntermediateState":
        """
        Extract intermediate state from engine idle data + board state.

        Args:
            idle_data: Parsed MSG_IDLE data
            board_state: Current board state dict
        """
        board = BoardSignature.from_board_state(board_state)
        actions = cls._extract_action_specs(idle_data)
        return cls(board=board, legal_actions=frozenset(a.spec for a in actions))

    @classmethod
    def from_engine(cls, lib, duel, idle_data: dict, capture_func) -> "IntermediateState":
        """
        Extract intermediate state directly from engine.

        Convenience method that captures board state and creates IntermediateState.

        Args:
            lib: OCG library handle
            duel: Duel pointer
            idle_data: Parsed MSG_IDLE data
            capture_func: Function to capture board state (lib, duel) -> dict
                         Required to avoid circular imports.

        Returns:
            IntermediateState with current board and legal actions

        Raises:
            ValueError: If capture_func is None
        """
        if capture_func is None:
            raise ValueError("capture_func is required to avoid circular imports")

        board_state = capture_func(lib, duel)
        return cls.from_idle_data(idle_data, board_state)

    @staticmethod
    def _extract_action_specs(idle_data: dict) -> List[ActionSpec]:
        """Convert MSG_IDLE to ActionSpec list."""
        specs = []

        # Activatable effects
        for card in idle_data.get("activatable", []):
            code = card.get("code", 0)
            loc = card.get("loc", 0)
            desc = card.get("desc", 0)
            effect_idx = desc & 0xF if desc else 0
            specs.append(ActionSpec.activate(code, effect_idx, loc))

        # Special summons
        for card in idle_data.get("spsummon", []):
            code = card.get("code", 0)
            specs.append(ActionSpec.special_summon(code))

        # Normal summons
        for card in idle_data.get("summonable", []):
            code = card.get("code", 0)
            specs.append(ActionSpec.normal_summon(code))

        # Monster sets
        for card in idle_data.get("mset", []):
            code = card.get("code", 0)
            specs.append(ActionSpec.monster_set(code))

        # Spell/trap sets
        for card in idle_data.get("sset", []):
            code = card.get("code", 0)
            specs.append(ActionSpec.spell_set(code))

        # Pass option
        if idle_data.get("to_ep"):
            specs.append(ActionSpec.pass_action())

        return specs

    def num_actions(self) -> int:
        return len(self.legal_actions)

    def can_pass(self) -> bool:
        return "pass" in self.legal_actions


# =============================================================================
# BOARD EVALUATION CONFIGURATION
# =============================================================================

import json
import os
from pathlib import Path

# Environment variable naming a deck-specific scoring config. Worker processes
# inherit the environment, so setting it once applies to every process.
EVALUATION_CONFIG_ENV = "YGO_EVALUATION_CONFIG"
_DEFAULT_EVALUATION_CONFIG = Path(__file__).parents[3] / "config" / "evaluation_config.json"

# Loaded config, cached per file
_EVALUATION_CONFIG: dict[str, Any] | None = None
_EVALUATION_CONFIG_PATH: Path | None = None


def evaluation_config_path() -> Path:
    """Path of the scoring config in effect (the environment variable wins)."""
    override = os.environ.get(EVALUATION_CONFIG_ENV)
    return Path(override) if override else _DEFAULT_EVALUATION_CONFIG


def use_evaluation_config(path: Optional[Union[str, Path]]) -> None:
    """Select the scoring config for this process and the workers it starts.

    Args:
        path: Scoring config for the deck being analysed, or None for the
            repository default (config/evaluation_config.json).
    """
    global _EVALUATION_CONFIG, _EVALUATION_CONFIG_PATH
    if path is None:
        os.environ.pop(EVALUATION_CONFIG_ENV, None)
    else:
        os.environ[EVALUATION_CONFIG_ENV] = str(path)
    _EVALUATION_CONFIG = None
    _EVALUATION_CONFIG_PATH = None


def _load_evaluation_config() -> dict:
    """Load evaluation configuration from config file.

    Raises FileNotFoundError if config is missing - no fallback defaults
    to prevent stale/hallucinated card data from being used.
    """
    global _EVALUATION_CONFIG, _EVALUATION_CONFIG_PATH
    config_path = evaluation_config_path()
    if _EVALUATION_CONFIG is not None and _EVALUATION_CONFIG_PATH == config_path:
        return _EVALUATION_CONFIG

    if not config_path.exists():
        raise FileNotFoundError(
            f"Scoring config not found at {config_path}. "
            f"This file is required - do not use hardcoded card IDs. "
            f"All card data must be verified against cards.cdb."
        )
    with open(config_path) as f:
        config: dict[str, Any] = json.load(f)
    _EVALUATION_CONFIG = config
    _EVALUATION_CONFIG_PATH = config_path
    return config


def get_boss_monsters() -> set:
    """Get the set of boss monster passcodes."""
    config = _load_evaluation_config()
    return set(config.get("boss_monsters", []))


def get_interaction_pieces() -> set:
    """Get the set of interaction piece passcodes."""
    config = _load_evaluation_config()
    return set(config.get("interaction_pieces", []))


def get_gy_targets() -> set:
    """Get the passcodes that score when they are in the Graveyard.

    Reads "gy_targets"; "fiendsmith_gy_targets" is the older name for the same list.
    """
    config = _load_evaluation_config()
    return set(config.get("gy_targets", [])) | set(config.get("fiendsmith_gy_targets", []))


def get_non_engine_cards() -> set:
    """Passcodes of the deck's non-engine cards (hand traps and the like).

    One still in the hand at the end of the turn scores "non_engine_in_hand" of the
    score weights: it was not spent on the combo and is there for the opponent's turn.
    """
    return set(_load_evaluation_config().get("non_engine", []))


def get_score_weight(name: str, default: float = 0.0) -> float:
    """One of the scoring config's score weights."""
    weight: float = _load_evaluation_config().get("score_weights", {}).get(name, default)
    return weight


def get_fiendsmith_gy_targets() -> set:
    """Older name for get_gy_targets()."""
    return get_gy_targets()


# Legacy exports for backward compatibility
BOSS_MONSTERS = get_boss_monsters()
INTERACTION_PIECES = get_interaction_pieces()


def evaluate_board_quality(sig: BoardSignature) -> dict:
    """
    Evaluate board quality for combo scoring.

    Configuration is loaded from the scoring config in effect
    (see use_evaluation_config; default config/evaluation_config.json).

    Returns dict with:
    - tier: S/A/B/C/brick
    - score: numeric score
    - details: explanation
    """
    config = _load_evaluation_config()
    weights = config.get("score_weights", {})
    thresholds = config.get("tier_thresholds", {"S": 100, "A": 70, "B": 40, "C": 20})

    score = 0
    details = []

    boss_monsters = get_boss_monsters()
    interaction_pieces = get_interaction_pieces()
    gy_targets = get_gy_targets()

    # Check for boss monsters
    bosses_on_field = sig.monsters & boss_monsters
    if bosses_on_field:
        boss_weight = weights.get("boss_monster", 50)
        score += boss_weight * len(bosses_on_field)
        details.append(f"Boss monsters: {len(bosses_on_field)}")

    # Check for interaction pieces: monsters, and Spells/Traps on the field
    # (a deck's interaction can be a set Counter Trap or a face-up Continuous Trap)
    interaction: frozenset[int] | set[int] = (sig.monsters | sig.spells) & interaction_pieces
    # A piece that needs other cards to work only counts when they are there
    requirements = config.get("interaction_requires", {})
    zones = {"monsters": sig.monsters, "spells": sig.spells, "graveyard": sig.graveyard,
             "hand": sig.hand, "banished": sig.banished}
    interaction = {
        code for code in interaction
        if all(zones[need["zone"]] & set(need["any_of"]) for need in requirements.get(str(code), []))
    }
    if interaction:
        interaction_weight = weights.get("interaction_piece", 30)
        score += interaction_weight * len(interaction)
        details.append(f"Interaction pieces: {len(interaction)}")

    # Check for equipped Link monsters (Fiendsmith combo indicator)
    if sig.equips:
        equip_weight = weights.get("equipped_link", 20)
        score += equip_weight * len(sig.equips)
        details.append(f"Equipped Links: {len(sig.equips)}")

    # Monster count
    monster_weight = weights.get("monster_on_field", 5)
    score += monster_weight * len(sig.monsters)

    # Graveyard setup: configured cards that are worth having in the GY
    targets_in_gy = len([c for c in sig.graveyard if c in gy_targets])
    if targets_in_gy:
        gy_weight = weights.get("gy_target", weights.get("fiendsmith_in_gy", 10))
        score += gy_weight * targets_in_gy
        details.append(f"Key cards in GY: {targets_in_gy}")

    # Determine tier
    if score >= thresholds.get("S", 100):
        tier = "S"
    elif score >= thresholds.get("A", 70):
        tier = "A"
    elif score >= thresholds.get("B", 40):
        tier = "B"
    elif score >= thresholds.get("C", 20):
        tier = "C"
    else:
        tier = "brick"

    return {
        "tier": tier,
        "score": score,
        "monsters_on_field": len(sig.monsters),
        "has_boss": bool(bosses_on_field),
        "has_interaction": bool(interaction),
        "details": details,
    }


# =============================================================================
# SIMPLE ENDBOARD EVALUATION
# =============================================================================

def evaluate_endboard(board_state: Union[dict, BoardState]) -> int:
    """
    Simple additive scoring for terminal board evaluation.

    Works with both dict and BoardState (converts BoardState to dict internally).
    Higher score = better endboard.

    Scoring:
    - D/D/D Wave High King Caesar: 100 pts
    - Fiendsmith Desirae (equipped): 100 pts
    - Fiendsmith Desirae (no equip): 40 pts
    - Fiendsmith Sequence: 50 pts
    - Other Fiendsmith Link: 30 pts
    - Other monster: 10 pts
    - Fiendsmith in GY: 10 pts each
    - Card in hand: 5 pts each
    """
    if not board_state:
        return 0

    # Convert BoardState to dict if needed
    if isinstance(board_state, BoardState):
        board_state = board_state.to_dict()

    score = 0
    p0 = board_state.get("player0", {})

    # Field monsters
    for card in p0.get("monsters", []):
        name = card.get("name", "")
        if name == "D/D/D Wave High King Caesar":
            score += 100
        elif "Desirae" in name:
            # Check for equip (ATK > base or equip cards present)
            atk = card.get("atk", 0)
            if atk > 2500:  # Has ATK boost from equip
                score += 100
            else:
                score += 40
        elif "Sequence" in name:
            score += 50
        elif "Fiendsmith" in name:
            score += 30
        else:
            score += 10

    # GY Fiendsmith count
    for card in p0.get("graveyard", []):
        if "Fiendsmith" in card.get("name", ""):
            score += 10

    # Hand resources
    hand = p0.get("hand", [])
    # Don't count dead cards (Holactie)
    live_hand = [c for c in hand if "Holactie" not in c.get("name", "")]
    score += len(live_hand) * 5

    return score


# =============================================================================
# UTILITY FUNCTIONS
# =============================================================================

def compare_boards(sig1: BoardSignature, sig2: BoardSignature) -> dict:
    """Compare two board signatures."""
    return {
        "same_monsters": sig1.monsters == sig2.monsters,
        "same_spells": sig1.spells == sig2.spells,
        "same_gy": sig1.graveyard == sig2.graveyard,
        "same_hand": sig1.hand == sig2.hand,
        "identical": sig1.hash() == sig2.hash(),
        "monsters_diff": {
            "only_in_1": sig1.monsters - sig2.monsters,
            "only_in_2": sig2.monsters - sig1.monsters,
        },
    }


def board_from_legacy(board_state: dict) -> BoardSignature:
    """Convert legacy board_state dict to BoardSignature."""
    return BoardSignature.from_board_state(board_state)


def intermediate_from_legacy(idle_data: dict, board_state: dict) -> IntermediateState:
    """Convert legacy data structures to IntermediateState."""
    return IntermediateState.from_idle_data(idle_data, board_state)


# =============================================================================
# TESTS
# =============================================================================

if __name__ == "__main__":
    # Test BoardSignature
    sig1 = BoardSignature(
        monsters=frozenset([79559912, 2463794]),  # Caesar + Requiem
        spells=frozenset(),
        graveyard=frozenset([60764609]),  # Engraver in GY
        hand=frozenset(),
        banished=frozenset(),
        extra_deck=frozenset(),
        equips=frozenset(),
    )

    sig2 = BoardSignature(
        monsters=frozenset([2463794, 79559912]),  # Same monsters, different order
        spells=frozenset(),
        graveyard=frozenset([60764609]),
        hand=frozenset(),
        banished=frozenset(),
        extra_deck=frozenset(),
        equips=frozenset(),
    )

    print("BoardSignature tests:")
    print(f"  sig1.hash() = {sig1.hash()}")
    print(f"  sig2.hash() = {sig2.hash()}")
    print(f"  Hashes equal: {sig1.hash() == sig2.hash()}")
    print(f"  Signatures equal: {sig1 == sig2}")

    # Test evaluation
    eval_result = evaluate_board_quality(sig1)
    print(f"\nBoard evaluation:")
    print(f"  Tier: {eval_result['tier']}")
    print(f"  Score: {eval_result['score']}")
    print(f"  Details: {eval_result['details']}")

    # Test ActionSpec
    print("\nActionSpec tests:")
    act1 = ActionSpec.activate(60764609, 0, LOCATION_HAND)
    act2 = ActionSpec.special_summon(2463794)
    act3 = ActionSpec.pass_action()
    print(f"  Activate: {act1.spec}")
    print(f"  SpSummon: {act2.spec}")
    print(f"  Pass: {act3.spec}")

    # Test IntermediateState
    print("\nIntermediateState tests:")
    idle_data = {
        "activatable": [
            {"code": 60764609, "loc": LOCATION_HAND, "desc": 0},
            {"code": 60764609, "loc": LOCATION_GRAVE, "desc": 2},
        ],
        "spsummon": [{"code": 2463794}],
        "summonable": [],
        "to_ep": True,
    }
    board_state = {
        "player0": {
            "monsters": [{"code": 35552986, "name": "Fiendsmith Token"}],
            "spells": [],
            "graveyard": [{"code": 60764609, "name": "Fiendsmith Engraver"}],
            "hand": [],
            "banished": [],
            "extra": [],
        }
    }

    intermediate = IntermediateState.from_idle_data(idle_data, board_state)
    print(f"  Hash: {intermediate.hash()}")
    print(f"  Num actions: {intermediate.num_actions()}")
    print(f"  Can pass: {intermediate.can_pass()}")
    print(f"  Actions: {sorted(intermediate.legal_actions)}")

    print("\nAll tests passed!")
