#!/usr/bin/env python3
"""How the builds in a build-test directory compare on the deals scored so far.

Reads what scripts/deal_build_hands.py and scripts/run_build_test.py wrote. Prints
each build over its scored deals, then each build against --base deal by deal, over
the deals both have a result for. Boards are without the points for cards kept in
hand. Every score is a board the engine reached, so a lower bound for the hand.

Numbers are given as average ± standard error. A difference smaller than about
twice its error is not a difference this run can see.

No engine is needed, and it can be run while the test is still going.

Usage:
    python scripts/summarize_build_test.py --dir results/toon_chimera_build_test
    python scripts/summarize_build_test.py --dir results/toon_chimera_build_test --base apprentice
"""

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from ygo_combo.build_test import dealt_hand_name, paired_difference, summarize  # noqa: E402

MEASURES = [("brick", "Bricks", 100, "%"), ("board", "Board", 1, ""),
            ("brick_after_hand_trap", "Bricks after hand trap", 100, "%"),
            ("board_after_hand_trap", "Board after hand trap", 1, ""),
            ("kept", "Non-engine kept", 1, "")]


def load(directory: Path, build: str) -> tuple:
    """(deck file, name of each deal in order, results, hands given up on) of one build."""
    deck = json.loads((directory / f"{build}.deck.json").read_text())
    names = deck["card_names"]
    labels = [dealt_hand_name(names[code] for code in row.split(","))
              for row in (directory / f"{build}.hands.txt").read_text().splitlines() if row.strip()]
    results_path = directory / f"{build}.results.json"
    failed_path = directory / f"{build}.results.failed.json"
    results = json.loads(results_path.read_text()) if results_path.exists() else {}
    failed = json.loads(failed_path.read_text()) if failed_path.exists() else {}
    return deck, labels, results, failed


def cell(value: tuple, scale: float, unit: str, signed: bool = False) -> str:
    mean, error = value
    return f"{mean * scale:{'+' if signed else ''}.1f}{unit} ± {error * scale:.1f}"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--dir", required=True, help="Directory written by deal_build_hands.py")
    parser.add_argument("--base", default="imported", help="Build the others are set against (default: imported)")
    parser.add_argument("--json", help="Also write the numbers to this file")
    args = parser.parse_args()

    directory = Path(args.dir)
    builds = sorted(path.name[:-len(".deck.json")] for path in directory.glob("*.deck.json"))
    loaded = {build: load(directory, build) for build in builds}
    # Compare builds over the same deals: the longest run of deals from the first
    # that every build has an answer for (a result or a hand given up on)
    common = 0
    for deal in zip(*[[label in results or label in failed for label in labels]
                      for _, labels, results, failed in loaded.values()]):
        if not all(deal):
            break
        common += 1

    report = {"deals_compared": common, "builds": {}, "against": {args.base: {}}}
    print(f"Deals every build has scored: {common}\n")
    print("| Build | Cards | Deals scored | Gave up | " + " | ".join(title for _, title, _, _ in MEASURES) + " |")
    print("|---|---|---|---|" + "---|" * len(MEASURES))
    for build, (deck, labels, results, failed) in loaded.items():
        summary = summarize(labels[:common], results)
        gave_up = sum(1 for label in labels[:common] if label in failed)
        report["builds"][build] = {**summary, "cards": len(deck["main_deck"]), "gave_up": gave_up,
                                   "changes": deck.get("changes", {})}
        print(f"| {build} | {len(deck['main_deck'])} | {summary['scored']} | {gave_up} | " + " | ".join(
            cell(summary[key], scale, unit) if key in summary else "" for key, _, scale, unit in MEASURES) + " |")

    if args.base in loaded:
        _, base_labels, base_results, _ = loaded[args.base]
        print(f"\nAgainst {args.base}, deal by deal (the build's number less {args.base}'s):\n")
        print("| Build | Deals compared | Deals where the hands differ | "
              + " | ".join(title for _, title, _, _ in MEASURES) + " |")
        print("|---|---|---|" + "---|" * len(MEASURES))
        for build, (deck, labels, results, _) in loaded.items():
            if build == args.base or len(deck["main_deck"]) != len(loaded[args.base][0]["main_deck"]):
                continue
            difference = paired_difference(labels[:common], results, base_labels[:common], base_results)
            report["against"][args.base][build] = difference
            print(f"| {build} | {difference['deals']} | {difference['differing']} | " + " | ".join(
                cell(difference[key], scale, unit, signed=True) if key in difference else ""
                for key, _, scale, unit in MEASURES) + " |")

    if args.json:
        Path(args.json).write_text(json.dumps(report, indent=1) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
