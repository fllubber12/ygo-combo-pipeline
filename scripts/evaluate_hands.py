#!/usr/bin/env python3
"""Score many starting hands of one deck with the learning search, learning as it goes.

For each hand the search runs unaided and once per known line (--guide, a waypoint
file from config/lines/), and the best board is kept. Every hand starts from the
same policy (--policy, or none).

Carrying what one hand taught over to the next (--teach) is off by default. Neither
setting is better on every hand. On the Toon Chimera one-card hands, after 19 hands had
each been added to a shared policy, Funny Dark Rabbit alone stopped at 19 of its line's
48 waypoints, where a fresh policy passed all 48; but that run (the earlier defaults,
--teach 3 --passes 2 --iterations 30,30) ended on better boards than today's defaults
for nine other hands, for the same number of lines played
(docs/research/toon_chimera/README.md). Scores from
runs with different settings can be combined by taking the higher one for each hand.

Every score is a board the engine actually reached, so it is a lower bound on what
the hand can do: a hand reported as weak may only not have been solved yet.

Usage:
    # Every card of the deck on its own, with four cards that do nothing
    python scripts/evaluate_hands.py --deck config/toon_chimera_deck.json \\
        --evaluation config/toon_chimera_evaluation.json --one-card \\
        --guide config/lines/toon_chimera_rabbit.txt --guide config/lines/toon_chimera_swordknight.txt \\
        --output results/toon_chimera_one_card.json

    # Every pair of cards
    python scripts/evaluate_hands.py ... --two-card --output results/toon_chimera_two_card.json

    # The same command with --resume picks up a run that was interrupted
    python scripts/evaluate_hands.py ... --two-card --output results/toon_chimera_two_card.json --resume
"""

import argparse
import itertools
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from ygo_combo.engine import state  # noqa: E402
from ygo_combo.engine.duel_factory import load_deck_file, remove_hand_from_deck  # noqa: E402
from ygo_combo.engine.interface import (  # noqa: E402
    get_card_db, get_card_name, init_card_database, load_library, set_lib,
)
from ygo_combo.search.policy_search import (  # noqa: E402
    LinePlayer, Policy, PolicySearch, waypoints_reached,
)


def resolve_card(text: str) -> int:
    """A passcode from a passcode or an exact card name in cards.cdb."""
    text = text.strip()
    if text.isdigit():
        return int(text)
    row = get_card_db().execute("SELECT id FROM texts WHERE name = ? ORDER BY id", (text,)).fetchone()
    if row is None:
        raise SystemExit(f"No card named {text!r} in cards.cdb")
    return int(row["id"])


def read_waypoints(path: str) -> list:
    rows = Path(path).read_text().splitlines()
    return [row.strip() for row in rows if row.strip() and not row.startswith("#")]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--deck", required=True, help="Deck JSON file")
    parser.add_argument("--evaluation", required=True, help="The deck's board-scoring JSON")
    parser.add_argument("--one-card", action="store_true", help="Each engine card with filler cards")
    parser.add_argument("--two-card", action="store_true", help="Each pair of engine cards with filler cards")
    parser.add_argument("--hands", help="Text file with one hand per line (five comma-separated cards)")
    parser.add_argument("--extra-cards", default="",
                        help="Comma-separated cards outside the decklist to include in --one-card/--two-card")
    parser.add_argument("--filler", default="Ash Blossom & Joyous Spring,Ash Blossom & Joyous Spring,"
                        "Ghost Ogre & Snow Rabbit,Ghost Ogre & Snow Rabbit",
                        help="Cards that fill a hand up to five (default: two Ash Blossom, two Ghost Ogre)")
    parser.add_argument("--guide", action="append", default=[], help="Waypoint file of a known line (repeatable)")
    parser.add_argument("--iterations", default="30,60", help="Lines per level for each search (default: 30,60)")
    parser.add_argument("--passes", type=int, default=1, help="Times to go over the hands (default: 1)")
    parser.add_argument("--teach", type=int, default=0,
                        help="How strongly a hand's best line is added to the policy for later hands "
                             "(default: 0, off; see the note above)")
    parser.add_argument("--policy", help="Policy file every hand starts from (saved back only with --teach)")
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--output", required=True, help="Result JSON, rewritten after every hand")
    parser.add_argument("--resume", action="store_true",
                        help="Keep the hands already in --output and score only the rest: for a long run "
                             "that was interrupted. Without --teach the result is the same as an "
                             "uninterrupted run, since every hand starts from the same policy and seed")
    args = parser.parse_args()

    if not init_card_database():
        raise SystemExit("Could not open cards.cdb")
    lib = load_library()
    set_lib(lib)
    state.use_evaluation_config(args.evaluation)
    main_deck, extra_deck = load_deck_file(args.deck)
    non_engine = state.get_non_engine_cards()
    filler = [resolve_card(name) for name in args.filler.split(",")]
    extra_cards = [resolve_card(name) for name in args.extra_cards.split(",") if name.strip()]

    engine = sorted({code for code in main_deck if code not in non_engine} | set(extra_cards))
    hands = []
    if args.one_card:
        hands += [[code] + filler[:4] for code in engine]
    if args.two_card:
        hands += [[a, b] + filler[:3] for a, b in itertools.combinations_with_replacement(engine, 2)
                  if a != b or (main_deck + extra_cards).count(a) >= 2 or a in extra_cards]
    if args.hands:
        hands += [[resolve_card(name) for name in row.split(",")]
                  for row in Path(args.hands).read_text().splitlines() if row.strip()]
    if not hands:
        raise SystemExit("No hands: use --one-card, --two-card or --hands")

    guides = {"unaided": []}
    guides.update({Path(path).stem: read_waypoints(path) for path in args.guide})
    iterations = [int(n) for n in args.iterations.split(",")]
    policy_path = Path(args.policy) if args.policy else None
    policy = Policy.load(policy_path) if policy_path and policy_path.exists() else Policy()
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)

    results = json.loads(output.read_text()) if args.resume and output.exists() else {}
    already_scored = set(results)
    if already_scored:
        print(f"resuming: {len(already_scored)} hands already in {output}", flush=True)
    started = time.time()
    for pass_number in range(1, args.passes + 1):
        for number, hand in enumerate(hands, 1):
            label = " + ".join(get_card_name(code) for code in hand if code not in filler) or "(filler only)"
            if pass_number == 1 and label in already_scored:
                continue
            # A deck holding fewer copies than the hand needs still gets the hand it was asked for
            deck = remove_hand_from_deck(main_deck, hand)
            best, best_guide = None, None
            # What each search reached, so a tie or a guided search that fell short of its
            # line can be told from the result file. On a tie the earlier search is kept.
            searches = {}
            for guide, waypoints in guides.items():
                search = PolicySearch(LinePlayer(lib, deck, extra_deck, hand), policy.copy(),
                                      seed=args.seed + pass_number, waypoints=waypoints)
                line = search.best_line(iterations)
                searches[guide] = {
                    "board_score": line.board_score if line.valid else None,
                    "waypoints_passed": waypoints_reached(waypoints, line.descriptions()),
                    "waypoints": len(waypoints),
                }
                if line.valid and (best is None or line.board_score > best.board_score):
                    best, best_guide = line, guide
            if best is None:
                continue
            previous = results.get(label)
            if previous is None or best.board_score > previous["board_score"]:
                results[label] = {
                    "hand": [get_card_name(code) for code in hand], "board_score": best.board_score,
                    "brick": best.is_brick, "found_by": best_guide, "pass": pass_number,
                    "searches": searches,
                    "evaluation": best.evaluation, "end_board": best.end_board(), "plays": best.plays(),
                    "kept_card_weight": state.get_score_weight("non_engine_in_hand"),
                }
            if not best.is_brick:
                for _ in range(args.teach):
                    policy = policy.adapted(best, 1.0)
            print(f"pass {pass_number} {number:3d}/{len(hands)} {label:55s} {results[label]['board_score']:5.0f} "
                  f"{'BRICK' if results[label]['brick'] else '     '} via {results[label]['found_by']:22s} "
                  f"[{time.time() - started:5.0f}s]", flush=True)
            output.write_text(json.dumps(results, indent=1))
            if policy_path and args.teach:
                policy.save(policy_path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
