"""Find a hand's best line by learning what to do, instead of trying every branch.

Exhaustive enumeration cannot reach long lines: a 70-action combo sits behind far
more branches than can be visited. This module plays whole lines, one after the
other, on a live duel, choosing each action at random according to a policy, and
shifts the policy towards the best line found so far (Nested Rollout Policy
Adaptation; Rosin, IJCAI 2011). The options at each prompt are the enumerator's own
branches, so a line found here is one the enumerator could also have reached.

The policy is a table of weights, keyed by what the choice is and what it is for
(see LinePlayer.key). It carries over between hands of the same deck, so what was
learned on one hand speeds up the next.

Opponent hand traps can be included: the opponent holds the cards and uses each at a
chosen opportunity (LinePlayer.play, interrupt_at). Which opportunity is one of two
opponents. PolicySearch.first_chances is an opponent who cannot see our hand and uses
each card at the first good chance it gets (first_chance.py). PolicySearch.worst_interruption
is one who sees everything: it plays the best line, lets the opponent use a card at each
point where the engine offers it and at each target it could pick, searches for the best
continuation from each, and keeps the point that leaves us worst off. Once the opponent has activated a card, our own chances to respond to it
(an Ash Blossom of ours against their Mulcharmy, a negate against their target) are
decisions of the line like any other, and a card name the engine asks us to declare
(Mind Scan) is chosen from the hand traps the opponent still holds.
"""

import json
import logging
import math
import random
import struct
from dataclasses import dataclass, field
from pathlib import Path
from typing import TYPE_CHECKING, Any, Dict, List, Optional, Sequence, Set, Tuple, Union

from ..combo_enumeration import (
    DECLARATION_MESSAGES, INFORMATIONAL_MESSAGES, EnumerationEngine,
)
from ..engine.bindings import (
    MSG_ANNOUNCE_CARD, MSG_CHAIN_END, MSG_CHAINING, MSG_DRAW, MSG_NEW_TURN, MSG_RETRY, MSG_SELECT_CARD,
    MSG_SELECT_CHAIN,
)
from ..engine.board_capture import capture_board_state
from ..engine.board_types import BoardState
from ..engine.duel_factory import create_duel
from ..engine.interface import get_card_name
from ..engine.state import (
    BoardSignature, evaluate_board_quality, get_non_engine_cards, get_score_weight,
)
from ..enumeration import build_chain_response
from ..enumeration.handlers import automatic_chain_response, is_trigger_choice
from ..types import Action

if TYPE_CHECKING:
    from .first_chance import FirstChance

logger = logging.getLogger(__name__)

PolicyKey = Tuple[Any, ...]
# The hand traps the opponent uses in a line: (offer index, which of their options) for each
Plan = Tuple[Tuple[int, int], ...]
OPPONENT_STARTING_HAND = 5      # filler cards the opponent draws before the turn (duel_factory)
# In a plan, in place of an option number: the opponent targets the card whose effect their
# hand trap answers (their first option if that card is not one of them)
ANSWERED = -1

# Actions taken from an open game state. Everything else answers a prompt that a
# card effect or a summon raised.
IDLE_ACTIONS = {"ACTIVATE", "SPSUMMON", "SUMMON", "SSET", "PASS"}
# Actions that start something; later prompts are keyed by the card that started them
SOURCE_ACTIONS = {"ACTIVATE", "SPSUMMON", "SUMMON", "CHAIN"}

# Starting weights by action type, before anything is learned. A combo line mostly
# wants to keep doing things, so stopping and declining start out unlikely.
PRIOR_WEIGHTS = {
    "PASS": -4.0,
    "CHAIN_DECLINE": -2.0,
    "SELECT_TRIBUTE_CANCEL": -2.0,
}
PRIOR_NO = -1.0                 # answering "No" to a yes/no question
MAX_OCCURRENCE = 3              # "the 4th and later time this choice comes up" share a key
INVALID_SCORE = -1.0
WAYPOINT_SCORE = 1000.0         # per waypoint reached; outweighs any board
WAYPOINT_BIAS = 5.0             # extra weight for the option that is the next waypoint
LATER_WAYPOINT_BIAS = 2.0       # ... and for one that is a waypoint further down the line
LENGTH_PENALTY = 0.01           # per action; breaks ties towards the shorter line
MAX_REMEMBERED_POINTS = 400_000  # decision points one LinePlayer keeps (see LinePlayer.memory)


@dataclass
class Step:
    """One decision in a line: what was chosen and what the other options were."""
    action: Action
    key: PolicyKey
    legal_keys: Tuple[PolicyKey, ...]


@dataclass
class _Point:
    """A decision point some line of a hand has reached: the choices open there, and
    for each choice already taken, the point it led to or the Line that ended there."""
    options: List[Action]
    keys: Tuple[PolicyKey, ...]
    children: Dict[int, Any] = field(default_factory=dict)


@dataclass
class Interruption:
    """A point at which the engine offered the opponent one of their hand traps."""
    index: int                  # 0 for the first offer in the line, 1 for the next, ...
    step: int                   # number of our decisions made before the offer
    code: int                   # passcode of the card whose effect it would respond to
    card: int = 0               # passcode of the hand trap offered
    choice: int = 0             # which of the opponent's options (targets) they took
    choices: int = 1            # how many options they had
    window: int = 0             # which of the opponent's chances to respond this was, counted from 0
    chained: bool = False       # a Chain was open: the offer answers an activation, of card `code`
    by: int = -1                # who activated that card (0: us, 1: the opponent), -1 with no Chain open
    location: int = 0           # where that card was when it activated (LOCATION_*)
    target: int = 0             # passcode of the option the opponent took, once they have picked one

    @property
    def name(self) -> str:
        return get_card_name(self.code)

    @property
    def card_name(self) -> str:
        return get_card_name(self.card)


def as_plan(interrupt_at: Union[None, int, Sequence[Tuple[int, int]]]) -> Plan:
    """interrupt_at as a plan: nothing, one offer index, or (offer index, option) pairs."""
    if interrupt_at is None:
        return ()
    if isinstance(interrupt_at, int):
        return ((interrupt_at, 0),)
    return tuple((int(offer), int(choice)) for offer, choice in interrupt_at)


@dataclass
class Line:
    """A line played to its end, with the board it reached."""
    steps: List[Step]
    reason: str                 # PASS, or why the line could not be finished
    board: Optional[BoardState] = None
    evaluation: Dict[str, Any] = field(default_factory=dict)
    offers: List[Interruption] = field(default_factory=list)
    interrupted: Optional[Interruption] = None      # the last hand trap used, if any
    interruptions: List[Interruption] = field(default_factory=list)     # every hand trap used, in order
    cards_out: int = 0          # cards in hand, on the field, in the GY or banished at the end
    opponent_draws: int = 0     # cards the opponent drew during the turn (Mulcharmy)

    @property
    def valid(self) -> bool:
        return self.reason == "PASS" and self.board is not None

    @property
    def board_score(self) -> float:
        """The end board's score, or INVALID_SCORE for a line that did not finish."""
        return float(self.evaluation.get("score", 0.0)) if self.valid else INVALID_SCORE

    @property
    def score(self) -> float:
        """What the search maximises: the board score, less a little for length."""
        if not self.valid:
            return INVALID_SCORE
        return self.board_score - LENGTH_PENALTY * len(self.steps)

    @property
    def is_brick(self) -> bool:
        """No boss monster and no interaction on the end board."""
        return not (self.evaluation.get("has_boss") or self.evaluation.get("has_interaction"))

    def descriptions(self) -> List[str]:
        return [step.action.description for step in self.steps]

    def plays(self) -> List[str]:
        """The line without zone and position prompts."""
        skip = {"SELECT_PLACE", "SELECT_POSITION"}
        return [s.action.description for s in self.steps if s.action.action_type not in skip]

    def save_steps(self, path: Path, count: Optional[int] = None) -> None:
        """Write the line's first `count` actions (default: all) so it can be replayed."""
        steps = self.steps if count is None else self.steps[:count]
        Path(path).write_text(json.dumps([step.action.to_dict() for step in steps], indent=1))

    def end_board(self) -> Dict[str, List[str]]:
        if self.board is None:
            return {}
        p0 = self.board.player0
        return {zone: sorted(card.name for card in getattr(p0, zone))
                for zone in ("monsters", "spells", "hand", "graveyard", "banished")}


def waypoints_reached(waypoints: Sequence[str], descriptions: Sequence[str]) -> int:
    """How many waypoints a line passes, in order, before it misses one.

    A waypoint is a piece of text; a line passes it at the first later action whose
    description contains it. Counting stops at the first waypoint the line never
    passes, so the count is also the index of the waypoint the line is stuck on.

    Args:
        waypoints: Texts such as "Normal Summon Funny Dark Rabbit" or "Select Comic Cat".
        descriptions: The descriptions of the line's actions, in order.
    """
    reached = 0
    for description in descriptions:
        if reached == len(waypoints):
            break
        if waypoints[reached] in description:
            reached += 1
    return reached


def load_steps(path: Path) -> List[Step]:
    """Read actions written by Line.save_steps, to pass to LinePlayer.play as forced."""
    steps = []
    for entry in json.loads(Path(path).read_text()):
        entry = dict(entry, response_bytes=bytes.fromhex(entry["response_bytes"]))
        steps.append(Step(action=Action(**entry), key=(), legal_keys=()))
    return steps


class Policy:
    """Weights for choices; a choice never seen before has its type's prior weight."""

    def __init__(self, weights: Optional[Dict[PolicyKey, float]] = None):
        self.weights: Dict[PolicyKey, float] = dict(weights or {})

    def copy(self) -> "Policy":
        return Policy(self.weights)

    def weight(self, key: PolicyKey) -> float:
        found = self.weights.get(key)
        if found is not None:
            return found
        action_type, description = key[-2], key[-1]
        if action_type == "YES_NO" and description.endswith("No"):
            return PRIOR_NO
        return PRIOR_WEIGHTS.get(action_type, 0.0)

    def probabilities(self, keys: Sequence[PolicyKey],
                      bias: Optional[Sequence[float]] = None) -> List[float]:
        weights = [self.weight(key) for key in keys]
        if bias:
            weights = [w + b for w, b in zip(weights, bias)]
        top = max(weights)
        exps = [math.exp(w - top) for w in weights]
        total = sum(exps)
        return [e / total for e in exps]

    def adapted(self, line: Line, alpha: float, skip: int = 0) -> "Policy":
        """A copy shifted towards the choices of this line.

        Args:
            line: The line to imitate.
            alpha: Step size.
            skip: Leading steps to leave alone (a forced prefix).
        """
        new = self.copy()
        for step in line.steps[skip:]:
            if len(step.legal_keys) < 2:
                continue
            for key, probability in zip(step.legal_keys, self.probabilities(step.legal_keys)):
                new.weights[key] = new.weight(key) - alpha * probability
            new.weights[step.key] = new.weight(step.key) + alpha
        return new

    def save(self, path: Path) -> None:
        rows = [{"key": list(key), "weight": weight} for key, weight in sorted(
            self.weights.items(), key=lambda item: repr(item[0]))]
        Path(path).write_text(json.dumps(rows, indent=1))

    @classmethod
    def load(cls, path: Path) -> "Policy":
        rows = json.loads(Path(path).read_text())
        return cls({tuple(row["key"]): row["weight"] for row in rows})


class LinePlayer(EnumerationEngine):
    """Plays one line at a time on a live duel.

    The options at each prompt come from the enumerator's handlers: they are
    collected here instead of being explored one by one.

    A duel is decided by its actions: the same choices always lead to the same
    prompts and the same board. So the player remembers every decision point it has
    reached and the choices open there (self.memory), and follows a line through
    what it remembers without the engine. Only a line that goes somewhere new
    starts a duel, and a line played before costs nothing. A search repeats most
    of its lines once its policy has settled, so this is most of its work. The
    lines played and the random numbers used are exactly the same either way.

    Args:
        lib: CFFI library handle.
        main_deck: Main deck passcodes left after dealing the hand, one per copy.
        extra_deck: Extra deck passcodes.
        hand: The five-card starting hand.
        hand_trap: Passcodes of the hand traps the opponent holds (one passcode for a
            single card), or None. Each can be used once.
        remember: Keep the memory described above (False: every line starts a duel).
    """

    def __init__(self, lib, main_deck: List[int], extra_deck: List[int], hand: Sequence[int],
                 hand_trap: Union[None, int, Sequence[int]] = None, remember: bool = True):
        super().__init__(lib, main_deck, extra_deck, verbose=False, dedupe_boards=False,
                         dedupe_intermediate=False, pad_main_deck=False)
        self._starting_hand = list(hand)
        self.hand_traps: List[int] = ([] if hand_trap is None else [hand_trap] if isinstance(hand_trap, int)
                                      else list(hand_trap))
        self._collected: List[Action] = []
        self.lines_played = 0       # lines asked for
        self.duels_played = 0       # of those, the ones that needed the engine
        self.remember = remember
        # (plan, max_steps) -> first decision point, or the Line if there is none
        self.memory: Dict[Tuple[Plan, int], Any] = {}
        self._points = 0
        self._points_of: Dict[Tuple[Plan, int], int] = {}      # decision points remembered under each key

    def forget(self, interrupt_at: Union[None, int, Sequence[Tuple[int, int]]], max_steps: int = 400) -> None:
        """Drop what is remembered of the lines played under one plan.

        A search that has given its answer for a plan never plays under it again, and
        the decision points it remembered count towards MAX_REMEMBERED_POINTS, after
        which nothing new is remembered. Forgetting changes no line played later.
        """
        key = (as_plan(interrupt_at), max_steps)
        self.memory.pop(key, None)
        self._points -= self._points_of.pop(key, 0)

    def declarations(self, used: Sequence[int]) -> List[Action]:
        """The card names worth declaring: each hand trap the opponent still holds.

        Mind Scan keeps the opponent's hand revealed, so the player knows them. With
        nothing left to name there is no option, and the line is dropped as before.
        """
        left = list(self.hand_traps)
        for code in used:
            if code in left:
                left.remove(code)
        return [Action(action_type="DECLARE", message_type=MSG_ANNOUNCE_CARD, response_value=code,
                       response_bytes=struct.pack("<I", code), description=f"Declare {get_card_name(code)}",
                       card_code=code, card_name=get_card_name(code))
                for code in dict.fromkeys(left)]

    # The handlers call these once per option
    def _recurse(self, action_history: List[Action]) -> None:
        self._collected.append(action_history[-1])

    def _record_terminal(self, action_history: List[Action], reason: str) -> None:
        self._collected.append(action_history[-1])

    def options(self, duel, history: List[Action], msg_type: int, msg_data) -> List[Action]:
        """The enumerator's branches at this prompt."""
        self._collected = []
        self._branch(duel, history, msg_type, msg_data)
        return self._collected

    @staticmethod
    def key(action: Action, history: Sequence[Action], counts: Dict[Tuple, int]) -> PolicyKey:
        """What a choice is, for the policy.

        An action from an open game state is keyed by itself. An answer to a prompt
        is keyed by the card that raised it (the last card activated or summoned),
        by how many times that card has asked this kind of question so far in the
        line, and by the answer, so that "the first card Toon World searches" and
        "the second" can be learned separately.
        """
        if action.action_type in IDLE_ACTIONS:
            return ("idle", action.action_type, action.description)
        source = next((a.card_code for a in reversed(history)
                       if a.action_type in SOURCE_ACTIONS and a.card_code), 0)
        occurrence = min(counts.get((source, action.message_type), 0), MAX_OCCURRENCE)
        return (source, action.message_type, occurrence, action.action_type, action.description)

    def play(self, policy: Policy, rng: random.Random, forced: Sequence[Step] = (),
             interrupt_at: Union[None, int, Sequence[Tuple[int, int]]] = None, max_steps: int = 400,
             waypoints: Sequence[str] = (), then_pass: bool = False) -> Line:
        """Play one line to its end.

        Args:
            policy: Weights to choose by.
            rng: Source of randomness.
            forced: Steps to repeat exactly before the policy takes over.
            interrupt_at: The offer at which the opponent uses a hand trap (None:
                never), or for several hand traps or a choice of target, a plan:
                (offer index, which of the opponent's options) for each one used.
            max_steps: Lines longer than this are abandoned.
            waypoints: Plays of a known line, in order. The option that is the
                next waypoint is made much more likely (not certain: the same
                text can also turn up where the known line does not mean it), and
                an option that is a later waypoint somewhat more likely, which
                gets a hand that starts elsewhere onto the line (searching the
                card the line opens with, for example).
            then_pass: End the turn as soon as the forced steps are done, instead
                of letting the policy continue.

        Returns:
            The line, with its end board if it reached one. The board is taken
            when the opponent's turn begins, so effects that last "until the End
            Phase" or happen in it are over.
        """
        self.lines_played += 1
        steps: List[Step] = []
        history: List[Action] = []
        counts: Dict[Tuple, int] = {}
        offers: List[Interruption] = []
        interruptions: List[Interruption] = []
        plan = as_plan(interrupt_at)
        planned = dict(plan)
        choosing: Optional[Interruption] = None     # the hand trap whose target is still to be picked
        answering = False           # the opponent's hand trap is on the Chain: our responses are decisions
        opponent_drawn = 0
        windows = 0                 # chances to respond the opponent has had
        last_activated = 0
        link: Optional[Dict[str, int]] = None       # the last activation on the open Chain, if one is open
        passed = False              # the turn has been ended; playing out the End Phase
        memory_key = (plan, max_steps)
        path: List[int] = []        # index of the option chosen at each decision so far
        parent: Optional[_Point] = None     # the decision point path[-1] was chosen at

        def choose(options: List[Action], keys: Tuple[PolicyKey, ...]) -> int:
            """The option to take at the next decision: forced, a pass, or the policy's."""
            nonlocal forced
            chosen = None
            if len(steps) < len(forced):
                wanted = forced[len(steps)].action
                chosen = next((i for i, a in enumerate(options)
                               if a.response_bytes == wanted.response_bytes
                               and a.description == wanted.description), None)
                if chosen is None:
                    forced = forced[:len(steps)]    # the game has diverged
            if chosen is None and then_pass and len(steps) >= len(forced):
                chosen = next((i for i, a in enumerate(options)
                               if a.action_type == "PASS"), None)
            if chosen is None:
                bias = None
                reached = waypoints_reached(waypoints, [s.action.description for s in steps])
                if reached < len(waypoints):
                    later = waypoints[reached + 1:]
                    bias = [WAYPOINT_BIAS if waypoints[reached] in a.description
                            else LATER_WAYPOINT_BIAS if any(w in a.description for w in later)
                            else 0.0 for a in options]
                chosen = rng.choices(range(len(options)), policy.probabilities(keys, bias))[0]
            return chosen

        def take(point: _Point, chosen: int) -> None:
            """Record the choice in the line."""
            nonlocal parent
            action = point.options[chosen]
            if action.action_type not in IDLE_ACTIONS:
                count_key = (point.keys[chosen][0], action.message_type)
                counts[count_key] = counts.get(count_key, 0) + 1
            steps.append(Step(action, point.keys[chosen], point.keys))
            history.append(action)
            path.append(chosen)
            parent = point

        def learn(item: Any) -> None:
            """Remember what the last choice led to: a decision point or the line's end."""
            if not self.remember:
                return
            if isinstance(item, _Point):
                if self._points >= MAX_REMEMBERED_POINTS:
                    return
                self._points += 1
                self._points_of[memory_key] = self._points_of.get(memory_key, 0) + 1
            if parent is None:
                self.memory[memory_key] = item
            else:
                parent.children[path[-1]] = item

        # As far as the line stays on what has been played before, no engine is needed
        known = self.memory.get(memory_key) if self.remember else None
        while isinstance(known, _Point):
            point = known
            chosen = choose(point.options, point.keys)
            take(point, chosen)
            known = point.children.get(chosen)
        if isinstance(known, Line):
            return known            # this exact line has been played to its end before

        def finish(reason: str, duel=None) -> Line:
            line = Line(steps=steps, reason=reason, offers=offers,
                        interrupted=interruptions[-1] if interruptions else None,
                        interruptions=interruptions,
                        opponent_draws=max(0, opponent_drawn - OPPONENT_STARTING_HAND))
            if duel is not None:
                line.board = capture_board_state(self.lib, duel)
                p0 = line.board.player0
                line.cards_out = sum(len(zone) for zone in (
                    p0.hand, p0.monsters, p0.spells, p0.graveyard, p0.banished))
                line.evaluation = evaluate_board_quality(BoardSignature.from_board_state(line.board))
                non_engine = get_non_engine_cards()
                kept = sum(1 for card in p0.hand if card.code in non_engine)
                line.evaluation["non_engine_in_hand"] = kept
                line.evaluation["score"] += get_score_weight("non_engine_in_hand") * kept
            learn(line)
            return line

        # The line goes somewhere new: play it on a duel, repeating the choices made so far
        self.duels_played += 1
        repeated = len(path)        # decisions already made above
        decisions = 0               # decisions the duel has asked for so far
        duel = create_duel(self.lib, self.main_deck, self.extra_deck,
                           starting_hand=self._starting_hand, pad_main_deck=False,
                           opponent_hand=self.hand_traps or None)
        try:
            self.lib.OCG_StartDuel(duel)
            while True:
                status = self.lib.OCG_DuelProcess(duel)
                responded = False
                for msg_type, msg_data in self._get_messages(duel):
                    if msg_type == MSG_CHAINING and msg_data:
                        last_activated = msg_data["code"]
                        link = msg_data
                        continue
                    if msg_type == MSG_NEW_TURN and passed:
                        return finish("PASS", duel)     # the opponent's turn has begun
                    if msg_type == MSG_DRAW and msg_data and msg_data["player"] == 1:
                        opponent_drawn += msg_data["count"]
                        continue
                    if msg_type == MSG_CHAIN_END:
                        answering = False
                        link = None
                        continue
                    if msg_type in INFORMATIONAL_MESSAGES:
                        continue

                    opponents = bool(msg_data) and msg_data.get("player") == 1
                    if msg_type == MSG_SELECT_CHAIN and opponents:
                        # The opponent's chance to respond: each hand trap offered is an offer
                        response = automatic_chain_response(msg_data)
                        seen = set()
                        for entry, card in enumerate(msg_data["chains"]):
                            if card["code"] not in self.hand_traps or card["code"] in seen:
                                continue
                            seen.add(card["code"])
                            offer = Interruption(len(offers), decisions, last_activated, card["code"],
                                                 window=windows, chained=link is not None,
                                                 by=link["player"] if link else -1,
                                                 location=link.get("location", 0) if link else 0)
                            offers.append(offer)
                            if offer.index in planned and choosing is None:
                                offer.choice = planned[offer.index]
                                interruptions.append(offer)
                                choosing, answering = offer, True
                                response = build_chain_response(entry)[1]
                        windows += 1
                        self.lib.OCG_DuelSetResponse(duel, response, len(response))
                        responded = True
                        break

                    if opponents:
                        # Another prompt of the opponent's: where their card goes, or what it targets
                        theirs = self.options(duel, history, msg_type, msg_data)
                        if not theirs:
                            return finish("UNHANDLED")
                        pick = 0
                        if msg_type == MSG_SELECT_CARD and choosing is not None:
                            choosing.choices = len(theirs)
                            if choosing.choice == ANSWERED:
                                pick = next((i for i, option in enumerate(theirs)
                                             if option.card_code == choosing.code), 0)
                            else:
                                pick = min(choosing.choice, len(theirs) - 1)
                            choosing.target = theirs[pick].card_code or 0
                            choosing = None
                        self.lib.OCG_DuelSetResponse(duel, theirs[pick].response_bytes,
                                                     len(theirs[pick].response_bytes))
                        responded = True
                        break
                    choosing = None

                    if (msg_type == MSG_SELECT_CHAIN and not is_trigger_choice(msg_data)
                            and not (answering and msg_data.get("chains"))):
                        response = automatic_chain_response(msg_data)
                        self.lib.OCG_DuelSetResponse(duel, response, len(response))
                        responded = True
                        break

                    if decisions < repeated:
                        # A decision made above, from memory: the duel must be asking the same thing
                        action = steps[decisions].action
                        if msg_type != action.message_type:
                            logger.warning("A remembered line did not repeat (asked %s, expected %s after "
                                           "%d decisions); playing this hand without memory from here on",
                                           msg_type, action.message_type, decisions)
                            self.remember = False
                            self.memory.clear()
                            self.lines_played -= 1
                            return self.play(policy, rng, forced, interrupt_at, max_steps, waypoints,
                                             then_pass)
                    else:
                        if msg_type == MSG_RETRY:
                            return finish("RETRY")
                        if msg_type == MSG_ANNOUNCE_CARD:
                            options = self.declarations([used.card for used in interruptions])
                        elif msg_type in DECLARATION_MESSAGES:
                            options = []
                        else:
                            options = self.options(duel, history, msg_type, msg_data)
                        if not options:
                            return finish("DECLARATION" if msg_type in DECLARATION_MESSAGES else "UNHANDLED")
                        keys = tuple(self.key(action, history, counts) for action in options)
                        point = _Point(options, keys)
                        learn(point)
                        take(point, choose(options, keys))
                        action = steps[-1].action

                    decisions += 1
                    if action.action_type == "PASS":
                        passed = True
                    self.lib.OCG_DuelSetResponse(duel, action.response_bytes, len(action.response_bytes))
                    responded = True
                    break

                if status == 0:
                    return finish("PASS", duel) if passed else finish("DUEL_END")
                if not responded and status == 1:
                    return finish("STUCK")
                if decisions >= max_steps:
                    return finish("TOO_LONG")
        finally:
            self.lib.OCG_DestroyDuel(duel)


class PolicySearch:
    """Nested Rollout Policy Adaptation over the lines of one hand.

    The innermost level plays a batch of lines from the same policy and keeps the
    best; each level above adapts the policy towards the best line it has seen and
    asks the level below again. (Classic NRPA also adapts after every single line,
    which with batches this small fixes the policy on the first line it plays.)

    Args:
        player: The hand to play.
        policy: Starting weights (for example those learned on other hands).
        seed: Random seed.
        alpha: How far each adaptation moves the policy.
        progress_weight: Points the search adds for each card the line took out of
            the Deck or Extra Deck. A long combo passes through boards that score
            worse before they score better; counting the cards it has reached gives
            the search something to climb in between. It only steers the search:
            Line.board_score is unaffected.
        waypoints: Plays of a known line, in order (see waypoints_reached). The
            search is rewarded for each one it passes, so it only has to work out
            the prompts in between. Used to teach the policy a line that is known
            from a player or a deck primer; leave empty to search unaided.
        draw_price: Points a line loses for each card the opponent draws during the
            turn (Mulcharmy). Like progress_weight it steers the search and decides
            which interruption is worst; Line.board_score is unaffected.
    """

    def __init__(self, player: LinePlayer, policy: Optional[Policy] = None, seed: int = 0,
                 alpha: float = 1.0, progress_weight: float = 0.0,
                 waypoints: Sequence[str] = (), draw_price: float = 0.0):
        self.waypoints = list(waypoints)
        self.player = player
        self.policy = policy or Policy()
        self.rng = random.Random(seed)
        self.alpha = alpha
        self.progress_weight = progress_weight
        self.draw_price = draw_price

    def worth(self, line: Line) -> float:
        """A finished line's board score, less the price of the cards it gave the opponent."""
        return line.board_score - self.draw_price * line.opponent_draws

    def objective(self, line: Line) -> float:
        """What the search maximises."""
        if not line.valid:
            return INVALID_SCORE
        value = line.score + self.progress_weight * line.cards_out - self.draw_price * line.opponent_draws
        if self.waypoints:
            value += WAYPOINT_SCORE * waypoints_reached(self.waypoints, line.descriptions())
        return value

    def _nested(self, level: int, policy: Policy, iterations: Sequence[int],
                forced: Sequence[Step], interrupt_at: Any) -> Tuple[Line, Policy]:
        if level == 0:
            return self.player.play(policy, self.rng, forced, interrupt_at,
                                    waypoints=self.waypoints), policy
        best: Optional[Line] = None
        for _ in range(iterations[level - 1]):
            line, _ = self._nested(level - 1, policy, iterations, forced, interrupt_at)
            if best is None or self.objective(line) >= self.objective(best):
                best = line
            if best.valid and level >= 2:
                policy = policy.adapted(best, self.alpha, skip=len(forced))
        assert best is not None
        return best, policy

    def best_line(self, iterations: Sequence[int] = (30, 30), forced: Sequence[Step] = (),
                  interrupt_at: Union[None, int, Sequence[Tuple[int, int]]] = None, learn: bool = True) -> Line:
        """Search for the best line.

        Args:
            iterations: Lines per level, innermost first: (30, 30) plays 30 batches
                of 30 lines, adapting the policy after each batch.
            forced: Steps to repeat exactly before searching.
            interrupt_at: Offer at which the opponent uses their hand trap, or a
                plan of several (see LinePlayer.play).
            learn: Keep what was learned in self.policy for later searches.

        Returns:
            The best line found.
        """
        best, policy = self._nested(len(iterations), self.policy, iterations, forced, interrupt_at)
        if learn:
            self.policy = policy
        return best

    def answer(self, line: Line, offer: Interruption, choice: int = 0,
               iterations: Sequence[int] = (20, 10)) -> Optional[Line]:
        """The best continuation found when the opponent uses a hand trap at this offer.

        The line is replayed up to the offer with the hand traps it already took,
        the hand trap is used (on the opponent's option number `choice`, if it has
        a target to pick), and the best continuation is searched for.

        Returns:
            A line played to its end, or None if the hand trap could not be used
            there after all.
        """
        plan = tuple((used.index, used.choice) for used in line.interruptions
                     if used.window < offer.window) + ((offer.index, choice),)
        forced = line.steps[:offer.step]
        found = self.best_line(iterations, forced=forced, interrupt_at=plan, learn=False)
        if len(found.interruptions) == len(plan) and not found.valid:
            # None of the continuations tried could be played to the end (the
            # engine refused a response). That is the search failing, not the
            # hand: ending the turn where the hand trap landed is always open
            # to the player, so the offer is scored as that.
            found = self.player.play(self.policy, self.rng, forced=forced, interrupt_at=plan, then_pass=True)
        if len(found.interruptions) != len(plan) or not found.valid:
            return None
        return found

    def first_chances(self, line: Line, rule: "FirstChance", held: Sequence[int],
                      iterations: Sequence[int] = (20, 10), helpers: Sequence["PolicySearch"] = (),
                      known: Optional[Dict[Plan, Optional[Line]]] = None) -> Line:
        """The opponent uses each hand trap they hold at its first good chance.

        Neither player sees the other's hand. The player follows the line; the
        opponent uses the first card that gets a good chance (rule.first); the player
        finds their best continuation from there, still not knowing what else the
        opponent holds; the next card is used at its first good chance in that
        continuation; and so on until no card held gets a chance.

        Args:
            line: The line the player is following, played with no hand trap used.
            rule: What a good chance is for each card.
            held: Passcodes of the hand traps the opponent holds, one per copy. The
                player's LinePlayer must have dealt the opponent at least these.
            iterations: Lines per level for each continuation search.
            helpers: Other searches of the same hand, each also asked for the
                player's continuation; the player takes the best (see worst_interruption).
            known: Continuations already found on this line, by the hand traps used
                before them (a plan). Read and added to, so that several sets of
                cards tried on one line search what they have in common once.

        Returns:
            The line as it ended, played to its end; `line` itself if the opponent
            never used a card.
        """
        known = {} if known is None else known
        skip: Set[Tuple[int, int]] = set()
        while True:
            offer = rule.first(line, held, skip)
            if offer is None:
                return line
            plan = tuple((used.index, used.choice) for used in line.interruptions) + (
                (offer.index, rule.choice(offer)),)
            if plan not in known:
                answers = [found for found in (search.answer(line, offer, plan[-1][1], iterations)
                                               for search in (self, *helpers)) if found is not None]
                known[plan] = max(answers, key=self.worth) if answers else None
                self.player.forget(plan)        # every search asked has answered: not played under again
            answered = known[plan]
            if answered is None:
                skip.add((offer.window, offer.card))    # it could not be used there after all
                continue
            line, skip = answered, set()

    def worst_interruption(self, line: Line, iterations: Sequence[int] = (20, 10),
                           card: Optional[int] = None, screen: Optional[Sequence[int]] = None,
                           keep: int = 3, most: Optional[int] = None,
                           helpers: Sequence["PolicySearch"] = ()) -> Optional[Line]:
        """The opponent uses a hand trap at the worst point of this line.

        Every point where the engine offered the hand trap is tried, and every
        option the opponent has there (which monster to target). The player is
        assumed not to know about the hand trap until it is used.

        Args:
            line: The line the player is following. It may already hold hand traps
                the opponent has used; the next one is added after them.
            iterations: Lines per level for each continuation search.
            card: Only this hand trap of the opponent's (default: any they hold).
            screen: Lines per level for a first, cheaper pass over every point; the
                full search is then run only on the `keep` points that came out
                worst. Default: the full search everywhere.
            keep: Points the full search is run on after a screen.
            most: At most this many points are tried, evenly spread over the line
                with the first and last always in (default: all of them).
            helpers: Other searches of the same hand (other known lines to steer
                by). Each also searches for the player's answer at every point, and
                the player takes the best answer any of them finds. Without them the
                answer is steered only by the line that was hit, which can miss a
                second line the hand still has.

        Returns:
            The interrupted line worth least to the player (see worth), or None if
            the engine never offered the hand trap during the line. It is always a
            line that was played to its end.
        """
        # One card answers one activation: a later hand trap needs a later chance to respond
        last = max((taken.window for taken in line.interruptions), default=-1)
        offers = [offer for offer in line.offers
                  if offer.window > last and (card is None or offer.card == card)]
        if most is not None and len(offers) > most:
            spread = sorted({round(i * (len(offers) - 1) / (most - 1)) for i in range(most)}) if most > 1 else [0]
            offers = [offers[i] for i in spread]

        def answered(offer: Interruption, choice: int, lines: Sequence[int]) -> Optional[Line]:
            """The player's best answer at one point, over every search asked."""
            answers = [found for found in (search.answer(line, offer, choice, lines)
                                           for search in (self, *helpers)) if found is not None]
            return max(answers, key=self.worth) if answers else None

        def tried(lines: Sequence[int]) -> List[Tuple[Interruption, int, Line]]:
            results = []
            for offer in offers:
                choice, choices = 0, 1
                while choice < choices:
                    found = answered(offer, choice, lines)
                    if found is None:
                        break
                    choices = found.interruptions[-1].choices
                    results.append((offer, choice, found))
                    choice += 1
            return results

        if screen is None:
            results = tried(iterations)
        else:
            first = sorted(tried(screen), key=lambda result: self.worth(result[2]))[:keep]
            results = [(offer, choice, found) for offer, choice, found in (
                (offer, choice, answered(offer, choice, iterations)) for offer, choice, _ in first)
                if found is not None]
            # A point's cheaper search may have found something its full search did not
            results += first
        worst: Optional[Line] = None
        by_point: Dict[Tuple[int, int], Line] = {}
        for offer, choice, found in results:
            best = by_point.get((offer.index, choice))
            if best is None or self.worth(found) > self.worth(best):
                by_point[(offer.index, choice)] = found     # the player takes their best answer
        if screen is not None:
            full = {(offer.index, choice) for offer, choice, _ in results[:len(results) - len(first)]}
            by_point = {point: found for point, found in by_point.items() if point in full} or by_point
        for found in by_point.values():
            if worst is None or self.worth(found) < self.worth(worst):
                worst = found
        return worst


__all__ = ["ANSWERED", "Interruption", "Line", "LinePlayer", "Plan", "Policy", "PolicySearch", "Step",
           "as_plan", "load_steps", "waypoints_reached"]
