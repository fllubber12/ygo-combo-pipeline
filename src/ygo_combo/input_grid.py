"""What holds across the inputs, and exactly which deals decide two lists. No engine.

Stage 0 of docs/research/toon_chimera/MISSION_SPEC.md (section 10). Every reversal in
the record followed a changed input, not a better search: the points for a kept card,
how many hand traps the opponent runs, how a scored hand is read. So before anything
is built, the lists already counted (hand_kinds.py) are counted again in every cell of
a grid of those inputs, and each open decision about a card is reported as "holds in
every cell" or "flips at X":

- A decision is a set of pairs of lists that differ in one stated way (one more copy
  of a card in place of a non-engine card; one more of a card in place of one of
  another; one core in place of the other). Its number in a cell is the mean, over
  the pairs, of what the second list is worth more than the first (decisions_of,
  gains).
- A verdict says whether that number keeps its sign in every cell, its range, and
  along which input alone it changes sign (verdict).
- The ledger takes two lists and deals them from the same shuffled deck, card for
  card except where they differ. A deal that holds none of the cards that differ is
  the same hand in both lists and counts only if the Deck behind it changes its
  worth. What is left is exactly where the difference comes from (ledger).

A grid cell is also a reshaping of the board score that keeps its order (reshape): the
score is a placeholder, and a conclusion that turns over under another score with the
same order rests on the placeholder.

Nothing here knows a card: lists, kinds, the opponent and the grid are data.
"""

import copy
import math
from array import array
from collections.abc import Callable, Iterable, Iterator, Mapping, Sequence
from typing import NamedTuple

from ygo_combo.hand_kinds import CardClass, Fill, Kind, Model, Summary, summarize

Shape = Callable[[float], float]
HandKey = tuple[Summary, int]       # a hand as the counter sees it: engine cards, non-engine cards


def reshape(power: float, at: float) -> Shape:
    """A board score reshaped without changing which of two boards is higher.

    power below 1 makes the first pieces of a board count most, above 1 the last ones.
    A board of `at` points keeps its score. A board of zero or less is left as it is.
    """
    if power <= 0 or at <= 0:
        raise ValueError("power and at must be above zero")

    def shape(board: float) -> float:
        return board if board <= 0 else float(at * (board / at) ** power)

    return shape


def reshaped(records: Iterable[dict], shape: Shape, kept: float) -> list[dict]:
    """Scored hands with every board reshaped; the points for cards kept in hand stay.

    A result of score_hand_traps.py holds a line's total as "board_score", of which
    kept x "non_engine_in_hand" is for the cards kept. A "before" (the total of the
    line a card was never offered on) follows the line it names.

    Args:
        records: Hands from result files of score_hand_traps.py. Not changed.
        shape: What a board alone becomes (reshape).
        kept: Points a non-engine card in hand was scored at in the files.
    """
    def total(result: Mapping) -> float:
        cards = float(kept * result["non_engine_in_hand"])
        return shape(result["board_score"] - cards) + cards

    def walk(node: object, before: Mapping[float, float]) -> None:
        if isinstance(node, dict):
            if "board_score" in node and "non_engine_in_hand" in node:
                node["board_score"] = total(node)
            if node.get("before") in before:
                node["before"] = before[node["before"]]
            for value in node.values():
                walk(value, before)
        elif isinstance(node, list):
            for value in node:
                walk(value, before)

    changed = copy.deepcopy(list(records))
    for record in changed:
        lines = record.get("lines", {})
        before: dict[float, float] = {}
        for line in lines.values():
            if "board_score" in line and "non_engine_in_hand" in line:
                before.setdefault(line["board_score"], total(line))
        walk(record, before)
    return changed


def _hands(counts: Sequence[int], size: int) -> Iterator[tuple[tuple[int, ...], int]]:
    """Every distinct hand of `size` cards from these copies: (copies taken of each, ways)."""
    to_come = [0] * (len(counts) + 1)
    for at in range(len(counts) - 1, -1, -1):
        to_come[at] = to_come[at + 1] + counts[at]

    def deal(at: int, left: int, taken: tuple[int, ...], ways: int) -> Iterator[tuple[tuple[int, ...], int]]:
        if at == len(counts):
            if left == 0:
                yield taken, ways
            return
        if to_come[at] < left:
            return
        for take in range(min(counts[at], left) + 1):
            yield from deal(at + 1, left - take, (*taken, take), ways * math.comb(counts[at], take))

    yield from deal(0, size, (), 1)


def merged(classes: Sequence[CardClass | None], build: Sequence[int]) -> dict[CardClass | None, int]:
    """A build as copies of each class of card; None is the non-engine cards."""
    counts: dict[CardClass | None, int] = {}
    for card, copies in zip(classes, build):
        if copies:
            counts[card] = counts.get(card, 0) + copies
    return counts


def deals_of(counts: Mapping[CardClass | None, int], hand_size: int,
             starting_roles: Sequence[str]) -> dict[HandKey, float]:
    """Every opening hand of a list as the counter sees it, with its exact chance.

    Args:
        counts: Copies of each class of card (merged).
        hand_size: Cards in an opening hand.
        starting_roles: Roles whose cards count as a material that starts.

    Returns:
        (summary of the engine cards, non-engine cards) -> chance. The chances add up to 1.
    """
    order = list(counts)
    total = math.comb(sum(counts.values()), hand_size)
    found: dict[HandKey, float] = {}
    for taken, ways in _hands([counts[card] for card in order], hand_size):
        engine = [card for card, copies in zip(order, taken) if card is not None for _ in range(copies)]
        blanks = sum(copies for card, copies in zip(order, taken) if card is None)
        key = (summarize(engine, starting_roles), blanks)
        found[key] = found.get(key, 0.0) + ways / total
    return found


class DealTable:
    """The opening hands of many lists, kept small: lists with the same classes share one table."""

    def __init__(self, hand_size: int, starting_roles: Sequence[str]) -> None:
        self.hand_size = hand_size
        self.starting_roles = tuple(starting_roles)
        self.keys: list[HandKey] = []
        self._index: dict[HandKey, int] = {}
        self._tables: dict[tuple, tuple[array, array]] = {}

    def of(self, classes: Sequence[CardClass | None], build: Sequence[int]) -> tuple[array, array]:
        """A list's hands as (index into keys, chance), two arrays of the same length."""
        counts = merged(classes, build)
        name = tuple(sorted(counts.items(), key=repr))
        if name not in self._tables:
            indices, chances = array("I"), array("d")
            for key, chance in deals_of(counts, self.hand_size, self.starting_roles).items():
                if key not in self._index:
                    self._index[key] = len(self.keys)
                    self.keys.append(key)
                indices.append(self._index[key])
                chances.append(chance)
            self._tables[name] = (indices, chances)
        return self._tables[name]


class Valuer:
    """What every hand is worth in one model at several curves, worked out once per fill."""

    def __init__(self, model: Model, keys: Sequence[HandKey], curves: Mapping[str, Sequence[float]]) -> None:
        self.model = model
        self.keys = keys            # the DealTable's; it may grow after this is made
        self.curves = {name: tuple(points) for name, points in curves.items()}
        self._worth: dict[tuple[Fill, int], tuple[float, ...]] = {}

    def hand(self, index: int, fill: Fill) -> tuple[float, ...]:
        """The hand's value at each curve, in the curves' order."""
        key = (fill, index)
        if key not in self._worth:
            summary, blanks = self.keys[index]
            self._worth[key] = tuple(self.model.best(summary, blanks, fill, points)[1].value(points)
                                     for points in self.curves.values())
        return self._worth[key]

    def list(self, deals: tuple[array, array], fill: Fill) -> dict[str, float]:
        """A list's value at each curve: every opening hand at its chance."""
        sums = [0.0] * len(self.curves)
        for index, chance in zip(*deals):
            for at, value in enumerate(self.hand(index, fill)):
                sums[at] += chance * value
        return dict(zip(self.curves, sums))


class Decision(NamedTuple):
    """One open question about the lists: pairs (list without, list with) that differ in that way alone."""
    name: str
    group: str                          # "copy", "swap" or "core"
    pairs: tuple[tuple[int, int], ...]


def decisions_of(lists: Sequence[tuple[str, Mapping[str, int], Sequence[int]]],
                 cores: Mapping[str, Mapping[str, int]], vary: Mapping[str, Sequence[int]]) -> list[Decision]:
    """The decisions a set of counted lists can speak to.

    Args:
        lists: (core name, copies of each varied card, build) for every list counted.
        cores: Core name -> its cards (config/*_hand_kinds.json).
        vary: Varied card -> the numbers of copies counted.

    Returns:
        For each core: each further copy of each varied card in place of a non-engine
        card ("copy"), and one more of a varied card in place of one of another, the
        number of non-engine cards unchanged ("swap"). Then one core in place of
        another with the varied cards the same ("core"). Decisions no pair of lists
        speaks to are left out.
    """
    varied = list(vary)
    where = {(core, tuple(choice[name] for name in varied)): index
             for index, (core, choice, _) in enumerate(lists)}
    found: list[Decision] = []

    def pairs_of(core: str, change: Callable[[tuple[int, ...]], tuple[int, ...] | None]) -> tuple[tuple[int, int], ...]:
        pairs = []
        for (other, choice), index in where.items():
            if other != core:
                continue
            fewer = change(choice)
            if fewer is not None and (core, fewer) in where:
                pairs.append((where[(core, fewer)], index))
        return tuple(pairs)

    for core in cores:
        for at, name in enumerate(varied):
            for copies in vary[name][1:]:

                def one_fewer(choice: tuple[int, ...], at: int = at, copies: int = copies) -> tuple[int, ...] | None:
                    return choice[:at] + (copies - 1,) + choice[at + 1:] if choice[at] == copies else None

                pairs = pairs_of(core, one_fewer)
                if pairs:
                    found.append(Decision(f"{core}: {name}, copy {copies}, for a non-engine card", "copy", pairs))
        for at, name in enumerate(varied):
            for other_at, other in enumerate(varied):
                if other_at <= at:
                    continue

                def swapped(choice: tuple[int, ...], at: int = at, other_at: int = other_at) -> tuple[int, ...] | None:
                    fewer = list(choice)
                    fewer[at] -= 1
                    fewer[other_at] += 1
                    return tuple(fewer)

                pairs = pairs_of(core, swapped)
                if pairs:
                    found.append(Decision(f"{core}: one more {name} for one {other}", "swap", pairs))
    names = list(cores)
    for at, first in enumerate(names):
        for second in names[at + 1:]:
            pairs = tuple((index, where[(second, choice)]) for (core, choice), index in where.items()
                          if core == first and (second, choice) in where)
            if pairs:
                found.append(Decision(f"the {second} core for the {first} core, the varied cards the same",
                                      "core", pairs))
    return found


class Gain(NamedTuple):
    """A decision in one cell: what the second list of each pair is worth more than the first."""
    mean: float
    low: float
    high: float


def gain(decision: Decision, values: Sequence[float]) -> Gain:
    """The decision's number from every list's value in one cell."""
    gains = [values[more] - values[fewer] for fewer, more in decision.pairs]
    return Gain(sum(gains) / len(gains), min(gains), max(gains))


def sign(number: float, level: float = 1e-9) -> int:
    """+1, -1, or 0 for a number within `level` of zero."""
    return 0 if abs(number) <= level else (1 if number > 0 else -1)


class Verdict(NamedTuple):
    """One decision across the whole grid.

    reference: its number in the reference cell. low, high: its range over all cells.
    holds: the sign is the reference's in every cell (and is not level there).
    against: how many cells have another sign. alone: for each input, the values at
    which the sign changes with every other input left at its reference value.
    together: a cell whose sign differs although no input alone changes it, or None.
    """
    reference: float
    low: float
    high: float
    holds: bool
    cells: int
    against: int
    alone: dict[str, list[str]]
    together: tuple[str, ...] | None


def verdict(numbers: Mapping[tuple[str, ...], float], axes: Mapping[str, Sequence[str]],
            reference: Mapping[str, str]) -> Verdict:
    """Whether a decision keeps its sign over the grid, and where it does not.

    Args:
        numbers: Cell -> the decision's number there; a cell is one value per axis, in
            the axes' order.
        axes: Axis name -> its values.
        reference: Axis name -> the value of the reference cell (a number is read as its word).
    """
    names = list(axes)
    home = tuple(str(reference[name]) for name in names)
    base = sign(numbers[home])
    alone: dict[str, list[str]] = {}
    for at, name in enumerate(names):
        moved = [value for value in axes[name]
                 if sign(numbers[home[:at] + (value,) + home[at + 1:]]) != base]
        if moved:
            alone[name] = moved
    against = [cell for cell, number in numbers.items() if sign(number) != base]
    together = None
    if against and not alone:
        together = min(against, key=lambda cell: sum(1 for value, start in zip(cell, home) if value != start))
    return Verdict(numbers[home], min(numbers.values()), max(numbers.values()),
                   base != 0 and not against, len(numbers), len(against), alone, together)


def band(result: Verdict) -> str:
    """What a verdict says for any smallest difference that matters (MISSION_SPEC 17.3).

    With the sign held in every cell: decided for a margin below the smallest size,
    a tie for one at or above the largest, and between the two it depends on the cell.
    With the sign changing: it depends on the cell for every margin below the largest size.
    """
    small, large = sorted((abs(result.low), abs(result.high)))
    if result.holds:
        return (f"decided for any margin under {small:.1f}; a tie from {large:.1f} up; "
                f"between them it depends on the cell")
    return f"depends on the cell for any margin under {large:.1f}; a tie from {large:.1f} up"


def describe(summary: Summary, blanks: int) -> str:
    """A hand in words: its cards with a role, its other engine cards, its non-engine cards."""
    parts = [f"{copies} {role.replace('_', ' ')}" if copies > 1 else role.replace("_", " ")
             for role, copies in summary.roles]
    other = summary.cards - sum(copies for _, copies in summary.roles)
    if other:
        parts.append(f"{other} other engine")
    if blanks:
        parts.append(f"{blanks} non-engine")
    return ", ".join(parts) or "nothing"


class LedgerRow(NamedTuple):
    """Deals that are one hand in the first list and one hand in the second.

    drawn: how many of the cards that differ between the lists the deal holds; with 0
    the two hands are the same cards. chance: of the deal. The row adds
    chance x (first_value - second_value) to the difference between the lists.
    """
    first: HandKey
    second: HandKey
    drawn: int
    chance: float
    first_value: float
    second_value: float
    first_kind: str | None
    second_kind: str | None

    @property
    def adds(self) -> float:
        return self.chance * (self.first_value - self.second_value)


def ledger(first: Mapping[CardClass | None, int], second: Mapping[CardClass | None, int],
           worth_first: Callable[[Summary, int], tuple[float, Kind | None]],
           worth_second: Callable[[Summary, int], tuple[float, Kind | None]],
           hand_size: int, starting_roles: Sequence[str]) -> list[LedgerRow]:
    """Two lists dealt from one deck, card for card except where they differ.

    The cards both lists hold are the same cards in both decks. Each card only the
    first holds sits where a card only the second holds sits in the other deck. So a
    deal is a hand in each list, the same hand unless it holds one of those places,
    and the rows' `adds` sum to exactly (first list's value - second list's value).

    Args:
        first, second: Copies of each class of card (merged); the same number of cards.
        worth_first, worth_second: (summary, non-engine cards) -> (the hand's value in
            that list, the kind it is valued as or None).
        hand_size: Cards in an opening hand.
        starting_roles: Roles whose cards count as a material that starts.

    Returns:
        One row for each different pair of hands, largest |adds| first.
    """
    if sum(first.values()) != sum(second.values()):
        raise ValueError("The two lists must hold the same number of cards")
    classes = sorted(set(first) | set(second), key=repr)
    shared = {card: min(first.get(card, 0), second.get(card, 0)) for card in classes}
    only_first = [card for card in classes for _ in range(first.get(card, 0) - shared[card])]
    only_second = [card for card in classes for _ in range(second.get(card, 0) - shared[card])]
    places: dict[tuple[CardClass | None, CardClass | None], int] = {}
    for pair in zip(only_first, only_second):
        places[pair] = places.get(pair, 0) + 1
    items: list[tuple[CardClass | None, CardClass | None, bool]] = (
        [(card, card, False) for card in classes if shared[card]] + [(a, b, True) for a, b in places])
    counts = [shared[a] if not differs else places[(a, b)] for a, b, differs in items]
    total = math.comb(sum(counts), hand_size)

    def key(cards: list[CardClass | None]) -> HandKey:
        return summarize((card for card in cards if card is not None), starting_roles), cards.count(None)

    rows: dict[tuple[HandKey, HandKey, int], float] = {}
    for taken, ways in _hands(counts, hand_size):
        ours = [a for (a, _, _), copies in zip(items, taken) for _ in range(copies)]
        theirs = [b for (_, b, _), copies in zip(items, taken) for _ in range(copies)]
        drawn = sum(copies for (_, _, differs), copies in zip(items, taken) if differs)
        name = (key(ours), key(theirs), drawn)
        rows[name] = rows.get(name, 0.0) + ways / total
    found = []
    for (ours_key, theirs_key, drawn), chance in rows.items():
        first_value, first_kind = worth_first(*ours_key)
        second_value, second_kind = worth_second(*theirs_key)
        found.append(LedgerRow(ours_key, theirs_key, drawn, chance, first_value, second_value,
                               first_kind.name if first_kind else None,
                               second_kind.name if second_kind else None))
    return sorted(found, key=lambda row: -abs(row.adds))
