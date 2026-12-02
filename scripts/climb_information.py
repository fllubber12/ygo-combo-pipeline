#!/usr/bin/env python3
"""What the hands a climb has scored say about scoring more of them. Scores nothing.

Reads a climb's scored hands (the same --dir and --known as scripts/climb_builds.py)
and a list of builds (a best.json that climb_builds.py --trap-chance wrote), and prints:

1. How much each scored hand added to what the hands inside it already said, by the
   number of engine cards in the hand.
2. How far apart two scorings of the same hand are, when it was scored with two
   different decks behind it, and whether a gain seen in one shows in the other.
3. Each build's value from hands of at most 1, 2 and 3 engine cards only.
4. How much each build's value could still rise if every hand left were scored.
5. How few scored hands decide most of each build's deals (a deal is given to the one
   scored hand worth most; the table may take its two numbers from two hands).
6. How the best non-engine count moves with the points for a card kept in hand.

Usage:
    python scripts/climb_information.py --dir results/toon_chimera_climb \\
        --builds config/toon_chimera_build_test.json \\
        --lists docs/research/toon_chimera/climb_best_2026-12-02.json --trap-chance 0.3376 \\
        --known docs/research/toon_chimera/ash_run_2026-12-01.json=config/toon_chimera_deck.json \\
        --known docs/research/toon_chimera/two_card_run_2026-12-01.json=config/toon_chimera_deck.json \\
        --known docs/research/toon_chimera/one_card_run_2026-12-01.json=config/toon_chimera_deck.json \\
        --known docs/research/toon_chimera/one_card_rerun_2026-12-01.json=config/toon_chimera_deck.json
"""

import argparse
import dataclasses
import json
import math
import random
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Optional

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import climb_builds  # noqa: E402
from ygo_combo.build_search import (  # noqa: E402
    HAND_SIZE, HandTable, Space, _deal, _scores, build_metrics, build_value, unmeasured_hands,
)
from ygo_combo.engine.interface import init_card_database  # noqa: E402


class Reader:
    """The scored hands, and the questions asked of them."""

    def __init__(self, space: Space, table: HandTable, trap_chance: float) -> None:
        self.space, self.table, self.chance = space, table, trap_chance

    def engine_cards(self, hand: tuple) -> int:
        return sum(card != self.space.blank for card in hand)

    def worth(self, scores: tuple) -> float:
        """A scored hand's part in a build's value: its score, the hand trap held part of the time."""
        score, after = scores
        return (1 - self.chance) * score + self.chance * (score if after is None else after)

    def inside(self, hand: tuple, context: tuple, most: int) -> list:
        """(worth, hand, context) of every scored hand inside this one with at most `most` engine cards."""
        found = []
        for part, swapped in self.table._hands_inside(hand, self.space.blank):
            if self.engine_cards(hand) - len(swapped) > most:
                continue
            behind = list(context)
            for card in swapped:
                if behind[card] < self.space.caps[card]:
                    behind[card] += 1
            measures, _ = self.table.nearest(part, tuple(behind))
            if measures is not None:
                found.append((self.worth(_scores(measures, self.table.kept_weight * len(swapped))), part,
                              tuple(behind)))
        return found

    def floor(self, hand: tuple, context: tuple, most: int = HAND_SIZE) -> Optional[float]:
        """What the hands inside this one say it is worth at least, as HandTable.value counts it:
        the best score and the best score after the hand trap, each from whichever hand has it."""
        scores = []
        for _, part, behind in self.inside(hand, context, most):
            swapped = self.engine_cards(hand) - self.engine_cards(part)
            scores.append(_scores(self.table.nearest(part, behind)[0], self.table.kept_weight * swapped))
        if not scores:
            return None
        after = [score for _, score in scores if score is not None]
        return self.worth((max(score for score, _ in scores), max(after) if after else None))

    def decider(self, hand: tuple, context: tuple) -> tuple:
        """The scored hand and deck whose score a dealt hand is valued at."""
        found = self.inside(hand, context, HAND_SIZE)
        own, _ = self.table.nearest(hand, context)
        if own is not None:
            found.append((self.worth(_scores(own)), hand, context))
        _, decided_by, behind = max(found, key=lambda entry: (entry[0], -self.engine_cards(entry[1])))
        return decided_by, behind


def gains(reader: Reader) -> dict:
    """Section 1. Returns the mean gain by engine cards, used by section 4."""
    rows = defaultdict(list)
    for (hand, context), measures in reader.table.entries.items():
        cards = reader.engine_cards(hand)
        floor = reader.floor(hand, context, cards - 1)
        if floor is not None:
            rows[cards].append((reader.worth(_scores(measures)), floor,
                                [reader.floor(hand, context, min(most, cards - 1)) for most in (1, 2, 3)]))
    print("1. A scored hand against the hands inside it (same hand, some engine cards swapped for blanks)")
    print("   engine  hands   own   best inside, of at most 1 / 2 / 3 / any   beat it   mean gain"
          "   fell short   mean shortfall")
    mean_gain = {0: 0.0}
    for cards in sorted(rows):
        own = [row[0] for row in rows[cards]]
        floor = [row[1] for row in rows[cards]]
        limited = [statistics.mean(row[2][i] for row in rows[cards]) for i in range(3)]
        up = [max(0.0, a - b) for a, b in zip(own, floor)]
        down = [max(0.0, b - a) for a, b in zip(own, floor)]
        mean_gain[cards] = statistics.mean(up)
        print(f"   {cards:6d} {len(own):6d} {statistics.mean(own):6.1f}   "
              f"{limited[0]:6.1f} {limited[1]:6.1f} {limited[2]:6.1f} {statistics.mean(floor):6.1f}"
              f"   {sum(g > 1 for g in up) / len(up):7.0%} {statistics.mean(up):11.1f}"
              f" {sum(s > 1 for s in down) / len(down):12.0%} {statistics.mean(down):16.1f}")
    return mean_gain


def repeats(reader: Reader) -> None:
    """Section 2."""
    table = reader.table
    print("\n2. The same hand scored with two different decks behind it")
    print("   engine  hands   median apart   mean apart   identical | of those that gained over 10 on"
          " one scoring: that gain, the other scoring's gain")
    for cards in range(1, HAND_SIZE):
        apart, gained = [], []
        for hand, contexts in table.contexts.items():
            if reader.engine_cards(hand) != cards or len(contexts) < 2:
                continue
            first, second = (reader.worth(_scores(table.entries[(hand, context)])) for context in contexts[:2])
            apart.append(abs(first - second))
            floors = [reader.floor(hand, context, cards - 1) for context in contexts[:2]]
            if None not in floors:
                one, other = first - floors[0], second - floors[1]
                gained += [pair for pair in ((one, other), (other, one)) if pair[0] > 10]
        if not apart:
            continue
        again = (f"{statistics.mean(g for g, _ in gained):5.1f}, {statistics.mean(o for _, o in gained):5.1f}"
                 f" (n={len(gained)})" if gained else "none")
        print(f"   {cards:6d} {len(apart):6d} {statistics.median(apart):14.0f} {statistics.mean(apart):12.0f}"
              f" {sum(a < 1 for a in apart) / len(apart):11.0%} | {again}")


def small_hands_only(reader: Reader, lists: list) -> None:
    """Section 3."""
    limits = (1, 2, 3, HAND_SIZE)
    tables = {}
    for most in limits:
        tables[most] = HandTable(reader.table.kept_weight)
        for (hand, context), measures in reader.table.entries.items():
            if reader.engine_cards(hand) <= most:
                tables[most].add(hand, context, measures)
    print("\n3. Each list's value from hands of at most k engine cards only (lead over the first list in brackets)")
    print("   list            " + "".join(f"k<={most} ({len(tables[most])} hands)".rjust(24) for most in limits))
    first = None
    for name, build in lists:
        values = [build_value(build_metrics(reader.space, build, tables[most]), reader.chance) for most in limits]
        first = first or values
        print(f"   {name:15s} " + "".join(f"{value:15.1f} ({value - base:+5.1f})" for value, base in zip(values, first)))


def what_is_left(reader: Reader, lists: list, mean_gain: dict) -> None:
    """Section 4."""
    print("\n4. What scoring more hands could still add to each list's value, if each unscored hand gained"
          " what the scored hands with as many engine cards gained on average")
    print("   list            deals unscored   hands unscored   all of them   the 1,500 likeliest   the 150 likeliest")
    for name, build in lists:
        left = sorted(unmeasured_hands(reader.space, build, reader.table), key=lambda entry: -entry[0])
        lifts = [chance * mean_gain[reader.engine_cards(hand)] for chance, hand, _ in left]
        print(f"   {name:15s} {sum(chance for chance, _, _ in left):14.0%} {len(left):16d} {sum(lifts):13.1f}"
              f" {sum(lifts[:1500]):21.1f} {sum(lifts[:150]):19.1f}")


def deciding_hands(reader: Reader, lists: list) -> None:
    """Section 5."""
    shares = {}
    for name, build in lists:
        total = math.comb(sum(build), HAND_SIZE)
        share = Counter()
        for hand, _, ways in _deal(build, reader.space.caps):
            share[reader.decider(hand, reader.space.context(build, hand))] += ways / total
        shares[name] = share
    print("\n5. The scored hands (hand and deck behind it) that the lists' deals are valued at")
    for level in (0.5, 0.8, 0.9):
        union, counts = set(), []
        for share in shares.values():
            covered, count = 0.0, 0
            for key, chance in share.most_common():
                covered, count = covered + chance, count + 1
                union.add(key)
                if covered >= level:
                    break
            counts.append(count)
        by_cards = dict(sorted(Counter(reader.engine_cards(hand) for hand, _ in union).items()))
        print(f"   {level:.0%} of every list's deals: {min(counts)} to {max(counts)} hands a list, {len(union)}"
              f" over all the lists; by engine cards {by_cards}")
    everything = set().union(*(set(share) for share in shares.values()))
    print(f"   every deal: {len(everything)} of the {len(reader.table)} scored hands")
    print("   a 15-point error in each deciding hand, independent, shows in a list's value as: "
          + ", ".join(f"{name} {15 * sum(chance ** 2 for chance in share.values()) ** 0.5:.1f}"
                      for name, share in shares.items()))


def kept_weights(space: Space, directory: Path, known: list, lists: list, chance: float, weights: list) -> None:
    """Section 6. Searches the builds of the lists' own deck size for the best at each non-engine count."""
    size = sum(lists[1][1])
    narrowed = dataclasses.replace(space, min_size=size, max_size=size)
    base = lists[0][1]
    start = [build for _, build in lists]
    print(f"\n6. The best {size}-card list at each non-engine count, as the points for a kept non-engine card change")
    for weight in weights:
        table = climb_builds.load_table(narrowed, directory, known, weight)
        metrics, _, leaders = climb_builds.search_builds(narrowed, table, start, 1200, 14, random.Random(0), chance)
        values = {metrics[build]["non_engine"]: build_value(metrics[build], chance) for build in leaders}
        top = max(values.values())
        base_value = build_value(metrics.get(base) or build_metrics(space, base, table), chance)
        print(f"   {weight:g} points: best at {max(values, key=values.get)} non-engine ({top:.1f}, the first list"
              f" {base_value:.1f}); behind the best: "
              + " ".join(f"{count}:{values[count] - top:+.1f}" for count in sorted(values)), flush=True)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--dir", required=True, help="The climb's directory")
    parser.add_argument("--builds", required=True, help="The build-test JSON file the climb was run with")
    parser.add_argument("--lists", required=True, help="A best.json from climb_builds.py --trap-chance")
    parser.add_argument("--known", action="append", default=[], metavar="RESULTS=DECK",
                        help="Each earlier result file the climb was started with (repeatable)")
    parser.add_argument("--trap-chance", type=float, required=True, help="How often the opponent holds the hand trap")
    parser.add_argument("--kept-weights", default="15,25,35,50,75",
                        help="Points for a kept non-engine card to try in section 6 (default: 15,25,35,50,75)")
    args = parser.parse_args()

    if not init_card_database():
        raise SystemExit("Could not open cards.cdb")
    spec = json.loads(Path(args.builds).read_text())
    space = Space.from_file(json.loads(Path(spec["space"]).read_text()))
    known = [tuple(Path(part) for part in pair.split("=")) for pair in args.known]
    saved = json.loads(Path(args.lists).read_text())
    lists = [("base list", space.build(saved["base"]))] + [
        (f"{entry['non_engine']} non-engine", space.build(entry["build"]))
        for entry in sorted(saved["best"], key=lambda entry: -entry["non_engine"])]
    table = climb_builds.load_table(space, Path(args.dir), known)
    reader = Reader(space, table, args.trap_chance)
    print(f"{len(table)} scored hands; a kept non-engine card counts {table.kept_weight:g}; hand trap held "
          f"{args.trap_chance:.1%} of the time; {len(lists)} lists\n")

    mean_gain = gains(reader)
    repeats(reader)
    small_hands_only(reader, lists)
    what_is_left(reader, lists, mean_gain)
    deciding_hands(reader, lists)
    kept_weights(space, Path(args.dir), known, lists, args.trap_chance,
                 [float(weight) for weight in args.kept_weights.split(",")])
    return 0


if __name__ == "__main__":
    sys.exit(main())
