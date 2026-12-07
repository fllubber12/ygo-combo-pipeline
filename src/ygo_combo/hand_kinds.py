"""Rank builds against several opposing hand traps by counting, from hands already scored.

Scoring a hand against the opponent's hand traps is expensive, and a hand does the same
whichever list dealt it (docs/research/toon_chimera/README.md). So lists are compared
without the engine:

- A kind is a small set of cards a hand can hold (a starter; a starter and One for One;
  Chimera Fusion and two monsters). Each kind's numbers are the mean over the scored
  hands that were exactly that kind: the board with no hand trap and after each card,
  and how many non-engine cards the line used up (kind_rows).
- The opponent's hand is counted exactly: every combination of hand traps five cards
  can hold, with its chance (opposing_hands).
- Against a combination, a kind keeps what the hands scored against exactly those
  cards kept, where there are any (hands scored against sets of cards, each used at
  its first good chance). A combination nobody scored is the worst of the largest
  scored sets inside it, times a share for each card beyond that set; with no sets
  scored at all that is the worst single card and a share for each further card.
  Further copies of a card that can be used once a turn count for nothing. Then a
  share if a card that draws for our summons goes unanswered (Model.outcome).
- A list's opening hands are counted exactly, and each is worth the best kind it holds,
  judged over everything the opponent may hold, since the player picks a line without
  seeing their hand (list_numbers).

Every non-engine card is the same card (build_search.BLANK), except that our hand's
blanks are split by what they can do here: answer the card that draws, or be the
monster One for One sends.

No engine is needed here.
"""

import itertools
import math
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass, field
from typing import NamedTuple

from ygo_combo.build_search import HAND_SIZE, hands_of

NO_HAND_TRAP = "(none)"
NOTHING = "(nothing playable)"
SET_JOIN = " + "


def set_column(cards: Iterable[str]) -> str:
    """The column of a set of opposing cards held together, a card named once per copy."""
    return SET_JOIN.join(sorted(cards))


class CardClass(NamedTuple):
    """What matters here about an engine card. Cards alike in all three are one class."""
    role: str | None
    material: bool          # can be Fusion material for the fusion kinds
    monster: bool


class Summary(NamedTuple):
    """A hand's engine cards, as far as kinds look at them."""
    roles: tuple[tuple[str, int], ...]      # (role, cards), sorted, for cards that have one
    cards: int                              # engine cards in all
    materials: int
    materials_that_start: int
    monsters: int

    def count(self, role: str) -> int:
        return dict(self.roles).get(role, 0)


def summarize(classes: Iterable[CardClass], starting_roles: Sequence[str]) -> Summary:
    """The summary of a hand from the class of each of its engine cards."""
    roles: dict[str, int] = {}
    cards = materials = starts = monsters = 0
    for card in classes:
        cards += 1
        if card.role is not None:
            roles[card.role] = roles.get(card.role, 0) + 1
        materials += card.material
        starts += card.material and card.role in starting_roles
        monsters += card.monster
    return Summary(tuple(sorted(roles.items())), cards, materials, starts, monsters)


@dataclass(frozen=True)
class Kind:
    """Cards a hand must hold to be valued as this kind (config/*_hand_kinds.json)."""
    name: str
    roles: tuple[str, ...]
    materials: int = 0
    material_starts: bool = False
    spare_monster: bool = False
    scored_as: str | None = None

    @classmethod
    def from_file(cls, data: Mapping) -> "Kind":
        return cls(name=data["name"], roles=tuple(sorted(data["roles"])),
                   materials=data.get("materials", 0),
                   material_starts=data.get("material_starts", False),
                   spare_monster=data.get("spare_monster", False),
                   scored_as=data.get("scored_as"))

    @property
    def row(self) -> str:
        """The kind whose scored numbers this kind uses."""
        return self.scored_as or self.name

    def needs(self) -> dict[str, int]:
        return {role: self.roles.count(role) for role in set(self.roles)}

    def held_by(self, hand: Summary) -> bool:
        """Whether the hand holds this kind's cards, whatever else it holds."""
        if any(hand.count(role) < copies for role, copies in self.needs().items()):
            return False
        if self.materials:
            return (hand.materials >= self.materials
                    and (not self.material_starts or hand.materials_that_start > 0))
        return True

    def is_exactly(self, hand: Summary) -> bool:
        """Whether the hand's engine cards are this kind's cards and nothing else."""
        if self.materials:
            return (hand.cards == len(self.roles) + self.materials
                    and hand.materials == self.materials
                    and all(hand.count(role) == copies for role, copies in self.needs().items())
                    and (hand.materials_that_start > 0) == self.material_starts)
        return hand.cards == len(self.roles) and dict(hand.roles) == self.needs()


class Measurement(NamedTuple):
    """One scored hand: its engine cards' summary, and what it did against each card.

    columns: card name, set_column of several, or NO_HAND_TRAP -> (board without
    kept-card points, non-engine cards still in hand at the end).
    """
    hand: Summary
    blanks: int
    full_search: bool       # the answer was searched under every known line
    columns: Mapping[str, tuple[float, float]]


class Cell(NamedTuple):
    """A kind against one card: means over the hands that were scored."""
    board: float
    used: float             # non-engine cards the line used up
    hands: int
    full_search: bool


Rows = dict[str, dict[str, Cell]]


def kind_rows(kinds: Sequence[Kind], measurements: Iterable[Measurement]) -> Rows:
    """Each kind's numbers against each card: kind name -> column -> Cell.

    Column by column, hands whose answer was searched under every known line are used
    when there are any, and the others only when there are none: the shorter search
    understates a hand with a second line.
    """
    found: dict[str, dict[str, dict[bool, list[tuple[float, float]]]]] = {}
    for measured in measurements:
        for kind in kinds:
            if kind.scored_as is None and kind.is_exactly(measured.hand):
                for column, (board, kept) in measured.columns.items():
                    (found.setdefault(kind.name, {}).setdefault(column, {})
                     .setdefault(measured.full_search, []).append((board, measured.blanks - kept)))
    rows: Rows = {}
    for name, columns in found.items():
        for column, by_search in columns.items():
            full = True in by_search
            values = by_search[full]
            rows.setdefault(name, {})[column] = Cell(
                sum(board for board, _ in values) / len(values),
                sum(used for _, used in values) / len(values), len(values), full)
    return rows


def share_kept(pairs: Iterable[tuple[float, float]]) -> float:
    """What is kept of a base, over many (after, base): sum of after over sum of base.

    Used for a second hand trap (after both, against the worse of the two alone) and
    for the card that draws (after it, against the board with no hand trap).
    """
    pairs = list(pairs)
    base = sum(before for _, before in pairs)
    if base <= 0:
        raise ValueError("Nothing to take a share of")
    return sum(after for after, _ in pairs) / base


def opposing_hands(cards: Mapping[str, int], deck_size: int,
                   hand_size: int = HAND_SIZE) -> list[tuple[tuple[tuple[str, int], ...], float]]:
    """Every combination of hand traps the opponent can open, with its exact chance.

    Returns ((card, copies held), ...) for the cards held, and the chance. The chances
    add up to 1.
    """
    names = sorted(cards)
    others = deck_size - sum(cards.values())
    if others < 0:
        raise ValueError("More hand traps than cards in the deck")
    total = math.comb(deck_size, hand_size)
    found: list[tuple[tuple[tuple[str, int], ...], float]] = []

    def deal(at: int, left: int, held: tuple[tuple[str, int], ...], ways: int) -> None:
        if at == len(names):
            if left <= others:
                found.append((held, ways * math.comb(others, left) / total))
            return
        name = names[at]
        deal(at + 1, left, held, ways)
        for take in range(1, min(cards[name], left) + 1):
            deal(at + 1, left - take, held + ((name, take),), ways * math.comb(cards[name], take))

    deal(0, hand_size, (), 1)
    return found


def weighted_hands(weights: Mapping[str, float], hand_traps: int, deck_size: int,
                   hand_size: int = HAND_SIZE) -> list[tuple[tuple[tuple[str, int], ...], float]]:
    """Every combination of hand traps the opponent can open when only their number is known.

    The opponent's deck holds hand_traps hand traps in deck_size cards, so the number
    held is counted exactly; which card each one is, is drawn at the weights (a card at
    weight 1 is three times as likely as one at a third). For an opponent given as a
    number and relative frequencies in place of a card list.

    Returns the same shape as opposing_hands. The chances add up to 1.
    """
    names = sorted(name for name, weight in weights.items() if weight > 0)
    if any(weight < 0 for weight in weights.values()) or (hand_traps and not names):
        raise ValueError("Weights must be zero or more, and one must be above zero")
    if not 0 <= hand_traps <= deck_size:
        raise ValueError("More hand traps than cards in the deck")
    whole = sum(weights[name] for name in names)
    total = math.comb(deck_size, hand_size)
    found: list[tuple[tuple[tuple[str, int], ...], float]] = []

    def deal(at: int, left: int, held: tuple[tuple[str, int], ...], chance: float) -> None:
        if at == len(names):
            if left == 0:
                found.append((held, chance))
            return
        share = weights[names[at]] / whole
        for take in range(left + 1):
            # math.comb(left, take): which of the cards still unnamed are this card
            deal(at + 1, left - take, held + ((names[at], take),) if take else held,
                 chance * math.comb(left, take) * share ** take)

    for cards in range(min(hand_traps, hand_size) + 1):
        ways = math.comb(hand_traps, cards) * math.comb(deck_size - hand_traps, hand_size - cards)
        if ways:
            deal(0, cards, (), ways / total)
    return found


class Fill(NamedTuple):
    """A list's non-engine cards by what they can do in our hand."""
    answers: int            # copies of the card that negates the card that draws
    monsters: int           # other monsters
    others: int

    @property
    def cards(self) -> int:
        return self.answers + self.monsters + self.others


def blank_mixes(fill: Fill, blanks: int) -> list[tuple[int, bool, float]]:
    """What the blanks in our hand can be: (answers held, a monster held, chance)."""
    total = math.comb(fill.cards, blanks)
    mixes: dict[tuple[int, bool], float] = {}
    for answers in range(min(fill.answers, blanks) + 1):
        for monsters in range(min(fill.monsters, blanks - answers) + 1):
            others = blanks - answers - monsters
            if others > fill.others:
                continue
            ways = (math.comb(fill.answers, answers) * math.comb(fill.monsters, monsters)
                    * math.comb(fill.others, others))
            key = (answers, answers + monsters > 0)
            mixes[key] = mixes.get(key, 0.0) + ways / total
    return [(answers, monster, chance) for (answers, monster), chance in sorted(mixes.items())]


class Worth(NamedTuple):
    """A kind in a hand, over everything the opponent may hold.

    board[n], kept[n]: the part of the average board, and of the average number of
    non-engine cards kept, that comes from the opponent holding n hand traps. Each
    list adds up to the average. levels[k]: the chance of ending with k non-engine
    cards kept (a mean of 1.3 cards used counts as 0.7 of one level and 0.3 of the next).
    """
    board: tuple[float, ...]
    kept: tuple[float, ...]
    levels: tuple[float, ...]

    def value(self, curve: Sequence[float]) -> float:
        """The board plus the points for the cards kept; curve[k] is what k kept cards are worth."""
        return sum(self.board) + sum(chance * points for chance, points in zip(self.levels, curve))


def linear(weight: float, hand_size: int = HAND_SIZE) -> tuple[float, ...]:
    """The curve that counts every kept card the same."""
    return tuple(weight * cards for cards in range(hand_size + 1))


@dataclass
class Model:
    """The kinds, their scored numbers, the opponent, and the two shares.

    second_hit: what a hand keeps of its board for each hand trap beyond the largest
        set of them it was scored against.
    unanswered_draws: what it keeps when the card that draws is not answered.
    one_a_turn: opposing cards whose further copies do nothing in the same turn.
    """
    kinds: Sequence[Kind]
    rows: Rows
    opponent: Mapping[str, int]
    deck_size: int
    draws: str
    second_hit: float
    unanswered_draws: float
    monster_roles: tuple[str, ...] = ()     # roles whose cards are monsters
    hand_size: int = HAND_SIZE
    one_a_turn: frozenset[str] = frozenset()
    hands: Sequence[tuple[tuple[tuple[str, int], ...], float]] | None = None
    _hands: list[tuple[tuple[tuple[str, int], ...], float]] = field(default_factory=list, repr=False)
    _worth: dict[tuple, Worth] = field(default_factory=dict, repr=False)
    _against: dict[tuple, tuple[Cell, int]] = field(default_factory=dict, repr=False)
    _held: dict[Summary, list[tuple[Kind, bool]]] = field(default_factory=dict, repr=False)
    _best: dict[tuple, tuple[Kind | None, Worth]] = field(default_factory=dict, repr=False)

    def __post_init__(self) -> None:
        # hands: the opposing hands and their chances, when they are not the deals of
        # the opponent's card list (weighted_hands); opponent then only names the cards
        self._hands = (list(self.hands) if self.hands is not None
                       else opposing_hands(self.opponent, self.deck_size, self.hand_size))
        columns = [NO_HAND_TRAP, *(card for card in self.opponent if card != self.draws)]
        for kind in self.kinds:
            missing = [column for column in columns if column not in self.rows.get(kind.row, {})]
            if missing:
                raise ValueError(f"No scored hand for {kind.name!r} against {missing}")

    def chances(self) -> list[float]:
        """The chance the opponent holds 0, 1, ... hand traps."""
        chances = [0.0] * (self.hand_size + 1)
        for held, chance in self._hands:
            chances[sum(copies for _, copies in held)] += chance
        return chances

    def outcome(self, kind: Kind, held: Mapping[str, int], blanks: int,
                answers: int) -> tuple[float, float]:
        """A kind against one opposing hand: (board, non-engine cards kept).

        Args:
            kind: The kind our hand is played as.
            held: The opponent's hand traps, card -> copies.
            blanks: Non-engine cards in our hand.
            answers: How many of them negate the card that draws.
        """
        row = self.rows[kind.row]
        drawers = held.get(self.draws, 0)
        negated = min(drawers, answers)
        hits = sorted(card for card, copies in held.items() if card != self.draws
                      for _ in range(1 if card in self.one_a_turn else copies))
        if hits:
            key = (kind.row, tuple(hits))
            if key not in self._against:
                self._against[key] = self.against(row, hits)
            cell, beyond = self._against[key]
            board = cell.board * self.second_hit ** beyond
        else:
            cell = row[NO_HAND_TRAP]
            board = cell.board
        if drawers > negated:
            board *= self.unanswered_draws
        return board, max(0.0, blanks - negated - cell.used)

    @staticmethod
    def against(row: Mapping[str, Cell], hits: Sequence[str]) -> tuple[Cell, int]:
        """A kind's cell against these opposing cards (one name per copy).

        Returns:
            (cell, cards beyond it): the cell scored against exactly these cards and 0,
            or the lowest board among the largest scored sets inside them and how many
            cards that set leaves out. Of two such sets with the same board, the first
            by name: the sets are gone through in a fixed order, so that the count is
            the same from one run to the next (a set of strings is not).
        """
        for size in range(len(hits), 0, -1):
            cells = [row[column]
                     for column in sorted({set_column(part) for part in itertools.combinations(hits, size)})
                     if column in row]
            if cells:
                return min(cells, key=lambda cell: cell.board), len(hits) - size
        raise ValueError(f"No scored hand against any of {list(hits)}")

    def worth(self, kind: Kind | None, blanks: int, fill: Fill, spare_monster: bool) -> Worth:
        """A kind in a hand with this many blanks, over every opposing hand.

        kind None is a hand with nothing to play: no board, every blank kept. A kind
        that needs a spare monster and has none (not among the engine cards, and no
        monster among the blanks) is the same.
        """
        key = (kind.name if kind else None, blanks, fill, spare_monster)
        if key not in self._worth:
            board = [0.0] * (self.hand_size + 1)
            kept = [0.0] * (self.hand_size + 1)
            levels = [0.0] * (self.hand_size + 2)
            for answers, monster, mix in blank_mixes(fill, blanks):
                played = kind if kind is not None and (
                    not kind.spare_monster or spare_monster or monster) else None
                for held, chance in self._hands:
                    cards = sum(copies for _, copies in held)
                    if played is not None:
                        got, left = self.outcome(played, dict(held), blanks, answers)
                    else:
                        got, left = 0.0, float(blanks)
                    board[cards] += mix * chance * got
                    kept[cards] += mix * chance * left
                    whole = int(left)
                    levels[whole] += mix * chance * (1 - (left - whole))
                    levels[whole + 1] += mix * chance * (left - whole)
            self._worth[key] = Worth(tuple(board), tuple(kept), tuple(levels[:-1]))
        return self._worth[key]

    def best(self, hand: Summary, blanks: int, fill: Fill,
             curve: Sequence[float]) -> tuple[Kind | None, Worth]:
        """The kind a hand is worth most as, at these points for the cards kept."""
        key = (hand, blanks, fill, tuple(curve))
        if key not in self._best:
            if hand not in self._held:
                self._held[hand] = [(kind, self.spare(kind, hand)) for kind in self.kinds
                                    if kind.held_by(hand)]
            chosen: tuple[Kind | None, Worth] = (None, self.worth(None, blanks, fill, False))
            for kind, spare in self._held[hand]:
                worth = self.worth(kind, blanks, fill, spare)
                if worth.value(curve) > chosen[1].value(curve):
                    chosen = (kind, worth)
            self._best[key] = chosen
        return self._best[key]

    def spare(self, kind: Kind, hand: Summary) -> bool:
        """Whether the engine cards hold a monster the kind's own cards do not need."""
        needed = sum(1 for role in kind.roles if role in self.monster_roles)
        return hand.monsters - needed > 0


class ListNumbers(NamedTuple):
    """One list at one curve for the cards kept."""
    value: float
    board: tuple[float, ...]        # as Worth.board, averaged over the list's opening hands
    kept: tuple[float, ...]
    kinds: dict[str, float]         # share of opening hands valued as each kind


def list_numbers(model: Model, classes: Sequence[CardClass | None], build: Sequence[int],
                 fill: Fill, curves: Mapping[str, Sequence[float]],
                 starting_roles: Sequence[str]) -> dict[str, ListNumbers]:
    """A list's numbers at each curve, from every opening hand it can be dealt.

    Args:
        model: The kinds and the opponent.
        classes: For each card of the build, its class; None for the non-engine cards.
        build: Copies of each card.
        fill: The list's non-engine cards.
        curves: Name -> what 0, 1, ... non-engine cards kept in hand are worth
            (linear(25) counts each at 25).
        starting_roles: Roles whose cards count as a material that starts.

    Returns:
        curve name -> ListNumbers.
    """
    # Cards alike in class are dealt as one card: far fewer distinct hands, same chances
    merged: dict[CardClass | None, int] = {}
    for card, copies in zip(classes, build):
        merged[card] = merged.get(card, 0) + copies
    engine = [card for card in merged if card is not None]
    order: list[CardClass | None] = [*engine, None]
    if merged.get(None, 0) != fill.cards:
        raise ValueError(f"{merged.get(None, 0)} non-engine cards in the build, {fill.cards} in the fill")
    counts = tuple(merged.get(card, 0) for card in order)
    blank = len(engine)
    total = math.comb(sum(counts), model.hand_size)
    size = model.hand_size + 1
    sums: dict[str, tuple[list[float], list[float], dict[str, float]]] = {
        name: ([0.0] * size, [0.0] * size, {}) for name in curves}
    values = dict.fromkeys(curves, 0.0)
    for hand, ways in hands_of(counts):
        blanks = sum(1 for card in hand if card == blank)
        summary = summarize((engine[card] for card in hand if card != blank), starting_roles)
        chance = ways / total
        for curve, points in curves.items():
            kind, worth = model.best(summary, blanks, fill, points)
            values[curve] += chance * worth.value(points)
            board, kept, kinds = sums[curve]
            for cards in range(size):
                board[cards] += chance * worth.board[cards]
                kept[cards] += chance * worth.kept[cards]
            name = kind.name if kind else NOTHING
            kinds[name] = kinds.get(name, 0.0) + chance
    return {curve: ListNumbers(values[curve], tuple(board), tuple(kept), kinds)
            for curve, (board, kept, kinds) in sums.items()}
