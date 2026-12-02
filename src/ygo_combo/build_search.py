"""Find the best builds of a deck from scored hands, with exact probabilities.

A build is how many copies of each card it runs. What a build does is decided by its
opening hands, so the work is split in two:

- Hands are scored in the engine (scripts/evaluate_hands.py), each distinct hand
  once. That is the expensive part.
- A build's numbers are then arithmetic: every hand it can open, weighted by its
  exact chance of being dealt (build_metrics). No hands are sampled, so two builds
  never differ by the luck of the deal, and a hand scored for one build counts for
  every other build that can open it.

Every non-engine card is the same card here (BLANK): a hand is its engine cards and
a number of blanks.

What a hand can do also depends on what is left in the Deck to fetch, so a score
belongs to a hand and a deck context together: for each engine card, how many copies
are left in the Deck after the hand is dealt, counted only up to the number that can
matter (Space.caps: 1 for a card a line fetches once, 0 for a card nothing fetches).
Two builds share a hand's score exactly when they leave the same context behind it.

A hand's value is the best score known for it or for any hand inside it (the same
hand with some engine cards swapped for blanks): holding more cannot make a hand
worse, and the search often falls short on the larger hand. A hand not scored in a
build's own context is valued from the nearest context it was scored in, and failing
that from the hands inside it; build_metrics reports how much of a build's deals was
valued each way, so an estimate resting on little measurement shows.

A hand has two numbers: its board, and its score, which is the board plus the points
for the non-engine cards it still holds at the end of the turn. Builds are ranked on
one number, their value (build_value): the average score of their opening hands, with
the opponent's hand trap held a given share of the time. Deck size and non-engine
count need no weight of their own there: a larger deck or a larger engine opens fewer
non-engine cards, and the score counts them.

No engine is needed here.
"""

import itertools
import math
from dataclasses import dataclass
from typing import Dict, Iterator, List, Mapping, NamedTuple, Optional, Sequence, Set, Tuple

BLANK = "(non-engine)"
HAND_SIZE = 5

Build = Tuple[int, ...]         # copies of each of Space.types
Hand = Tuple[int, ...]          # five indices into Space.types, ascending
Context = Tuple[int, ...]       # copies left in the Deck of each engine card, capped

# How a hand's value was arrived at, best first
MEASURED, OTHER_DECK, FROM_PART, UNKNOWN = range(4)
SOURCES = ("measured", "other_deck", "from_part", "unknown")


@dataclass(frozen=True)
class Space:
    """The builds allowed, and how much of the Deck matters to a hand.

    types: engine card names, then BLANK last.
    low, high: fewest and most copies of each type.
    caps: for each type, the copies left in the Deck that can matter to a hand.
    """
    types: Tuple[str, ...]
    low: Tuple[int, ...]
    high: Tuple[int, ...]
    caps: Tuple[int, ...]
    min_size: int
    max_size: int

    @classmethod
    def from_file(cls, data: Mapping) -> "Space":
        """From a build-space file (config/*_build_space.json).

        Cards in the group "non-engine" together make BLANK. Cards in any other
        group starting "non-engine" (candidates that are not blanks, such as
        Fusion material) are left out. "deck_copies" gives caps by card name, with
        "_default" for the rest.
        """
        cards = data["cards"]
        engine = [name for name, card in cards.items() if not card["group"].startswith("non-engine")]
        blanks = [card for card in cards.values() if card["group"] == "non-engine"]
        copies = data.get("deck_copies", {})
        default = copies.get("_default", 1)
        return cls(
            types=(*engine, BLANK),
            low=(*(cards[name]["min"] for name in engine), sum(card["min"] for card in blanks)),
            high=(*(cards[name]["max"] for name in engine), sum(card["max"] for card in blanks)),
            caps=(*(copies.get(name, default) for name in engine), 0),
            min_size=data["deck_size"]["min"], max_size=data["deck_size"]["max"],
        )

    @property
    def blank(self) -> int:
        """Index of BLANK in types."""
        return len(self.types) - 1

    def build(self, copies: Mapping[str, int]) -> Build:
        """A build from card name -> copies (BLANK for the non-engine count)."""
        unknown = set(copies) - set(self.types)
        if unknown:
            raise ValueError(f"Not in the build space: {sorted(unknown)}")
        return tuple(copies.get(name, 0) for name in self.types)

    def allowed(self, build: Build) -> bool:
        """Whether the build is inside every limit."""
        return (self.min_size <= sum(build) <= self.max_size
                and all(low <= n <= high for low, n, high in zip(self.low, build, self.high)))

    def context(self, build: Build, hand: Hand) -> Context:
        """What a build leaves in the Deck behind a hand, as far as it matters."""
        left = list(build[:-1])
        for card in hand:
            if card != self.blank:
                left[card] -= 1
        return tuple(max(0, min(n, cap)) for n, cap in zip(left, self.caps))

    def hand(self, names: Sequence[str]) -> Hand:
        """A hand from card names; any name that is not an engine card is a blank."""
        index = {name: i for i, name in enumerate(self.types)}
        return tuple(sorted(index.get(name, self.blank) for name in names))

    def describe(self, build: Build, base: Optional[Build] = None) -> str:
        """A build as changes from a base build, or in full without one."""
        if base is None:
            return ", ".join(f"{n} {name}" for name, n in zip(self.types, build) if n)
        changes = [f"{n - b:+d} {name}" for name, n, b in zip(self.types, build, base) if n != b]
        return ", ".join(changes) or "no changes"


def _deal(build: Build, caps: Sequence[int]) -> List[Tuple[Hand, Tuple[Tuple[int, int], ...], int]]:
    """Every distinct opening hand of a build as (hand, held, ways).

    held says, for each different card in the hand, how many copies the hand leaves in
    the Deck, counted up to the card's cap: ((card, left), ...). With the build's own
    capped counts it gives the hand's deck context without counting again.
    """
    present = [(card, copies) for card, copies in enumerate(build) if copies]
    # Cards still to come after each position, to drop branches that cannot fill a hand
    to_come = list(itertools.accumulate((copies for _, copies in reversed(present)), initial=0))[::-1]
    found: List[Tuple[Hand, Tuple[Tuple[int, int], ...], int]] = []

    def deal(at: int, left: int, hand: Hand, held: Tuple[Tuple[int, int], ...], ways: int) -> None:
        if left == 0:
            found.append((hand, held, ways))
            return
        if to_come[at] < left:
            return
        card, copies = present[at]
        deal(at + 1, left, hand, held, ways)
        for take in range(1, min(copies, left) + 1):
            deal(at + 1, left - take, hand + (card,) * take,
                 held + ((card, min(copies - take, caps[card])),), ways * math.comb(copies, take))

    deal(0, HAND_SIZE, (), (), 1)
    return found


def hands_of(build: Build) -> List[Tuple[Hand, int]]:
    """Every distinct opening hand of a build, with the number of ways to be dealt it.

    The ways of all hands add up to C(deck size, 5).
    """
    return [(hand, ways) for hand, _, ways in _deal(build, (0,) * len(build))]


class Measures(NamedTuple):
    """What one scored hand did. The after_trap numbers are None when the hand was
    scored without an opponent's hand trap; a score left as None is the board."""
    board: float                # board score without the points for cards kept in hand
    brick: bool
    board_after_trap: Optional[float]
    brick_after_trap: Optional[bool]
    score: Optional[float] = None               # board plus the points for cards kept in hand
    score_after_trap: Optional[float] = None


class Value(NamedTuple):
    """A hand's value in a build, and how it was arrived at (MEASURED ... UNKNOWN)."""
    board: float
    brick: bool
    board_after_trap: Optional[float]
    brick_after_trap: Optional[bool]
    source: int
    score: float = 0.0
    score_after_trap: Optional[float] = None


def _best(numbers: Sequence[Optional[float]]) -> Optional[float]:
    """The highest of the numbers that are known, or None if none is."""
    known = [number for number in numbers if number is not None]
    return max(known) if known else None


def _scores(measures: Measures, lost: float = 0.0) -> Tuple[float, Optional[float]]:
    """A scored hand's score and score after the hand trap, less kept-card points lost.

    Neither goes below its board: a hand cannot lose points for more cards than it kept.
    """
    score = measures.board if measures.score is None else max(measures.board, measures.score - lost)
    if measures.board_after_trap is None:
        return score, None
    if measures.score_after_trap is None:
        return score, measures.board_after_trap
    return score, max(measures.board_after_trap, measures.score_after_trap - lost)


class HandTable:
    """Every scored hand, by hand and deck context."""

    def __init__(self, kept_weight: float = 0.0) -> None:
        """
        Args:
            kept_weight: Points a hand's score holds for each non-engine card kept in
                hand. Only used to value a hand from a hand inside it, whose score
                counts cards this hand does not hold.
        """
        self.kept_weight = kept_weight
        self.entries: Dict[Tuple[Hand, Context], Measures] = {}
        self.contexts: Dict[Hand, List[Context]] = {}
        # Hands the engine gave no result for; not to be asked for again
        self.gave_up: Set[Tuple[Hand, Context]] = set()
        # Remembered answers; the first two are emptied whenever a hand is added
        self._values: Dict[tuple, Value] = {}
        self._nearest: Dict[Tuple[Hand, Context], Tuple[Optional[Measures], bool]] = {}
        self._inside: Dict[Tuple[Hand, int], List[Tuple[Hand, Tuple[int, ...]]]] = {}

    def __len__(self) -> int:
        return len(self.entries)

    def add(self, hand: Hand, context: Context, measures: Measures) -> None:
        """Record a scored hand. Scored more than once, the best of each number is kept:
        every score is a board the engine reached, so the higher one stands, and a
        hand is a brick only if every run found it one. A run without a hand trap
        leaves the after-trap numbers of an earlier run as they were."""
        key = (hand, context)
        known = self.entries.get(key)
        if known is None:
            self.contexts.setdefault(hand, []).append(context)
        else:
            after = [m.board_after_trap for m in (known, measures) if m.board_after_trap is not None]
            brick_after = [m.brick_after_trap for m in (known, measures) if m.brick_after_trap is not None]
            measures = Measures(max(known.board, measures.board), known.brick and measures.brick,
                                max(after) if after else None, all(brick_after) if brick_after else None,
                                _best([known.score, measures.score]),
                                _best([known.score_after_trap, measures.score_after_trap]))
            if measures == known:
                return
        self.entries[key] = measures
        self._values.clear()
        self._nearest.clear()

    def known(self, hand: Hand, context: Context) -> bool:
        """Whether this hand has been scored, or given up on, in this context."""
        return (hand, context) in self.entries or (hand, context) in self.gave_up

    def nearest(self, hand: Hand, context: Context) -> Tuple[Optional[Measures], bool]:
        """The hand's score in this context, or else in the context closest to it.

        Returns:
            (measures, exact): measures is None if the hand was never scored.
        """
        key = (hand, context)
        answer = self._nearest.get(key)
        if answer is None:
            exact = self.entries.get(key)
            scored = self.contexts.get(hand)
            if exact is not None:
                answer = (exact, True)
            elif not scored:
                answer = (None, False)
            else:
                closest = min(scored, key=lambda other: (sum(abs(a - b) for a, b in zip(context, other)), other))
                answer = (self.entries[(hand, closest)], False)
            self._nearest[key] = answer
        return answer

    def _hands_inside(self, hand: Hand, blank: int) -> List[Tuple[Hand, Tuple[int, ...]]]:
        """Every different hand inside a hand, with the cards swapped for blanks to make it."""
        key = (hand, blank)
        inside = self._inside.get(key)
        if inside is None:
            engine_places = [place for place, card in enumerate(hand) if card != blank]
            inside, seen = [], {hand}
            for size in range(1, len(engine_places) + 1):
                for blanked in itertools.combinations(engine_places, size):
                    part = tuple(sorted(blank if place in blanked else card for place, card in enumerate(hand)))
                    if part not in seen:
                        seen.add(part)
                        inside.append((part, tuple(hand[place] for place in blanked)))
            self._inside[key] = inside
        return inside

    def value(self, space: Space, hand: Hand, context: Context) -> Value:
        """A hand's value: the best known of it and of every hand inside it.

        A hand inside it held a blank where this hand holds an engine card, so its
        score may count a kept card this hand does not have: each card swapped takes
        one kept card's points off that score.
        """
        own, own_exact = self.nearest(hand, context)
        source = UNKNOWN if own is None else (MEASURED if own_exact else OTHER_DECK)
        found = [] if own is None else [own]
        scores = [] if own is None else [_scores(own)]
        caps = space.caps
        for part, swapped in self._hands_inside(hand, space.blank):
            # The cards swapped for blanks are back in the Deck
            behind = list(context)
            for card in swapped:
                if behind[card] < caps[card]:
                    behind[card] += 1
            inside, _ = self.nearest(part, tuple(behind))
            if inside is not None:
                found.append(inside)
                scores.append(_scores(inside, self.kept_weight * len(swapped)))
        if not found:
            return Value(0.0, True, None, None, UNKNOWN)
        if source == UNKNOWN:
            source = FROM_PART
        after = [m.board_after_trap for m in found if m.board_after_trap is not None]
        brick_after = [m.brick_after_trap for m in found if m.brick_after_trap is not None]
        return Value(max(m.board for m in found), all(m.brick for m in found),
                     max(after) if after else None, all(brick_after) if brick_after else None, source,
                     max(score for score, _ in scores), _best([score for _, score in scores]))

    def _value_dealt(self, space: Space, base: Tuple[int, ...], hand: Hand,
                     held: Tuple[Tuple[int, int], ...]) -> Value:
        """value() for a hand as _deal gives it: base is the build's counts up to each cap."""
        key = (base, hand, held)
        value = self._values.get(key)
        if value is None:
            context = list(base[:-1])
            for card, left in held:
                if card != space.blank:
                    context[card] = left
            value = self._values[key] = self.value(space, hand, tuple(context))
        return value

    def value_in(self, space: Space, build: Build, hand: Hand) -> Value:
        """A hand's value in a build (the same as value() with the build's context)."""
        return self.value(space, hand, space.context(build, hand))


def build_metrics(space: Space, build: Build, table: HandTable) -> Dict[str, float]:
    """A build's numbers over every hand it can open, each weighted by its exact chance.

    Returns:
        deck_size, non_engine; brick_rate, board (average board score, bricks
        included) and score (average board plus kept-card points); board_after_trap,
        brick_rate_after_trap and score_after_trap when the hands were scored against
        a hand trap (hands with no such score count as their plain numbers there);
        and the share of deals valued each way: measured (scored in this build's own
        deck context), other_deck, from_part, unknown.
    """
    total = math.comb(sum(build), HAND_SIZE)
    sums = {"brick_rate": 0.0, "board": 0.0, "score": 0.0, "board_after_trap": 0.0,
            "brick_rate_after_trap": 0.0, "score_after_trap": 0.0}
    shares = [0.0] * len(SOURCES)
    with_trap = False
    base = tuple(min(n, cap) for n, cap in zip(build, space.caps))
    for hand, held, ways in _deal(build, space.caps):
        value = table._value_dealt(space, base, hand, held)
        chance = ways / total
        sums["brick_rate"] += chance * value.brick
        sums["board"] += chance * value.board
        sums["score"] += chance * value.score
        sums["score_after_trap"] += chance * (value.score if value.score_after_trap is None
                                              else value.score_after_trap)
        with_trap = with_trap or value.board_after_trap is not None
        sums["board_after_trap"] += chance * (value.board if value.board_after_trap is None
                                              else value.board_after_trap)
        sums["brick_rate_after_trap"] += chance * (value.brick if value.brick_after_trap is None
                                                   else value.brick_after_trap)
        shares[value.source] += chance
    if not with_trap:
        del sums["board_after_trap"], sums["brick_rate_after_trap"], sums["score_after_trap"]
    return {"deck_size": sum(build), "non_engine": build[space.blank], **sums,
            **dict(zip(SOURCES, shares))}


def build_value(numbers: Mapping[str, float], trap_chance: float) -> float:
    """One number for a build: its average score, the hand trap held trap_chance of the time.

    Args:
        numbers: A build's numbers from build_metrics.
        trap_chance: How often the opponent holds the hand trap, 0 to 1.
    """
    after = numbers.get("score_after_trap", numbers["score"])
    return (1 - trap_chance) * numbers["score"] + trap_chance * after


def best_by_value(metrics: Mapping[Build, Mapping[str, float]], trap_chance: float, limit: int) -> List[Build]:
    """The best build of each deck size and non-engine count, the best of them first.

    Equal values go to the build that bricks less. One build per size and count keeps
    the builds followed spread over the counts the value is flat across, where the
    estimates cannot yet tell them apart.
    """
    def order(build: Build) -> tuple:
        return (-build_value(metrics[build], trap_chance), metrics[build]["brick_rate"], build)

    cells: Dict[Tuple[float, float], Build] = {}
    for build in sorted(metrics, key=order):
        cells.setdefault((metrics[build]["deck_size"], metrics[build]["non_engine"]), build)
    return sorted(cells.values(), key=order)[:limit]


def unmeasured_hands(space: Space, build: Build, table: HandTable) -> Iterator[Tuple[float, Hand, Context]]:
    """The hands of a build not yet scored in its own context: (chance, hand, context)."""
    total = math.comb(sum(build), HAND_SIZE)
    for hand, ways in hands_of(build):
        context = space.context(build, hand)
        if not table.known(hand, context):
            yield ways / total, hand, context


def neighbours(space: Space, build: Build) -> List[Build]:
    """Every allowed build one change away: a copy added, a copy cut, or one swapped for another."""
    size = sum(build)
    can_add = [card for card, n in enumerate(build) if n < space.high[card]]
    can_cut = [card for card, n in enumerate(build) if n > space.low[card]]

    def changed(*changes: Tuple[int, int]) -> Build:
        copies = list(build)
        for card, change in changes:
            copies[card] += change
        return tuple(copies)

    found = []
    if size < space.max_size:
        found += [changed((card, 1)) for card in can_add]
    if size > space.min_size:
        found += [changed((card, -1)) for card in can_cut]
    found += [changed((cut, -1), (add, 1)) for cut in can_cut for add in can_add if cut != add]
    return found


__all__ = ["BLANK", "FROM_PART", "HAND_SIZE", "MEASURED", "OTHER_DECK", "SOURCES", "UNKNOWN", "Build",
           "Context", "Hand", "HandTable", "Measures", "Space", "Value", "best_by_value", "build_metrics",
           "build_value", "hands_of", "neighbours", "unmeasured_hands"]
