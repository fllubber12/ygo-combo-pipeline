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

    # Several hands at once, one engine process each (not with --teach)
    python scripts/evaluate_hands.py ... --two-card --output results/toon_chimera_two_card.json --workers 4

    # Also score each hand's best line against one Ash Blossom from the opponent
    python scripts/evaluate_hands.py ... --one-card --hand-trap "Ash Blossom & Joyous Spring" \\
        --output results/toon_chimera_one_card_ash.json
"""

import argparse
import itertools
import json
import multiprocessing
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


# What a process needs to score a hand; filled in by load_engine in each process
ENGINE: dict = {}


def load_engine(deck_path: str, evaluation_path: str, filler: list, guides: dict, iterations: list,
                hand_trap: int | None = None, trap_iterations: tuple = ()) -> None:
    """Load the engine, card database, deck and scoring into this process.

    Every process that plays duels needs its own, so this is also the worker
    initializer for --workers.
    """
    if not init_card_database():
        raise SystemExit("Could not open cards.cdb")
    lib = load_library()
    set_lib(lib)
    state.use_evaluation_config(evaluation_path)
    main_deck, extra_deck = load_deck_file(deck_path)
    ENGINE.update(lib=lib, main_deck=main_deck, extra_deck=extra_deck, filler=filler,
                  guides=guides, iterations=iterations, hand_trap=hand_trap,
                  trap_iterations=list(trap_iterations))


def hand_label(hand: list) -> str:
    """The hand's name in the results: its cards other than the filler."""
    filler = ENGINE["filler"]
    return " + ".join(get_card_name(code) for code in hand if code not in filler) or "(filler only)"


def score_hand(hand: list, policy: Policy, seed: int) -> tuple:
    """Search one hand unaided and once per known line.

    With an opponent's hand trap, the best line is then scored again with the hand
    trap used at the point that hurts most ("against_hand_trap" in the record, null
    if the engine never offered the hand trap during the line). The player follows
    their best line without knowing about the hand trap and recovers from wherever
    it lands (PolicySearch.worst_interruption).

    Returns:
        (record, line): the result-file entry of the best board and the line that
        reached it, or (None, None) if no search finished a line.
    """
    lib, extra_deck = ENGINE["lib"], ENGINE["extra_deck"]
    # A deck holding fewer copies than the hand needs still gets the hand it was asked for
    deck = remove_hand_from_deck(ENGINE["main_deck"], hand)
    hand_trap = ENGINE["hand_trap"]
    best, best_guide, best_search = None, None, None
    # What each search reached, so a tie or a guided search that fell short of its
    # line can be told from the result file. On a tie the earlier search is kept.
    searches = {}
    # One player for all of the hand's searches: what one search has played, the
    # next does not have to play again (LinePlayer.memory)
    player = LinePlayer(lib, deck, extra_deck, hand, hand_trap)
    for guide, waypoints in ENGINE["guides"].items():
        search = PolicySearch(player, policy.copy(), seed=seed, waypoints=waypoints)
        line = search.best_line(ENGINE["iterations"])
        searches[guide] = {
            "board_score": line.board_score if line.valid else None,
            "waypoints_passed": waypoints_reached(waypoints, line.descriptions()),
            "waypoints": len(waypoints),
        }
        if line.valid and (best is None or line.board_score > best.board_score):
            best, best_guide, best_search = line, guide, search
    if best is None:
        return None, None
    record = {
        "hand": [get_card_name(code) for code in hand], "board_score": best.board_score,
        "brick": best.is_brick, "found_by": best_guide, "searches": searches,
        "evaluation": best.evaluation, "end_board": best.end_board(), "plays": best.plays(),
        "kept_card_weight": state.get_score_weight("non_engine_in_hand"),
    }
    if hand_trap is not None:
        record["hand_trap"] = get_card_name(hand_trap)
        record["hand_trap_offers"] = [offer.name for offer in best.offers]
        worst = best_search.worst_interruption(best, ENGINE["trap_iterations"])
        record["against_hand_trap"] = None if worst is None else {
            "board_score": worst.board_score, "brick": worst.is_brick,
            "used_against": worst.interrupted.name, "after_actions": worst.interrupted.step,
            "evaluation": worst.evaluation, "end_board": worst.end_board(), "plays": worst.plays(),
        }
    return record, best


def score_hand_in_worker(task: tuple) -> tuple:
    """One hand in a --workers process: (number, label, record). The line stays behind."""
    number, hand, policy, seed = task
    record, _ = score_hand(hand, policy, seed)
    return number, hand_label(hand), record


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
    parser.add_argument("--hand-trap", help="A card the opponent holds and uses once, at the worst point "
                                            "of each hand's best line (for example Ash Blossom & Joyous Spring)")
    parser.add_argument("--trap-iterations", default="20,10",
                        help="Lines per level for each search for a recovery after the hand trap (default: 20,10)")
    parser.add_argument("--workers", type=int, default=1,
                        help="Hands scored at once, one engine process each (default: 1). The scores are "
                             "the same as with one; only the order hands finish in changes. Not with --teach")
    args = parser.parse_args()

    if args.workers > 1 and args.teach:
        raise SystemExit("--teach carries a policy from each hand to the next, so it needs --workers 1")
    if not init_card_database():
        raise SystemExit("Could not open cards.cdb")
    filler = [resolve_card(name) for name in args.filler.split(",")]
    guides = {"unaided": []}
    guides.update({Path(path).stem: read_waypoints(path) for path in args.guide})
    iterations = [int(n) for n in args.iterations.split(",")]
    hand_trap = resolve_card(args.hand_trap) if args.hand_trap else None
    engine_setup = (args.deck, args.evaluation, filler, guides, iterations, hand_trap,
                    tuple(int(n) for n in args.trap_iterations.split(",")))
    load_engine(*engine_setup)
    main_deck = ENGINE["main_deck"]
    non_engine = state.get_non_engine_cards()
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

    policy_path = Path(args.policy) if args.policy else None
    policy = Policy.load(policy_path) if policy_path and policy_path.exists() else Policy()
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)

    results = json.loads(output.read_text()) if args.resume and output.exists() else {}
    already_scored = set(results)
    if already_scored:
        print(f"resuming: {len(already_scored)} hands already in {output}", flush=True)
    started = time.time()

    def keep(pass_number: int, number: int, label: str, record: dict | None) -> None:
        """Put one hand's result in the file and print its row."""
        if record is None:
            return
        previous = results.get(label)
        if previous is None or record["board_score"] > previous["board_score"]:
            results[label] = {**record, "pass": pass_number}
        against = results[label].get("against_hand_trap")
        trap_text = "" if "hand_trap" not in results[label] else (
            " hand trap: never offered" if against is None else
            f" hand trap: {against['board_score']:.0f}{' BRICK' if against['brick'] else ''} "
            f"at {against['used_against']}")
        print(f"pass {pass_number} {number:3d}/{len(hands)} {label:55s} {results[label]['board_score']:5.0f} "
              f"{'BRICK' if results[label]['brick'] else '     '} via {results[label]['found_by']:22s} "
              f"[{time.time() - started:5.0f}s]{trap_text}", flush=True)
        output.write_text(json.dumps(results, indent=1))

    pool = (multiprocessing.get_context("spawn").Pool(args.workers, load_engine, engine_setup)
            if args.workers > 1 else None)
    try:
        for pass_number in range(1, args.passes + 1):
            todo = [(number, hand) for number, hand in enumerate(hands, 1)
                    if not (pass_number == 1 and hand_label(hand) in already_scored)]
            seed = args.seed + pass_number
            if pool is not None:
                tasks = [(number, hand, policy, seed) for number, hand in todo]
                for number, label, record in pool.imap_unordered(score_hand_in_worker, tasks):
                    keep(pass_number, number, label, record)
                continue
            for number, hand in todo:
                record, best = score_hand(hand, policy, seed)
                keep(pass_number, number, hand_label(hand), record)
                if best is not None and not best.is_brick:
                    for _ in range(args.teach):
                        policy = policy.adapted(best, 1.0)
                if policy_path and args.teach:
                    policy.save(policy_path)
    finally:
        if pool is not None:
            pool.terminate()
            pool.join()
    return 0


if __name__ == "__main__":
    sys.exit(main())
