#!/usr/bin/env python3
"""Find the best line for one starting hand with the learning search.

Unlike run_pipeline.py, which tries every branch, this plays whole lines and learns
from the best ones, so it reaches long combo lines. See
src/ygo_combo/search/policy_search.py.

Usage:
    python scripts/find_line.py --deck config/toon_chimera_deck.json \\
        --evaluation config/toon_chimera_evaluation.json \\
        --hand "Funny Dark Rabbit,Ash Blossom & Joyous Spring,Mulcharmy Fuwalos,Droll & Lock Bird,Ghost Ogre & Snow Rabbit"

    # ... and what the opponent's Ash Blossom does to it at its worst point
    python scripts/find_line.py ... --hand-trap "Ash Blossom & Joyous Spring"
"""

import argparse
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from ygo_combo.engine import state  # noqa: E402
from ygo_combo.engine.duel_factory import load_deck_file, remove_hand_from_deck  # noqa: E402
from ygo_combo.engine.interface import get_card_db, init_card_database, load_library, set_lib  # noqa: E402
from ygo_combo.search.policy_search import IDLE_ACTIONS, Line, LinePlayer, Policy, PolicySearch  # noqa: E402


def resolve_card(text: str) -> int:
    """A passcode from a passcode or an exact card name in cards.cdb."""
    text = text.strip()
    if text.isdigit():
        return int(text)
    row = get_card_db().execute("SELECT id FROM texts WHERE name = ? ORDER BY id", (text,)).fetchone()
    if row is None:
        raise SystemExit(f"No card named {text!r} in cards.cdb")
    return int(row["id"])


def report(title: str, line: Line) -> dict:
    print(f"\n=== {title} ===")
    print(f"Board score {line.board_score:.0f} ({line.evaluation.get('tier', '-')}), "
          f"{len(line.steps)} actions, ended by {line.reason}")
    if line.interrupted:
        print(f"Opponent's hand trap used against: {line.interrupted.name} "
              f"(after {line.interrupted.step} actions)")
    for zone, names in line.end_board().items():
        if names and zone != "banished":
            print(f"  {zone:10s} {', '.join(names)}")
    return {"title": title, "board_score": line.board_score, "evaluation": line.evaluation,
            "reason": line.reason, "end_board": line.end_board(), "plays": line.plays(),
            "interrupted": line.interrupted.name if line.interrupted else None,
            "offers": [offer.name for offer in line.offers]}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--deck", required=True, help="Deck JSON file")
    parser.add_argument("--evaluation", required=True, help="The deck's board-scoring JSON")
    parser.add_argument("--hand", required=True, help="Five comma-separated card names or passcodes")
    parser.add_argument("--hand-trap", help="A card the opponent holds and uses once, at the worst point")
    parser.add_argument("--iterations", default="30,30",
                        help="Lines per level, innermost first (default: 30,30 = 900 lines)")
    parser.add_argument("--trap-iterations", default="20,10",
                        help="Lines per level for each continuation after the hand trap")
    parser.add_argument("--policy", help="Policy file to start from and save back to")
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--progress-weight", type=float, default=0.0,
                        help="Search bonus per card taken out of the Deck or Extra Deck (default: 0)")
    parser.add_argument("--waypoints",
                        help="Text file with one play of a known line per line, in order; the "
                             "search is rewarded for passing each (lines starting with # are ignored)")
    parser.add_argument("--save-line",
                        help="Write the best line's actions to this file for exact replay. With "
                             "--waypoints, the line is cut where the play of the last waypoint ends.")
    parser.add_argument("--show-line", action="store_true", help="Print every play of the line")
    parser.add_argument("--output", help="Write the result as JSON")
    args = parser.parse_args()

    if not init_card_database():
        raise SystemExit("Could not open cards.cdb")
    lib = load_library()
    set_lib(lib)
    state.use_evaluation_config(args.evaluation)

    main_deck, extra_deck = load_deck_file(args.deck)
    hand = [resolve_card(name) for name in args.hand.split(",")]
    hand_trap = resolve_card(args.hand_trap) if args.hand_trap else None
    policy_path = Path(args.policy) if args.policy else None
    policy = Policy.load(policy_path) if policy_path and policy_path.exists() else Policy()

    player = LinePlayer(lib, remove_hand_from_deck(main_deck, hand), extra_deck, hand, hand_trap)
    waypoints = []
    if args.waypoints:
        waypoints = [text.strip() for text in Path(args.waypoints).read_text().splitlines()
                     if text.strip() and not text.startswith("#")]
    search = PolicySearch(player, policy, seed=args.seed, progress_weight=args.progress_weight,
                          waypoints=waypoints)

    started = time.time()
    best = search.best_line([int(n) for n in args.iterations.split(",")])
    results = [report("Best line found", best)]
    if waypoints:
        from ygo_combo.search.policy_search import waypoints_reached
        reached = waypoints_reached(waypoints, best.descriptions())
        print(f"Waypoints passed: {reached} of {len(waypoints)}"
              + (f"; next would be: {waypoints[reached]}" if reached < len(waypoints) else ""))
    if args.show_line:
        for number, play in enumerate(best.plays(), 1):
            print(f"  {number:3d}. {play}")
    if args.save_line:
        count = None
        if waypoints:
            # Up to the next action from an open game state after the last waypoint
            passed, count = 0, len(best.steps)
            for index, step in enumerate(best.steps):
                if passed == len(waypoints) and step.action.action_type in IDLE_ACTIONS:
                    count = index
                    break
                if passed < len(waypoints) and waypoints[passed] in step.action.description:
                    passed += 1
        best.save_steps(Path(args.save_line), count)
        print(f"Saved {len(best.steps) if count is None else count} actions to {args.save_line}")

    if hand_trap:
        names = [offer.name for offer in best.offers]
        print(f"\nThe hand trap was offered {len(names)} times: {', '.join(names)}")
        worst = search.worst_interruption(best, [int(n) for n in args.trap_iterations.split(",")])
        if worst is None:
            print("It could not be used against this line.")
        else:
            results.append(report("Against the hand trap at its worst point", worst))
            if args.show_line:
                for number, play in enumerate(worst.plays(), 1):
                    print(f"  {number:3d}. {play}")

    print(f"\n{player.lines_played} lines played in {time.time() - started:.0f}s")
    if policy_path:
        search.policy.save(policy_path)
    if args.output:
        Path(args.output).write_text(json.dumps(results, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
