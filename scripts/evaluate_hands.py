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
import collections
import itertools
import json
import multiprocessing
import os
import queue
import signal
import sys
import threading
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from ygo_combo.build_test import dealt_hand_name  # noqa: E402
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


def dealt_hand_label(hand: list) -> str:
    """The name in the results of a hand from --hands: all of its cards, in name order.

    A dealt hand can hold any number of the filler cards, so leaving them out would
    give two different hands the same name.
    """
    return dealt_hand_name(get_card_name(code) for code in hand)


def worker_loop(conn, engine_setup: tuple) -> None:
    """A --workers process: score the hands it is sent until it is sent None."""
    load_engine(*engine_setup)
    while True:
        try:
            task = conn.recv()
        except EOFError:
            return
        if task is None:
            return
        number, hand, policy, seed = task
        record, _ = score_hand(hand, policy, seed)
        conn.send((number, record))


def score_in_processes(tasks: list, workers: int, engine_setup: tuple, timeout: float | None,
                       recycle: int, loop=worker_loop):
    """Score hands in several engine processes, surviving one that dies or hangs.

    Each process is fed one hand at a time by its own thread, so a process that
    crashes (the engine is C and Lua) or gives no result in time costs exactly the
    hand it was on: that hand is reported with an error, the process is replaced,
    and the rest go on. A process is also replaced after `recycle` hands, so nothing
    the engine leaks can build up over a long run.

    Args:
        tasks: (number, hand, policy, seed) for each hand.
        workers: Engine processes to run at once.
        engine_setup: Arguments of load_engine for each process.
        timeout: Seconds to wait for one hand, or None to wait for ever.
        recycle: Hands a process scores before it is replaced (0: never).
        loop: What each process runs, called as loop(connection, engine_setup);
            it answers each task it receives with (number, record).

    Yields:
        (number, record, error) as hands finish; record is None when error is set
        or when no search finished a line.
    """
    context = multiprocessing.get_context("spawn")
    pending = collections.deque(tasks)
    finished: queue.Queue = queue.Queue()
    lock = threading.Lock()
    # Set when the caller stops listening (the run is over or is being stopped): the
    # lanes then take no more hands and start no more processes
    stopping = threading.Event()
    alive: set = set()

    def start() -> tuple:
        ours, theirs = context.Pipe()
        process = context.Process(target=loop, args=(theirs, engine_setup), daemon=True)
        with lock:
            if stopping.is_set():
                raise RuntimeError("stopping")
            process.start()
            alive.add(process)
        theirs.close()      # so that the process dying shows here as end-of-file
        return process, ours

    def stop(process, conn) -> None:
        conn.close()
        process.kill()
        process.join()
        alive.discard(process)

    def lane() -> None:
        try:
            process, conn = start()
        except RuntimeError:
            finished.put(None)
            return
        scored, errors_in_a_row = 0, 0
        try:
            while True:
                with lock:
                    # Three hands lost one after another is the setup failing, not the hands
                    if not pending or errors_in_a_row >= 3 or stopping.is_set():
                        return
                    task = pending.popleft()
                error, record = None, None
                try:
                    conn.send(task)
                    if conn.poll(timeout):
                        _, record = conn.recv()
                    else:
                        error = f"no result after {timeout:.0f} s"
                except (EOFError, OSError):
                    process.join(5)
                    error = f"the engine process died (exit code {process.exitcode})"
                if stopping.is_set():
                    return
                finished.put((task[0], record, error))
                scored += 1
                errors_in_a_row = errors_in_a_row + 1 if error else 0
                if error or (recycle and scored % recycle == 0):
                    stop(process, conn)
                    process, conn = start()
        except RuntimeError:
            pass                # stopping: no replacement process
        finally:
            stop(process, conn)
            finished.put(None)

    threads = [threading.Thread(target=lane, daemon=True) for _ in range(workers)]
    for thread in threads:
        thread.start()
    running = len(threads)
    try:
        while running:
            item = finished.get()
            if item is None:
                running -= 1
            else:
                yield item
    finally:
        with lock:
            stopping.set()
            for process in alive:
                process.kill()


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
    parser.add_argument("--first", type=int, default=0,
                        help="Score only the first N hands of the list (default: all). With --resume, "
                             "a larger N later carries on from where the smaller one stopped")
    parser.add_argument("--hand-timeout", type=float, default=1800,
                        help="With --workers: seconds to wait for one hand before giving it up and "
                             "replacing its engine process (default: 1800; 0 waits for ever)")
    parser.add_argument("--recycle", type=int, default=25,
                        help="With --workers: hands an engine process scores before it is replaced "
                             "(default: 25; 0 never)")
    parser.add_argument("--save-every", type=float, default=30,
                        help="Seconds between rewrites of --output (default: 30). It is always written "
                             "when the run ends or is interrupted")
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
    labels = [hand_label(hand) for hand in hands]
    if args.hands:
        dealt = [[resolve_card(name) for name in row.split(",")]
                 for row in Path(args.hands).read_text().splitlines() if row.strip()]
        hands += dealt
        labels += [dealt_hand_label(hand) for hand in dealt]
    if not hands:
        raise SystemExit("No hands: use --one-card, --two-card or --hands")
    if args.first:
        hands, labels = hands[:args.first], labels[:args.first]
    # The same hand dealt twice is scored once: it would get the same result
    numbered, label_of = [], {}
    for number, (hand, label) in enumerate(zip(hands, labels), 1):
        if label not in label_of.values():
            numbered.append((number, hand, label))
            label_of[number] = label

    policy_path = Path(args.policy) if args.policy else None
    policy = Policy.load(policy_path) if policy_path and policy_path.exists() else Policy()
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    # Hands that gave no result (their engine process died or timed out, or no search
    # finished a line), so that --resume does not walk into the same one again
    failed_path = output.with_name(output.stem + ".failed.json")

    results = json.loads(output.read_text()) if args.resume and output.exists() else {}
    failures = json.loads(failed_path.read_text()) if args.resume and failed_path.exists() else {}
    already_scored = set(results) | set(failures)
    if already_scored:
        print(f"resuming: {len(results)} hands already in {output}"
              + (f", {len(failures)} given up on in {failed_path}" if failures else ""), flush=True)
    started = time.time()
    saved = [time.time()]

    def save(force: bool = False) -> None:
        """Rewrite the result file, whole or not at all, at most every --save-every seconds."""
        if not force and time.time() - saved[0] < args.save_every:
            return
        scratch = output.with_name(output.name + ".tmp")
        scratch.write_text(json.dumps(results, indent=1))
        os.replace(scratch, output)
        saved[0] = time.time()

    def give_up(number: int, error: str) -> None:
        """Record a hand that gave no result: its process died or timed out, or no line finished."""
        failures[label_of[number]] = error
        print(f"GAVE UP {number:3d}/{len(hands)} {label_of[number]}: {error}", flush=True)
        failed_path.write_text(json.dumps(failures, indent=1))

    def keep(pass_number: int, number: int, label: str, record: dict | None) -> None:
        """Put one hand's result in the file and print its row."""
        if record is None:
            if label not in failures:
                give_up(number, "no search finished a line")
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
        save()

    # Stopped from outside (kill, or run_build_test.py passing a stop on): leave through
    # the finally below, so the results so far are written and the engine processes end
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(143))
    try:
        for pass_number in range(1, args.passes + 1):
            todo = [(number, hand) for number, hand, label in numbered
                    if not (pass_number == 1 and label in already_scored)]
            seed = args.seed + pass_number
            if args.workers > 1:
                tasks = [(number, hand, policy, seed) for number, hand in todo]
                for number, record, error in score_in_processes(
                        tasks, args.workers, engine_setup, args.hand_timeout or None, args.recycle):
                    if error:
                        give_up(number, error)
                    keep(pass_number, number, label_of[number], record)
                continue
            for number, hand in todo:
                record, best = score_hand(hand, policy, seed)
                keep(pass_number, number, label_of[number], record)
                if best is not None and not best.is_brick:
                    for _ in range(args.teach):
                        policy = policy.adapted(best, 1.0)
                if policy_path and args.teach:
                    policy.save(policy_path)
    finally:
        save(force=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
