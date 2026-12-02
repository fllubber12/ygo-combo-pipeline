#!/usr/bin/env python3
"""Write the deck file and the dealt opening hands of each build in a build-test file.

A build-test file (config/*_build_test.json) lists builds as changes from a base
decklist. For each build this writes, into --output-dir:

    <build>.deck.json    the build's decklist, for evaluate_hands.py --deck
    <build>.hands.txt    one dealt five-card hand per line, for evaluate_hands.py --hands

Builds of the same size are dealt from the same places in their lists, so deal N of
one build is deal N of another with only the changed cards different
(src/ygo_combo/build_test.py). Dealing more hands later keeps the earlier ones.

Needs cards.cdb for card names; no engine.

Usage:
    python scripts/deal_build_hands.py --builds config/toon_chimera_build_test.json \\
        --deals 2000 --output-dir results/toon_chimera_build_test
"""

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from ygo_combo.build_test import build_deck, check_build, deal_positions, hand_at  # noqa: E402
from ygo_combo.engine.duel_factory import load_deck_file  # noqa: E402
from ygo_combo.engine.interface import get_card_db, get_card_name, init_card_database  # noqa: E402


def passcode(name: str) -> int:
    """The passcode of an exact card name in cards.cdb (the lowest, if it has several)."""
    row = get_card_db().execute("SELECT id FROM texts WHERE name = ? ORDER BY id", (name,)).fetchone()
    if row is None:
        raise SystemExit(f"No card named {name!r} in cards.cdb")
    return int(row["id"])


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--builds", required=True, help="Build-test JSON file")
    parser.add_argument("--deals", type=int, default=2000, help="Hands to deal for each build (default: 2000)")
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--output-dir", required=True, help="Directory for the deck and hand files")
    args = parser.parse_args()

    if not init_card_database():
        raise SystemExit("Could not open cards.cdb")
    spec = json.loads(Path(args.builds).read_text())
    base_main, extra_deck = load_deck_file(Path(spec["base"]))
    space = json.loads(Path(spec["space"]).read_text()) if spec.get("space") else None
    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    failed = False
    for name, build in spec["builds"].items():
        deck = build_deck(base_main, {passcode(card): change for card, change in build["changes"].items()})
        names = {code: get_card_name(code) for code in set(deck) | set(extra_deck)}
        problems = check_build(deck, names, space) if space else []
        if problems:
            failed = True
            print(f"{name}: NOT ALLOWED by {spec['space']}: " + "; ".join(problems))
            continue
        (output_dir / f"{name}.deck.json").write_text(json.dumps({
            "name": name, "about": build.get("about", ""), "base": spec["base"],
            "changes": build["changes"], "main_deck": deck, "extra_deck": extra_deck,
            "card_names": {str(code): names[code] for code in sorted(names)},
        }, indent=2) + "\n")
        hands = [hand_at(deck, places) for places in deal_positions(len(deck), args.deals, args.seed)]
        (output_dir / f"{name}.hands.txt").write_text(
            "".join(",".join(str(code) for code in hand) + "\n" for hand in hands))
        distinct = len({tuple(hand) for hand in hands})
        changed = ", ".join(f"{change:+d} {card}" for card, change in build["changes"].items()) or "no changes"
        print(f"{name}: {len(deck)} cards ({changed}); {args.deals} deals, {distinct} different hands")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
