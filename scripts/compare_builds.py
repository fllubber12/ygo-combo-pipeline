#!/usr/bin/env python3
"""Search the builds of a deck for the ones no other build beats.

Works from hand scores already measured by scripts/evaluate_hands.py; no engine is
needed. Starting from the decklist, it tries builds one change away from the best
ones found so far (a copy added, a copy cut, one card swapped for another), within
the limits of a build-space file, and keeps the builds that are not beaten on all
of: brick rate (lower is better), average board score (higher), non-engine cards
(more) and deck size (smaller).

See src/ygo_combo/build_analysis.py for what the numbers mean and where they are
only lower bounds.

Usage:
    python scripts/compare_builds.py --deck config/toon_chimera_deck.json \\
        --space config/toon_chimera_build_space.json \\
        --evaluation config/toon_chimera_evaluation.json \\
        --results results/toon_chimera_one_card.json --results results/toon_chimera_two_card.json \\
        --output results/toon_chimera_builds.json
"""

import argparse
import json
import random
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from ygo_combo.build_analysis import OutcomeTable, build_metrics, pareto_front  # noqa: E402

MAXIMIZE = ("mean_score", "non_engine")
MINIMIZE = ("brick_rate", "deck_size")


def neighbours(build: dict, space: dict, rng: random.Random, swaps: int) -> list:
    """Builds one change away: a copy added, a copy cut, or one card swapped for another."""
    limits, size = space["cards"], sum(build.values())
    can_add = [name for name in limits if build.get(name, 0) < limits[name]["max"]]
    can_cut = [name for name in limits if build.get(name, 0) > limits[name]["min"]]
    found = []
    if size < space["deck_size"]["max"]:
        found += [{**build, name: build.get(name, 0) + 1} for name in can_add]
    if size > space["deck_size"]["min"]:
        found += [{**build, name: build[name] - 1} for name in can_cut]
    pairs = [(cut, add) for cut in can_cut for add in can_add if cut != add]
    for cut, add in rng.sample(pairs, min(swaps, len(pairs))):
        found.append({**build, cut: build[cut] - 1, add: build.get(add, 0) + 1})
    return found


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--deck", required=True, help="Deck JSON file: the build to start from")
    parser.add_argument("--space", required=True, help="Build-space JSON: copies each card may run")
    parser.add_argument("--evaluation", required=True, help="The deck's board-scoring JSON")
    parser.add_argument("--results", action="append", required=True,
                        help="Hand scores from evaluate_hands.py (repeatable)")
    parser.add_argument("--filler", default="Ash Blossom & Joyous Spring,Ghost Ogre & Snow Rabbit",
                        help="Names of the cards that filled the scored hands")
    parser.add_argument("--samples", type=int, default=20000, help="Opening hands per build")
    parser.add_argument("--rounds", type=int, default=6, help="Rounds of trying neighbours of the best builds")
    parser.add_argument("--expand", type=int, default=12, help="Best builds whose neighbours are tried per round")
    parser.add_argument("--swaps", type=int, default=40, help="Random one-for-one swaps tried per build")
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--output", required=True, help="Result JSON")
    args = parser.parse_args()

    deck = json.loads(Path(args.deck).read_text())
    space = json.loads(Path(args.space).read_text())
    evaluation = json.loads(Path(args.evaluation).read_text())
    start = dict(Counter(deck["card_names"][str(code)] for code in deck["main_deck"]))
    non_engine = [name for name, limit in space["cards"].items() if limit["group"].startswith("non-engine")]
    table = OutcomeTable.from_results(
        [Path(path) for path in args.results], filler=[name.strip() for name in args.filler.split(",")],
        kept_card_weight=evaluation.get("score_weights", {}).get("non_engine_in_hand", 0))
    unknown = sorted(set(space["cards"]) - set(non_engine) - table.engine_cards())
    if unknown:
        print(f"No hand scores for: {', '.join(unknown)} (they count as doing nothing)")

    rng = random.Random(args.seed)
    measured = {}

    def measure(build: dict) -> None:
        key = tuple(sorted((name, copies) for name, copies in build.items() if copies))
        if key in measured:
            return
        row = build_metrics(dict(key), table, non_engine, samples=args.samples, seed=args.seed)
        # Sampling noise must not decide which build beats which
        row["brick_rate"] = round(row["brick_rate"], 2)
        row["mean_score"] = round(row["mean_score"] / 5) * 5
        measured[key] = {**row, "build": dict(key), "is_start": dict(key) == start}

    def front() -> list:
        return pareto_front(list(measured.values()), maximize=MAXIMIZE, minimize=MINIMIZE)

    measure(start)
    expanded = set()
    for round_number in range(1, args.rounds + 1):
        best = sorted(front(), key=lambda row: (row["brick_rate"], -row["mean_score"], row["deck_size"]))
        todo = [row for row in best if id(row) not in expanded][:args.expand]
        if not todo:
            break
        for row in todo:
            expanded.add(id(row))
            for build in neighbours(row["build"], space, rng, args.swaps):
                measure(build)
        print(f"round {round_number}: {len(measured)} builds measured, {len(front())} not beaten", flush=True)

    result = sorted(front(), key=lambda row: (row["deck_size"], row["brick_rate"], -row["mean_score"]))
    start_row = next(row for row in measured.values() if row["is_start"])
    Path(args.output).parent.mkdir(parents=True, exist_ok=True)
    Path(args.output).write_text(json.dumps({"start": start_row, "front": result}, indent=1))

    def show(row: dict) -> str:
        changes = {name: row["build"].get(name, 0) - start.get(name, 0)
                   for name in sorted(set(row["build"]) | set(start))}
        text = ", ".join(f"{delta:+d} {name}" for name, delta in changes.items() if delta) or "(the starting build)"
        return (f"{row['deck_size']:3d} cards  bricks {row['brick_rate']:.0%}  board {row['mean_score']:4.0f}  "
                f"non-engine {row['non_engine']:2d}  {text}")

    print(f"\nStart: {show(start_row)}")
    print(f"Builds not beaten ({len(result)}):")
    for row in result[:40]:
        print("  " + show(row))
    if len(result) > 40:
        print(f"  ... and {len(result) - 40} more in {args.output}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
