#!/usr/bin/env python3
"""Rank lists against the opponent's hand traps by counting. Scores nothing.

For every list in a hand-kinds file (config/*_hand_kinds.json: cores, and the copies to
vary on each), counts exactly how often it opens each kind of hand and how often the
opponent holds each combination of hand traps, and values every hand from the hands
score_hand_traps.py has already scored (src/ygo_combo/hand_kinds.py says how). Prints:

1. Each kind's numbers and how many scored hands they rest on.
2. The two shares the count needs and where they come from: what a further hand trap
   leaves, and what the card that draws leaves when it is not answered.
3. How many hand traps the opponent holds, and what each kind is worth against that.
4. The lists ranked, what each varied card does, and how often two lists open each kind.
5. How the ranking moves with the points for a kept card and with the second-hit share.

Usage:
    python scripts/count_hand_kinds.py --config config/toon_chimera_hand_kinds.json \\
        --space config/toon_chimera_build_space.json \\
        --scores results/toon_chimera_hand_traps/s2_apprentice_all.json ... \\
        --pairs results/toon_chimera_hand_traps/g3_second_line.json \\
        --draws results/toon_chimera_hand_traps/g4_fuwalos.json

Hands scored against sets of cards (score_hand_traps.py --opponent first --sets) are
read set by set, and the share is only used for a combination larger than any scored.
Files of the two opponents are not mixed: the numbers mean different things.

A hand can do more when the Deck holds another copy of a card its lines fetch. The
hand-kinds file may name one such card ("more_copies": the card and the number of
copies from which it counts); --scores-more then gives the same hands scored on decks
with that many, and lists with that many are valued from those.
"""

import argparse
import itertools
import json
import sqlite3
import sys
from collections.abc import Iterable, Mapping, Sequence
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import read_hand_trap_run as reader

from ygo_combo.build_search import BLANK, Space
from ygo_combo.engine.bindings import TYPE_MONSTER
from ygo_combo.engine.paths import CDB_PATH
from ygo_combo.hand_kinds import (
    NO_HAND_TRAP,
    CardClass,
    Fill,
    Kind,
    ListNumbers,
    Measurement,
    Model,
    kind_rows,
    linear,
    list_numbers,
    opposing_hands,
    set_column,
    share_kept,
    summarize,
    weighted_hands,
)


def monsters_among(names: Sequence[str], db_path: Path) -> set[str]:
    """The names that are Monster Cards, from the card database."""
    conn = sqlite3.connect(db_path.resolve().as_uri() + "?mode=ro", uri=True)
    try:
        marks = ",".join("?" * len(names))
        rows = conn.execute(
            f"SELECT t.name, d.type FROM datas d JOIN texts t ON d.id = t.id WHERE t.name IN ({marks})",
            list(names)).fetchall()
    finally:
        conn.close()
    missing = set(names) - {name for name, _ in rows}
    if missing:
        raise SystemExit(f"Not in {db_path.name}: {sorted(missing)}")
    return {name for name, kind in rows if kind & TYPE_MONSTER}


def card_classes(space: Space, config: Mapping, monsters: set[str]) -> dict[str, CardClass]:
    """Each engine card's class, from the roles in the hand-kinds file."""
    role_of = {name: role for role, names in config["roles"].items() for name in names}
    unknown = (set(role_of) | set(config["fusion_materials"])) - set(space.types)
    if unknown:
        raise SystemExit(f"Not in the build space: {sorted(unknown)}")
    return {name: CardClass(role_of.get(name), name in config["fusion_materials"], name in monsters)
            for name in space.types if name != BLANK}


SetChances = Mapping[tuple[str, ...], float]


def opposing_cards(opponent: Mapping) -> dict[str, float]:
    """The opponent's cards with a card scored as another counted as that card: name -> copies.

    With "weights" in place of a card list (an opponent given as a number of hand traps
    and how often each is seen, hands_of_opponent), name -> weight.
    """
    cards: dict[str, float] = {}
    for card, copies in opponent.get("weights", opponent.get("cards", {})).items():
        name = opponent["same_as"].get(card, card)
        cards[name] = cards.get(name, 0) + copies
    return cards


def hands_of_opponent(opponent: Mapping) -> list[tuple[tuple[tuple[str, int], ...], float]]:
    """Every combination of hand traps the opponent can open, with its chance.

    From the card list ("cards"), dealt exactly; or from "hand_traps" and "weights":
    that many hand traps in the deck, each as likely to be a card as its weight says.
    """
    cards = opposing_cards(opponent)
    if "weights" in opponent:
        return weighted_hands(cards, opponent["hand_traps"], opponent["deck_size"], opponent["hand_size"])
    return opposing_hands(cards, opponent["deck_size"], opponent["hand_size"])


def set_chances(config: Mapping) -> dict[tuple[str, ...], float]:
    """The chance of each set of hand traps that can be used on a line of ours.

    Every opposing hand, with the card that draws left out, cards scored as another
    renamed, and further copies of a card used once a turn dropped. () is no such card.
    """
    opponent = config["opponent"]
    once = set(opponent.get("one_a_turn", []))
    chances: dict[tuple[str, ...], float] = {}
    for held, chance in hands_of_opponent(opponent):
        hits = tuple(sorted(card for card, copies in held if card != opponent["draws"]
                            for _ in range(1 if card in once else copies)))
        chances[hits] = chances.get(hits, 0.0) + chance
    return chances


def on_line(record: dict, entry: dict | None, guide: str, kept: float) -> reader.Score:
    """One of a hand's lines with no hand trap (entry None) or after a card or set of cards."""
    result = entry["against"][guide] if entry is not None else {}
    return reader.both(result if "board_score" in result else record["lines"][guide], kept)


def expected_line(record: dict, chances: SetChances, opponent: Mapping, kept: float) -> str:
    """The line a player takes who does not know the opponent's hand but knows what it may hold.

    Zach, 2026-12-03: "if there are lines that are safer against certain handtraps without
    minimal loss in ceiling they should take those". Of the hand's lines that were scored
    against the hand traps, the one worth most on average over every set of them the
    opponent may hold, each set at its chance. A set that was not scored counts as the
    worst of the largest scored sets inside it. The card that draws is left out: it is
    used before the line starts.
    """
    entries = {set_column([card]): entry for card, entry in record["cards"].items()
               if card != opponent["draws"] and card not in opponent["same_as"]}
    entries.update({held_column(held, opponent): entry for held, entry in record.get("pairs", {}).items()})
    guides = list(next(iter(entries.values()))["against"])

    def total(guide: str, hits: tuple[str, ...]) -> float:
        if not hits:
            return on_line(record, None, guide, kept)[0]
        for size in range(len(hits), 0, -1):
            scored = [on_line(record, entries[column], guide, kept)[0]
                      for column in {set_column(part) for part in itertools.combinations(hits, size)}
                      if column in entries]
            if scored:
                return min(scored)
        raise ValueError(f"{record['hand']} was not scored against any of {hits}")

    best = record["best_line"]
    return max(guides, key=lambda guide: (sum(chance * total(guide, hits) for hits, chance in chances.items()),
                                          guide == best))


def reading(which: str, kept: float, config: Mapping):
    """How a scored hand's numbers are read: f(record, entry) -> (total, board alone).

    entry is a card's or a set's entry for the hand, or None for no hand trap.
    which: "blind", the hand's best line, hit; "aware", the best of its lines once hit, as
    if the player knew the cards; "expected", the one line that is worth most over
    everything the opponent may hold (expected_line).
    """
    chances = set_chances(config) if which == "expected" else {}
    taken: dict[int, tuple[dict, str]] = {}     # the record is kept so that its id stays its own

    def read(record: dict, entry: dict | None) -> reader.Score:
        if which == "expected":
            if id(record) not in taken:
                taken[id(record)] = (record, expected_line(record, chances, config["opponent"], kept))
            return on_line(record, entry, taken[id(record)][1], kept)
        if entry is None:
            return reader.unhit(record, kept)
        return reader.after(record, entry, which, kept)

    return read


def records_of(paths: Sequence[str]) -> list[dict]:
    """The scored hands of result files of score_hand_traps.py, hands that failed left out."""
    return [record for path in paths for record in json.loads(Path(path).read_text())
            if "best_line" in record]


def measurements(paths: Sequence[str], classes: Mapping[str, CardClass], config: Mapping,
                 kept: float, which: str = "blind") -> list[Measurement]:
    """Every scored hand as its engine cards and its numbers against each card.

    which: see reading.
    """
    return measurements_of(records_of(paths), classes, config, kept, which)


def measurements_of(records: Iterable[dict], classes: Mapping[str, CardClass], config: Mapping,
                    kept: float, which: str = "blind") -> list[Measurement]:
    """measurements, from scored hands already read."""
    opponent = config["opponent"]
    read = reading(which, kept, config)
    found = []
    for record in records:
        engine = [classes[card] for card in record["hand"] if card in classes]
        total, board = read(record, None)
        columns = {NO_HAND_TRAP: (board, (total - board) / kept)}
        for card, entry in record["cards"].items():
            if card == opponent["draws"] or card in opponent["same_as"]:
                continue
            total, board = read(record, entry)
            columns[card] = (board, (total - board) / kept)
        if record.get("opponent") == "first":
            # Sets of cards held together, each used at its first good chance
            for held, entry in record.get("pairs", {}).items():
                total, board = read(record, entry)
                columns[held_column(held, opponent)] = (board, (total - board) / kept)
        found.append(Measurement(
            summarize(engine, config["starting_roles"]), len(record["hand"]) - len(engine),
            (record.get("answers") or {}).get("with") == "all", columns))
    return found


def held_column(held: str, opponent: Mapping) -> str:
    """The column of a result file's set of cards ('A + B'), cards scored as another renamed."""
    return set_column(opponent["same_as"].get(card, card) for card in held.split(" + "))


def opponents_of(paths: Sequence[str]) -> set[str]:
    """Which opponent each result file's hands were scored against ('first' or 'worst')."""
    return {record.get("opponent", "worst") for path in paths
            for record in json.loads(Path(path).read_text()) if "best_line" in record}


def second_hit_share(paths: Sequence[str], kept: float, config: Mapping,
                     which: str = "blind") -> tuple[float, float, int, int]:
    """What a set of cards leaves of what the worst set one card smaller inside it left.

    For two cards that is the worse of them alone. A set whose smaller sets were not all
    scored is left out.

    Returns (share, share as scored, hands, sets). In the share used, a set never leaves
    more than the worst set inside it. As scored, some do leave more: against the
    opponent who picks the worst point that is the search and not the cards; against the
    one who uses each card at its first chance it can also be a card spent early.
    """
    return second_hit_share_of(records_of(paths), kept, config, which)


def second_hit_share_of(records: Iterable[dict], kept: float, config: Mapping,
                        which: str = "blind") -> tuple[float, float, int, int]:
    """second_hit_share, from scored hands already read."""
    pairs, raw, hands = [], [], 0
    read = reading(which, kept, config)
    for record in records:
        if not record.get("pairs"):
            continue
        hands += 1
        after = {set_column([card]): read(record, entry)[1]
                 for card, entry in record["cards"].items() if "against" in entry and card != config["opponent"]["draws"]}
        after.update({set_column(held.split(" + ")): read(record, entry)[1]
                      for held, entry in record["pairs"].items()})
        for held in record["pairs"]:
            cards = held.split(" + ")
            inside = {set_column(part) for part in itertools.combinations(cards, len(cards) - 1)}
            if not inside <= set(after):
                continue
            worse = min(after[column] for column in inside)
            pairs.append((min(worse, after[set_column(cards)]), worse))
            raw.append((after[set_column(cards)], worse))
    return share_kept(pairs), share_kept(raw), hands, len(pairs)


def unanswered_draws_share(paths: Sequence[str], card: str, price: float,
                           kept: float) -> tuple[float, int]:
    """What the card that draws leaves of a board, the price of each draw taken off."""
    pairs = []
    for path in paths:
        for record in json.loads(Path(path).read_text()):
            results = [result for result in record.get("cards", {}).get(card, {}).get("against", {}).values()
                       if result["price"] == price and not result["we_answered_with"]]
            if "best_line" not in record or not results:
                continue
            chosen = max(results, key=lambda result: result["worth"])
            left = reader.both(chosen, kept)[1] - price * chosen["opponent_draws"]
            pairs.append((max(0.0, left), reader.unhit(record, kept)[1]))
    return share_kept(pairs), len(pairs)


def lists_of(space: Space, config: Mapping,
             non_engine: Sequence[int] = ()) -> list[tuple[str, dict, tuple]]:
    """(core name, the varied copies, build) for every list inside the build space.

    With non_engine, only the lists holding one of those numbers of non-engine cards.
    """
    varied = list(config["vary"])
    found = []
    for core, copies in config["cores"].items():
        for choice in itertools.product(*(config["vary"][name] for name in varied)):
            cards = {**copies, **dict(zip(varied, choice))}
            blanks = config["deck_size"] - sum(cards.values())
            build = space.build({**cards, BLANK: blanks})
            if blanks >= 0 and space.allowed(build) and (not non_engine or blanks in non_engine):
                found.append((core, dict(zip(varied, choice)), build))
    return found


def fill_of(blanks: int, order: Sequence[str], answer: str, monsters: set[str]) -> Fill:
    """A list's non-engine cards, taken in the build space's order."""
    cards = order[:blanks]
    if len(cards) < blanks:
        raise SystemExit(f"{blanks} non-engine cards wanted, {len(order)} in non_engine_fill")
    answers = cards.count(answer)
    monster_cards = sum(1 for card in cards if card in monsters and card != answer)
    return Fill(answers, monster_cards, blanks - answers - monster_cards)


def by_count(parts: Sequence[float], chances: Sequence[float]) -> list[float]:
    """Averages given the opponent holds 0, 1, 2 and 3 or more hand traps."""
    groups = [(0, 1), (1, 2), (2, 3), (3, len(parts))]
    return [sum(parts[low:high]) / sum(chances[low:high]) for low, high in groups]


def print_kinds(model: Model, config: Mapping, which: str) -> None:
    columns = [NO_HAND_TRAP] + [card for card in model.opponent if card != model.draws]
    print(f"1. KINDS: the board with no hand trap and after each card, {which}; mean of the scored hands"
          "\n   that are exactly the kind (how many); * = scored at the default answer search only")
    print(f"   {'':47s}" + "".join(f"{reader.label(c) if c != NO_HAND_TRAP else 'none':>10s}" for c in columns)
          + "   cards used, none / Ash")
    for kind in model.kinds:
        row = model.rows[kind.row]
        cells = "".join(f"{row[c].board:5.0f}({row[c].hands}){'' if row[c].full_search else '*':1s} "
                        for c in columns)
        used = f"{row[NO_HAND_TRAP].used:.1f} / {row[config['opponent']['answer']].used:.1f}"
        note = f"   as {kind.scored_as}" if kind.scored_as else ""
        print(f"   {kind.name:47s}{cells}  {used}{note}")


def print_kind_worth(model: Model, fill: Fill, counted: str, curve: Sequence[float]) -> None:
    chances = model.chances()
    print("\n3. THE OPPONENT holds 0 to 5 hand traps: " + ", ".join(f"{chance:.1%}" for chance in chances))
    print(f"   Each kind's board against all of it, and given they hold 0, 1, 2, 3 or more; the rest of the"
          f"\n   hand non-engine cards of a list with {fill.cards}; value = board + points for cards kept ({counted})")
    print(f"   {'':47s} {'board':>6s} {'0':>5s} {'1':>5s} {'2':>5s} {'3+':>5s} {'kept':>5s} {'value':>6s}")
    table = []
    for kind in model.kinds:
        worth = model.worth(kind, model.hand_size - len(kind.roles) - kind.materials, fill, False)
        table.append((worth.value(curve), kind.name, worth))
    for value, name, worth in sorted(table, reverse=True):
        parts = by_count(worth.board, chances)
        print(f"   {name:47s} {sum(worth.board):6.1f} " + " ".join(f"{part:5.0f}" for part in parts)
              + f" {sum(worth.kept):5.2f} {value:6.1f}")


def label(core: str, choice: Mapping[str, int], build: Sequence[int]) -> str:
    return f"{core:14s} " + " ".join(f"{copies:>3d}" for copies in choice.values()) + f" {build[-1]:>4d}"


def print_lists(lists: Sequence[tuple], numbers: Sequence[ListNumbers], chances: Sequence[float],
                config: Mapping, counted: str, top: int) -> None:
    varied = list(config["vary"])
    order = sorted(range(len(lists)), key=lambda index: -numbers[index].value)
    rank = {index: place for place, index in enumerate(order, 1)}
    as_is = [index for index, (core, choice, _) in enumerate(lists)
             if all(config["cores"][core][name] == copies for name, copies in choice.items())]
    print(f"\n4. LISTS with kept cards counted at {counted}: {len(lists)} lists, {config['deck_size']} cards. Copies of "
          + ", ".join(varied) + "; non-engine cards (NE)."
          "\n   Value = board + points for cards kept. Then the board given the opponent holds 0, 1, 2, 3+.")
    print(f"   {'rank':>4s} {'core':14s} " + " ".join(f"{name[:3]:>3s}" for name in varied)
          + f" {'NE':>4s} {'value':>6s} {'board':>6s} {'kept':>5s}   {'0':>4s} {'1':>4s} {'2':>4s} {'3+':>4s}")

    def line(index: int) -> str:
        core, choice, build = lists[index]
        number = numbers[index]
        return (f"   {rank[index]:4d} {label(core, choice, build)} {number.value:6.1f} {sum(number.board):6.1f} "
                f"{sum(number.kept):5.2f}   "
                + " ".join(f"{part:4.0f}" for part in by_count(number.board, chances)))

    for index in order[:top]:
        print(line(index))
    print("   ...")
    for index in order[-3:]:
        print(line(index))
    print("   the cores as they are:")
    for index in as_is:
        print(line(index))
    kept_of_board = [sum(number.board[cards] / chances[cards] / (number.board[0] / chances[0])
                         for number in numbers) / len(numbers) for cards in range(len(chances))]
    print("   What a list keeps of its board with no hand trap when the opponent holds 0, 1, ... (mean over"
          " the lists): " + ", ".join(f"{share:.2f}" for share in kept_of_board))

    print("\n   WHAT EACH CARD DOES: mean value of a core's lists with that many copies (and how many lists)")
    for core in config["cores"]:
        members = [index for index, (name, _, _) in enumerate(lists) if name == core]
        print(f"   {core}: {len(members)} lists, mean {sum(numbers[i].value for i in members) / len(members):.1f}")
        for name in varied:
            bits = []
            for copies in config["vary"][name]:
                chosen = [numbers[i].value for i in members if lists[i][1][name] == copies]
                if chosen:
                    bits.append(f"{copies}: {sum(chosen) / len(chosen):.1f} ({len(chosen)})")
            print(f"      {name:24s} " + "   ".join(bits))

    shown = as_is + [order[0]]
    print("\n   HOW OFTEN each list opens a hand valued as each kind: " + "; ".join(
        f"({place}) {'the best list' if index == order[0] else lists[index][0] + ' as it is'}"
        for place, index in enumerate(shown, 1)))
    names = sorted({name for index in shown for name in numbers[index].kinds},
                   key=lambda name: (-numbers[order[0]].kinds.get(name, 0.0), name))
    for name in names:
        print(f"   {name:47s} " + " ".join(f"{numbers[index].kinds.get(name, 0.0):6.1%}" for index in shown))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--config", required=True, help="A hand-kinds file (config/*_hand_kinds.json)")
    parser.add_argument("--space", required=True, help="The build-space file (config/*_build_space.json)")
    parser.add_argument("--scores", nargs="+", required=True, help="Result files of score_hand_traps.py")
    parser.add_argument("--scores-more", nargs="+", default=[],
                        help="The same hands scored on decks holding the config's 'more_copies' of its card; "
                             "lists with that many are valued from these")
    parser.add_argument("--pairs", nargs="+", required=True,
                        help="Result files with hands scored against two cards, for the second-hit share")
    parser.add_argument("--draws", nargs="+", required=True,
                        help="Result files with hands scored against the card that draws")
    parser.add_argument("--draw-price", type=float, default=50, help="The price a draw was scored at (default: 50)")
    parser.add_argument("--kept", type=float, default=25,
                        help="Points a non-engine card in hand was scored at in the result files (default: 25)")
    parser.add_argument("--headline", default="25",
                        help="The weight or curve the main tables are printed at (default: 25)")
    parser.add_argument("--curve", action="append", default=[], metavar="NAME=P0,P1,...",
                        help="A curve to compare as well: what 0, 1, ... kept cards are worth (repeatable)")
    parser.add_argument("--weights", default="10,15,20,25,35,50",
                        help="Weights to compare (default: 10,15,20,25,35,50)")
    parser.add_argument("--second-hits", default="0,1",
                        help="Second-hit shares to compare with the measured one (default: 0,1)")
    parser.add_argument("--read", choices=("blind", "aware", "expected"), default="blind",
                        help="Which number of each scored hand to count with: blind, the hand's best line hit by "
                             "the card (default); aware, the best of its lines once hit, as if the player knew "
                             "the card was there; expected, the one line worth most over everything the opponent "
                             "may hold, taken without knowing what they do hold")
    parser.add_argument("--non-engine", default="",
                        help="Count only the lists with these numbers of non-engine cards, e.g. 17,19 "
                             "(to compare engines at the same number of hand traps)")
    parser.add_argument("--top", type=int, default=12, help="Lists to print from the top (default: 12)")
    args = parser.parse_args()

    config = json.loads(Path(args.config).read_text())
    space_file = json.loads(Path(args.space).read_text())
    space = Space.from_file(space_file)
    opponent = config["opponent"]
    order = space_file["non_engine_fill"]
    monsters = monsters_among([name for name in space.types if name != BLANK] + sorted(set(order)), CDB_PATH)
    classes = card_classes(space, config, monsters)
    kinds = [Kind.from_file(kind) for kind in config["kinds"]]
    cards: dict[str, int] = {}
    for card, copies in opponent["cards"].items():
        name = opponent["same_as"].get(card, card)
        cards[name] = cards.get(name, 0) + copies
    monster_roles = tuple(role for role, names in config["roles"].items() if all(n in monsters for n in names))

    against = opponents_of([*args.scores, *args.scores_more, *args.pairs])
    if len(against) > 1:
        raise SystemExit("The result files mix the two opponents (score_hand_traps.py --opponent); count them apart")
    more = config.get("more_copies")
    if args.scores_more and not more:
        raise SystemExit("--scores-more needs 'more_copies' in the hand-kinds file")

    scored = measurements(args.scores, classes, config, args.kept, args.read)
    rows = kind_rows(kinds, scored)
    scored_more = measurements(args.scores_more, classes, config, args.kept, args.read)
    rows_more = kind_rows(kinds, scored_more) if scored_more else rows
    second_hit, as_scored, pair_hands, pairs = second_hit_share(args.pairs, args.kept, config, args.read)
    unanswered, draw_hands = unanswered_draws_share(args.draws, opponent["draws"], args.draw_price, args.kept)

    def model_with(share: float, more_copies: bool = False) -> Model:
        return Model(kinds=kinds, rows=rows_more if more_copies else rows, opponent=cards,
                     deck_size=opponent["deck_size"],
                     draws=opponent["draws"], second_hit=share, unanswered_draws=unanswered,
                     monster_roles=monster_roles, hand_size=opponent["hand_size"],
                     one_a_turn=frozenset(opponent.get("one_a_turn", [])))

    model = model_with(second_hit)
    print(f"Opponent: {'each hand trap at its first good chance' if against == {'first'} else 'each hand trap at the point worst for us'}"
          f"; {sum(1 for column in next(iter(rows.values())) if ' + ' in column)} sets of cards scored for the first kind\n")
    print(f"{len(scored)} scored hands read from {len(args.scores)} files; "
          f"{sum(1 for m in scored if any(k.is_exactly(m.hand) for k in kinds))} are exactly one of the "
          f"{len(kinds)} kinds\n")
    print_kinds(model, config, args.read)
    if args.read == "expected":
        chances = set_chances(config)
        taken = [(record, expected_line(record, chances, opponent, args.kept))
                 for path in args.scores for record in json.loads(Path(path).read_text()) if "best_line" in record]
        other = [(record, guide) for record, guide in taken
                 if on_line(record, None, guide, args.kept) != reader.unhit(record, args.kept)]
        given_up = [reader.unhit(record, args.kept)[0] - on_line(record, None, guide, args.kept)[0]
                    for record, guide in other]
        print(f"\n   THE LINE TAKEN is not the hand's best line with no hand trap in {len(other)} of {len(taken)} hands"
              + (f"; it gives up {sum(given_up) / len(given_up):.0f} of the total on average there "
                 f"(most {max(given_up):.0f})" if other else ""))
    if scored_more:
        print(f"\n   WITH {more['from']} OR MORE {more['card']} in the list ({len(scored_more)} scored hands, "
              f"{len(args.scores_more)} files):")
        print_kinds(model_with(second_hit, True), config, args.read)
    print(f"\n2. SHARES\n   A further hand trap leaves {second_hit:.2f} of what the worst set one card smaller left "
          f"({pair_hands} hands, {pairs} sets of cards;\n   {as_scored:.2f} as scored, before holding a set to"
          f" no more than the worst set inside it; applied once for each hand trap\n   beyond the largest set "
          f"scored. Further copies of {', '.join(reader.label(c) for c in opponent.get('one_a_turn', [])) or 'no card'}"
          f" count for nothing)."
          f"\n   {reader.label(opponent['draws'])} not answered leaves {unanswered:.2f} of the board "
          f"({draw_hands} hands at {args.draw_price:g} a draw, the price taken off)."
          f"\n   Answered by our {reader.label(opponent['answer'])}, it leaves the board and costs that card.")

    curves = {f"{float(weight):g}": linear(float(weight), opponent["hand_size"])
              for weight in args.weights.split(",")}
    for given in args.curve:
        name, _, points = given.partition("=")
        curves[name] = tuple(float(point) for point in points.split(","))
        if len(curves[name]) != opponent["hand_size"] + 1:
            raise SystemExit(f"--curve {name}: {opponent['hand_size'] + 1} numbers wanted")
    if args.headline not in curves:
        raise SystemExit(f"--headline {args.headline} is not one of {list(curves)}")
    print("\n   KEPT CARDS are counted at: " + "; ".join(
        f"{name}: " + " ".join(f"{point:g}" for point in points) for name, points in curves.items())
          + "\n   (what 0, 1, ... kept non-engine cards are worth)")

    lists = lists_of(space, config, [int(count) for count in args.non_engine.split(",") if count])
    if not lists:
        raise SystemExit("No list is inside the build space")
    fills = [fill_of(build[-1], order, opponent["answer"], monsters) for _, _, build in lists]
    reference = next((fill for (core, choice, _), fill in zip(lists, fills)
                     if all(config["cores"][core][n] == c for n, c in choice.items()) and core == list(config["cores"])[-1]), fills[0])
    print_kind_worth(model, reference, args.headline, curves[args.headline])

    class_list = [classes.get(name) for name in space.types]

    def holds_more(core: str, choice: Mapping[str, int]) -> bool:
        """Whether a list holds the copies from which the --scores-more hands stand for it."""
        return bool(scored_more) and {**config["cores"][core], **choice}.get(more["card"], 0) >= more["from"]

    def all_numbers(m: Model, m_more: Model) -> list[dict[str, ListNumbers]]:
        return [list_numbers(m_more if holds_more(core, choice) else m, class_list, build, fill, curves,
                             config["starting_roles"])
                for (core, choice, build), fill in zip(lists, fills)]

    measured = all_numbers(model, model_with(second_hit, True))
    print_lists(lists, [numbers[args.headline] for numbers in measured], model.chances(), config,
                args.headline, args.top)

    print_one_more_copy(lists, measured, config, list(curves))

    print("\n5. HOW THE RANKING MOVES with the points for a kept card and the second-hit share"
          f"\n   (the measured share is {second_hit:.2f}; 0 = a second hand trap takes everything, 1 = it takes"
          " nothing more).\n   The best list, its lead over each core as it is, and where the best list of"
          f" the main table\n   ({args.headline}, measured share) then ranks.")
    varied = list(config["vary"])
    head = order_of(measured, args.headline)[0]
    as_is = [index for index, (core, choice, _) in enumerate(lists)
             if all(config["cores"][core][name] == copies for name, copies in choice.items())]
    print(f"   {'kept':>6s} {'share':>5s}  {'core':14s} " + " ".join(f"{name[:3]:>3s}" for name in varied)
          + f" {'NE':>4s} {'value':>6s}  " + "  ".join(f"{'over ' + lists[i][0]:>20s}" for i in as_is)
          + "  main best ranks")
    for share in [second_hit, *(float(value) for value in args.second_hits.split(",") if value)]:
        numbers = measured if share == second_hit else all_numbers(model_with(share), model_with(share, True))
        for weight in curves:
            ranked = order_of(numbers, weight)
            best = ranked[0]
            core, choice, build = lists[best]
            print(f"   {weight:>6s} {share:5.2f}  {label(core, choice, build)} {numbers[best][weight].value:6.1f}  "
                  + "  ".join(f"{numbers[best][weight].value - numbers[i][weight].value:20.1f}" for i in as_is)
                  + f"  {ranked.index(head) + 1:4d}")
    return 0


def print_one_more_copy(lists: Sequence[tuple], numbers: Sequence[Mapping[str, ListNumbers]],
                        config: Mapping, weights: Sequence[str]) -> None:
    """What one more copy of each varied card is worth at each weight, and the cores against each other."""
    varied = list(config["vary"])
    where = {(core, tuple(choice.values())): index for index, (core, choice, _) in enumerate(lists)}

    def mean_gain(pairs: Sequence[tuple[int, int]], weight: str) -> float:
        return sum(numbers[more][weight].value - numbers[fewer][weight].value
                   for fewer, more in pairs) / len(pairs)

    print("\n   ONE MORE COPY in place of a non-engine card: mean change in value over the pairs of lists"
          "\n   that differ by that copy alone (pairs), at each number of points for a kept card")
    print(f"   {'':14s} {'':30s} {'pairs':>5s} " + " ".join(f"{weight:>6s}" for weight in weights))
    for core in config["cores"]:
        for position, name in enumerate(varied):
            for copies in config["vary"][name][1:]:
                pairs = []
                for (other, choice), index in where.items():
                    fewer = (*choice[:position], copies - 1, *choice[position + 1:])
                    if other == core and choice[position] == copies and (core, fewer) in where:
                        pairs.append((where[(core, fewer)], index))
                if pairs:
                    step = f"{name}, copy {copies}"
                    print(f"   {core:14s} {step:30s} {len(pairs):5d} "
                          + " ".join(f"{mean_gain(pairs, weight):+6.1f}" for weight in weights))
    if len(config["cores"]) != 2:
        return
    first, second = list(config["cores"])
    pairs = [(index, where[(second, choice)]) for (core, choice), index in where.items()
             if core == first and (second, choice) in where]
    if pairs:
        changes = ", ".join(f"{config['cores'][second][name] - copies:+d} {name}"
                            for name, copies in config["cores"][first].items()
                            if name not in varied and config["cores"][second][name] != copies)
        print(f"   The {second} core in place of the {first} core, the varied cards the same ({changes},"
              f"\n   for as many non-engine cards):"
              f"\n   {'':45s} {len(pairs):5d} " + " ".join(f"{mean_gain(pairs, weight):+6.1f}" for weight in weights))


def order_of(numbers: Sequence[Mapping[str, ListNumbers]], weight: str) -> list[int]:
    """List indices, best value first at this weight."""
    return sorted(range(len(numbers)), key=lambda index: -numbers[index][weight].value)


if __name__ == "__main__":
    raise SystemExit(main())
