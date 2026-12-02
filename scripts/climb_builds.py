#!/usr/bin/env python3
"""Climb to the best builds of a deck, scoring only the hands that decide it.

Works in rounds, unattended, until the stop time (or until nothing is left to measure):

1. From every hand scored so far, compute each build's numbers exactly: every hand
   it can open, weighted by its exact chance (src/ygo_combo/build_search.py). Start
   from the leading builds, try every build one change away (a copy added, a copy
   cut, one card swapped for another), keep the builds no other beats, and repeat
   from the new ones.
2. The leaders are the unbeaten builds; the challengers are the best builds one
   change away from a leader. Pick the hands they are most likely to open that have
   not been scored yet, with the right cards left in the Deck behind them.
3. Score those hands in the engine (scripts/evaluate_hands.py) and go back to 1.

A build is not beaten when no other build is at least as good on all of: brick rate,
average board, average board after the opponent's hand trap, non-engine cards and
deck size, and better on one.

With --trap-chance the builds are ranked on one number instead, their value: the
average score of their opening hands (board plus the points for non-engine cards kept
in hand), with the opponent's hand trap held that share of the time. The run then
follows the best build of each deck size and non-engine count, at most --leaders of
them, so with --deck-size and --non-engine it stays on a short list and measures it
well. Those builds are written to best.json; leaders.json is left as it was.

Everything is kept in --dir: rounds/rNNN/ holds each round's deck files and raw hand
results (the table of scored hands is rebuilt from these every round, so the run can
be stopped and started), climb.log says what every round found and how the leaders
moved, and leaders.json holds the current unbeaten builds in full.

To stop it, create a file called STOP in --dir (it finishes the hands it is on) or
kill it. The same command carries on. To slow it down while it runs, write a number
of engine processes lower than --workers into a file called "workers" in --dir.

Usage:
    YGOPRO_SCRIPTS_PATH=$HOME/ygopro-scripts nice -n 19 caffeinate -i \\
        python -u scripts/climb_builds.py --dir results/toon_chimera_climb \\
        --builds config/toon_chimera_build_test.json \\
        --evaluation config/toon_chimera_evaluation.json \\
        --guide config/lines/toon_chimera_rabbit.txt --guide config/lines/toon_chimera_swordknight.txt \\
        --hand-trap "Ash Blossom & Joyous Spring" \\
        --known docs/research/toon_chimera/ash_run_2026-12-01.json=config/toon_chimera_deck.json \\
        --known docs/research/toon_chimera/two_card_run_2026-12-01.json=config/toon_chimera_deck.json \\
        --known docs/research/toon_chimera/one_card_run_2026-12-01.json=config/toon_chimera_deck.json \\
        --known docs/research/toon_chimera/one_card_rerun_2026-12-01.json=config/toon_chimera_deck.json \\
        --workers 4 --stop-at 07:30

Give every --known file every time: a hand scored in several of them keeps its best
score, so leaving one out lowers the numbers of every build.

    # A short list: 40 cards, 7 to 16 non-engine, ranked by value against an opponent
    # with three copies of the hand trap in 40 cards (1 - C(37,5)/C(40,5) = 0.3376)
    ... the same command, with:
        --deck-size 40-40 --non-engine 7-16 --trap-chance 0.3376 --leaders 10 --base-hands 40

    # Where it stands, without scoring anything (also while it runs)
    python scripts/climb_builds.py --dir results/toon_chimera_climb \\
        --builds config/toon_chimera_build_test.json --report
"""

import argparse
import dataclasses
import datetime
import json
import random
import signal
import subprocess
import sys
import time
from collections import Counter
from pathlib import Path
from typing import Optional

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from ygo_combo.build_analysis import pareto_front  # noqa: E402
from ygo_combo.build_search import (  # noqa: E402
    BLANK, HandTable, Space, best_by_value, build_metrics, build_value, neighbours, unmeasured_hands,
)
from ygo_combo.build_test import scored_hand  # noqa: E402
from ygo_combo.engine.duel_factory import load_deck_file  # noqa: E402
from ygo_combo.engine.interface import get_card_db, get_card_name, init_card_database  # noqa: E402

SCRIPTS = Path(__file__).resolve().parent
# Blanks in a hand, in the order they are used: the cards the one- and two-card runs filled hands with
HAND_BLANKS = ["Ash Blossom & Joyous Spring", "Ash Blossom & Joyous Spring", "Ghost Ogre & Snow Rabbit",
               "Ghost Ogre & Snow Rabbit", "Ash Blossom & Joyous Spring"]


def passcode(name: str) -> int:
    """The passcode of an exact card name in cards.cdb (the lowest, if it has several)."""
    row = get_card_db().execute("SELECT id FROM texts WHERE name = ? ORDER BY id", (name,)).fetchone()
    if row is None:
        raise SystemExit(f"No card named {name!r} in cards.cdb")
    return int(row["id"])


def build_of_deck(space: Space, main_deck: list) -> tuple:
    """The build a decklist is: its engine cards by name, everything else a blank."""
    copies = Counter(get_card_name(code) for code in main_deck)
    engine = set(space.types) - {BLANK}
    build = {name: n for name, n in copies.items() if name in engine}
    build[BLANK] = sum(n for name, n in copies.items() if name not in engine)
    return space.build(build)


def deck_of_build(space: Space, build: tuple, fill: list) -> list:
    """A decklist for a build: its engine cards, and real non-engine cards for its blanks."""
    names = [name for name, n in zip(space.types, build) if name != BLANK for _ in range(n)]
    return [passcode(name) for name in names + fill[:build[space.blank]]]


def ingest(space: Space, table: HandTable, results_path: Path, deck_path: Path) -> int:
    """Add a result file's hands to the table, with the deck they were scored on behind them."""
    build = build_of_deck(space, load_deck_file(deck_path)[0])
    added = 0
    if results_path.exists():
        for record in json.loads(results_path.read_text()).values():
            hand = space.hand(record["hand"])
            table.add(hand, space.context(build, hand), scored_hand(record, table.kept_weight))
            added += 1
    failed_path = results_path.with_name(results_path.stem + ".failed.json")
    if failed_path.exists():
        for label in json.loads(failed_path.read_text()):
            hand = space.hand(label.split(" + "))
            table.gave_up.add((hand, space.context(build, hand)))
    return added


def recorded_kept_weight(result_paths: list) -> float:
    """The points for a non-engine card kept in hand that most of the scored hands were scored with."""
    weights = Counter(record.get("kept_card_weight", 0) for path in result_paths if path.exists()
                      for record in json.loads(path.read_text()).values())
    return float(weights.most_common(1)[0][0]) if weights else 0.0


def load_table(space: Space, directory: Path, known: list, kept_weight: Optional[float] = None) -> HandTable:
    """Every hand scored so far: the earlier result files given, and every round's.

    Args:
        kept_weight: Points for each non-engine card kept in hand, in every hand's
            score (default: the weight most of the hands were scored with).
    """
    files = list(known) + [
        (deck_path.with_name(deck_path.name.replace(".deck.json", ".results.json")), deck_path)
        for deck_path in sorted(directory.glob("rounds/*/*.deck.json"))]
    if kept_weight is None:
        kept_weight = recorded_kept_weight([results_path for results_path, _ in files])
    table = HandTable(kept_weight)
    for results_path, deck_path in files:
        ingest(space, table, results_path, deck_path)
    return table


MAXIMIZE = ("board", "board_after_trap", "non_engine")
MINIMIZE = ("brick_rate", "deck_size")


def comparable(metrics: dict) -> dict:
    """A build's numbers as they are compared: differences too small to mean anything are dropped."""
    return {"board": round(metrics["board"]), "board_after_trap": round(metrics.get("board_after_trap", 0)),
            "non_engine": metrics["non_engine"], "brick_rate": round(metrics["brick_rate"], 3),
            "deck_size": metrics["deck_size"]}


def unbeaten(metrics: dict) -> list:
    """The builds no other build beats."""
    by_numbers = {}
    for build, numbers in metrics.items():
        by_numbers.setdefault(tuple(sorted(comparable(numbers).items())), []).append(build)
    front = pareto_front([dict(key) for key in by_numbers], MAXIMIZE, MINIMIZE)
    return [build for row in front for build in by_numbers[tuple(sorted(row.items()))]]


def pick_leaders(metrics: dict, front: list, limit: int, rng: random.Random) -> list:
    """The unbeaten builds to follow this round.

    For each deck size and non-engine count: the best on board, then the best on board
    after the hand trap, then the lowest brick rate. When that is more than the limit,
    the sizes and counts are taken in a random order, so over the rounds every part of
    the build space is followed and none is favoured.
    """
    cells = {}
    for build in front:
        cells.setdefault((metrics[build]["deck_size"], metrics[build]["non_engine"]), []).append(build)
    order = sorted(cells)
    rng.shuffle(order)
    leaders = []
    for best_of in (lambda builds: max(builds, key=lambda b: (metrics[b]["board"], b)),
                    lambda builds: max(builds, key=lambda b: (metrics[b].get("board_after_trap", 0), b)),
                    lambda builds: min(builds, key=lambda b: (metrics[b]["brick_rate"], b))):
        for cell in order:
            best = best_of(cells[cell])
            if best not in leaders:
                leaders.append(best)
    return leaders[:limit]


def search_builds(space: Space, table: HandTable, start: list, max_builds: int, leader_limit: int,
                  rng: random.Random, trap_chance: Optional[float] = None) -> tuple:
    """Step 1: from the starting builds, follow the leading builds outwards.

    Args:
        trap_chance: None to lead with the unbeaten builds; a chance of the
            opponent's hand trap to lead with the best builds by value.

    Returns:
        (metrics of every build tried, the unbeaten builds, the leaders among them).
        Ranked by value, the unbeaten builds are the leaders.
    """
    metrics = {build: build_metrics(space, build, table) for build in dict.fromkeys(start)}
    expanded = set()
    while True:
        if trap_chance is None:
            front = unbeaten(metrics)
            leaders = pick_leaders(metrics, front, leader_limit, random.Random(rng.random()))
        else:
            front = leaders = best_by_value(metrics, trap_chance, leader_limit)
        todo = [build for build in leaders if build not in expanded]
        if not todo or len(metrics) >= max_builds:
            return metrics, front, leaders
        for build in todo:
            expanded.add(build)
            for other in neighbours(space, build):
                if other not in metrics and len(metrics) < max_builds:
                    metrics[other] = build_metrics(space, other, table)


def pick_challengers(space: Space, metrics: dict, leaders: list, each: int,
                     trap_chance: Optional[float] = None) -> list:
    """The best builds one change from a leader that are not leaders: what could overtake.

    Best by value when a trap_chance is given, else by board and board after the hand trap.
    """
    def worth(build: tuple) -> float:
        if trap_chance is None:
            return metrics[build]["board"] + metrics[build].get("board_after_trap", 0)
        return build_value(metrics[build], trap_chance)

    challengers = []
    for leader in leaders:
        near = [build for build in neighbours(space, leader) if build in metrics and build not in leaders]
        near.sort(key=lambda b: (worth(b), b), reverse=True)
        challengers += [build for build in near[:each] if build not in challengers]
    return challengers


def pick_hands(space: Space, table: HandTable, weighted: list, limit: int) -> list:
    """Step 2: the unscored hands that matter most to the given builds.

    Args:
        weighted: (build, weight) pairs.

    Returns:
        Up to `limit` of (importance, hand, context, build to score it with), most
        important first. Importance is the hand's chance in each build that needs
        it, times the build's weight, added up.
    """
    importance, best_for = Counter(), {}
    for build, weight in weighted:
        for chance, hand, context in unmeasured_hands(space, build, table):
            key = (hand, context)
            importance[key] += weight * chance
            if key not in best_for or weight * chance > best_for[key][0]:
                best_for[key] = (weight * chance, build)
    chosen = sorted(importance.items(), key=lambda item: (-item[1], item[0]))[:limit]
    return [(score, hand, context, best_for[(hand, context)][1]) for (hand, context), score in chosen]


def workers_now(args: argparse.Namespace) -> int:
    """Engine processes for the next group of hands: --workers, or fewer if the file
    "workers" in --dir says so. Whatever watches the machine can write a number there
    to slow the run down or let it speed up again; it takes effect at the next group."""
    control = Path(args.dir) / "workers"
    try:
        return max(1, min(args.workers, int(control.read_text().strip())))
    except (OSError, ValueError):
        return args.workers


def score_hands(space: Space, chosen: list, round_dir: Path, fill: list, extra_deck: list,
                args: argparse.Namespace) -> None:
    """Step 3: score the chosen hands, each with the deck of the build it was chosen for."""
    by_build = {}
    for _, hand, _, build in chosen:
        by_build.setdefault(build, []).append(hand)
    round_dir.mkdir(parents=True, exist_ok=True)
    for number, (build, hands) in enumerate(by_build.items(), 1):
        stem = round_dir / f"g{number:03d}"
        Path(f"{stem}.deck.json").write_text(json.dumps({
            "build": dict(zip(space.types, build)), "main_deck": deck_of_build(space, build, fill),
            "extra_deck": extra_deck}, indent=1) + "\n")
        rows = []
        for hand in hands:
            blanks = iter(HAND_BLANKS)
            rows.append(",".join(str(passcode(next(blanks) if card == space.blank else space.types[card]))
                                 for card in hand))
        Path(f"{stem}.hands.txt").write_text("\n".join(rows) + "\n")
        command = [sys.executable, "-u", str(SCRIPTS / "evaluate_hands.py"), "--deck", f"{stem}.deck.json",
                   "--hands", f"{stem}.hands.txt", "--evaluation", args.evaluation,
                   "--output", f"{stem}.results.json", "--resume", "--workers", str(workers_now(args))]
        for guide in args.guide:
            command += ["--guide", guide]
        if args.hand_trap:
            command += ["--hand-trap", args.hand_trap]
        with open(f"{stem}.log", "a") as log:
            run = subprocess.Popen(command, stdout=log, stderr=subprocess.STDOUT)
            try:
                run.wait()
            finally:
                if run.poll() is None:
                    run.terminate()
                    run.wait()


def row(space: Space, build: tuple, numbers: dict, base: tuple, trap_chance: Optional[float] = None) -> str:
    """One build as a line of the log, with its value first when builds are ranked by it."""
    after = f", after hand trap {numbers['board_after_trap']:.0f}" if "board_after_trap" in numbers else ""
    value = "" if trap_chance is None else f"value {build_value(numbers, trap_chance):.1f}, "
    return (f"{numbers['deck_size']} cards, {numbers['non_engine']} non-engine: {value}bricks "
            f"{100 * numbers['brick_rate']:.1f}%, board {numbers['board']:.0f}{after}, "
            f"measured {100 * numbers['measured']:.0f}% of deals  [{space.describe(build, base)}]")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--dir", required=True, help="Directory for everything the climb writes")
    parser.add_argument("--builds", required=True,
                        help="Build-test JSON file: the base decklist, the build space and the builds to start from")
    parser.add_argument("--evaluation", help="The deck's board-scoring JSON (not needed with --report)")
    parser.add_argument("--guide", action="append", default=[], help="Waypoint file of a known line (repeatable)")
    parser.add_argument("--hand-trap", help="A card the opponent holds and uses once against each hand")
    parser.add_argument("--known", action="append", default=[], metavar="RESULTS=DECK",
                        help="An earlier result file from evaluate_hands.py and the deck file it was "
                             "scored on, to start the table from (repeatable)")
    parser.add_argument("--round-hands", type=int, default=150, help="Hands scored per round (default: 150)")
    parser.add_argument("--max-builds", type=int, default=4000,
                        help="Builds tried per round at most (default: 4000)")
    parser.add_argument("--leaders", type=int, default=30, help="Unbeaten builds followed at most (default: 30)")
    parser.add_argument("--challengers", type=int, default=3,
                        help="Builds one change from each leader whose hands are also scored (default: 3)")
    parser.add_argument("--deck-size", metavar="MIN-MAX",
                        help="Only builds of these sizes, e.g. 40-40 (default: the build space's)")
    parser.add_argument("--non-engine", metavar="MIN-MAX",
                        help="Only builds with this many non-engine cards, e.g. 14-17 (default: the build space's)")
    parser.add_argument("--trap-chance", type=float,
                        help="How often the opponent holds the hand trap, 0 to 1. Ranks builds by one "
                             "number, their value (average board plus kept-card points, the hand trap "
                             "held this share of the time), and follows the best build of each deck "
                             "size and non-engine count (default: follow the unbeaten builds)")
    parser.add_argument("--base-hands", type=int, default=0,
                        help="Hands of each round kept for the base decklist's own unscored hands, so the "
                             "list everything is compared with is measured as well as the leaders "
                             "(default: 0)")
    parser.add_argument("--rounds", type=int, default=0, help="Stop after this many rounds (default: no limit)")
    parser.add_argument("--workers", type=int, default=4, help="Engine processes (default: 4)")
    parser.add_argument("--stop-at", help="Clock time (HH:MM) after which no new round is started")
    parser.add_argument("--report", action="store_true", help="Only say where the climb stands; score nothing")
    args = parser.parse_args()
    if not args.report and not args.evaluation:
        raise SystemExit("--evaluation is needed to score hands")
    if args.trap_chance is not None and not 0 <= args.trap_chance <= 1:
        raise SystemExit("--trap-chance is a share between 0 and 1")
    chance = args.trap_chance
    # Every hand's score counts a kept non-engine card at the weight the hands are scored with now
    kept_weight = (json.loads(Path(args.evaluation).read_text()).get("score_weights", {}).get("non_engine_in_hand")
                   if args.evaluation else None)

    if not init_card_database():
        raise SystemExit("Could not open cards.cdb")
    spec = json.loads(Path(args.builds).read_text())
    space_file = json.loads(Path(spec["space"]).read_text())
    space = Space.from_file(space_file)
    if args.deck_size:
        smallest, largest = (int(part) for part in args.deck_size.split("-"))
        space = dataclasses.replace(space, min_size=max(smallest, space.min_size),
                                    max_size=min(largest, space.max_size))
    if args.non_engine:
        fewest, most = (int(part) for part in args.non_engine.split("-"))
        space = dataclasses.replace(space, low=(*space.low[:-1], max(fewest, space.low[-1])),
                                    high=(*space.high[:-1], min(most, space.high[-1])))
    fill = space_file["non_engine_fill"]
    base_main, extra_deck = load_deck_file(Path(spec["base"]))
    base = build_of_deck(space, base_main)
    start = [base]
    for name, entry in spec["builds"].items():
        copies = Counter(dict(zip(space.types, base)))
        for card, change in entry["changes"].items():
            copies[card if card in space.types else BLANK] += change
        build = space.build(copies)
        if space.allowed(build):
            start.append(build)
        else:
            print(f"Build {name!r} is outside the builds allowed here; not started from", flush=True)
    start = [build for build in start if space.allowed(build)] or [base]
    known = [tuple(Path(part) for part in pair.split("=")) for pair in args.known]

    directory = Path(args.dir)
    directory.mkdir(parents=True, exist_ok=True)
    # Ranked by value, the builds followed go to their own file and the unbeaten set is kept
    leaders_path = directory / ("leaders.json" if chance is None else "best.json")
    for name, key in (("leaders.json", "unbeaten"), ("best.json", "best")):
        if (directory / name).exists():
            start += [build for build in (space.build(entry["build"])
                                          for entry in json.loads((directory / name).read_text())[key])
                      if space.allowed(build)]

    def say(text: str) -> None:
        print(text, flush=True)
        if not args.report:
            with open(directory / "climb.log", "a") as log:
                log.write(text + "\n")

    if args.stop_at:
        hour, minute = (int(part) for part in args.stop_at.split(":"))
        now = datetime.datetime.now()
        stop_at = now.replace(hour=hour, minute=minute, second=0, microsecond=0)
        stop_at = stop_at if stop_at > now else stop_at + datetime.timedelta(days=1)
    else:
        stop_at = None
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(143))
    done_rounds = sorted(int(path.name[1:]) for path in directory.glob("rounds/r*") if path.name[1:].isdigit())
    round_number = done_rounds[-1] if done_rounds else 0
    previous_front: list = []
    rounds_run = 0

    while True:
        started = time.time()
        table = load_table(space, directory, known, kept_weight)
        metrics, front, leaders = search_builds(space, table, start, args.max_builds, args.leaders,
                                                random.Random(round_number), chance)
        challengers = pick_challengers(space, metrics, leaders, args.challengers, chance)
        # The base list is always reported, and only followed if it is among the builds allowed
        base_numbers = metrics[base] if base in metrics else build_metrics(space, base, table)
        start = list(dict.fromkeys([*([base] if space.allowed(base) else []), *front, *start]))
        start = start[:args.max_builds // 4]

        standing = (f"{len(front)} unbeaten, {len(leaders)} followed" if chance is None else
                    f"{len(leaders)} followed by value (hand trap held {100 * chance:.1f}% of the time)")
        say(f"\n{datetime.datetime.now():%Y-%m-%d %H:%M} after round {round_number}: {len(table)} hands scored, "
            f"{len(table.gave_up)} given up on; {len(metrics)} builds tried, {standing} "
            f"[{time.time() - started:.0f} s]")
        say(f"  base      {row(space, base, base_numbers, base, chance)}")
        for build in leaders:
            say(f"  {'followed ' if build in previous_front or not previous_front else 'NEW      '} "
                f"{row(space, build, metrics[build], base, chance)}")
        beaten = [build for build in previous_front if build not in front]
        for build in beaten[:40]:
            say(f"  beaten    "
                f"{row(space, build, metrics[build], base, chance) if build in metrics else space.describe(build, base)}")
        if len(beaten) > 40:
            say(f"  ... and {len(beaten) - 40} more builds beaten")
        previous_front = front
        leaders_path.write_text(json.dumps({
            "round": round_number, "hands_scored": len(table),
            **({} if chance is None else {"trap_chance": chance}),
            "base": dict(zip(space.types, base)),
            **({} if chance is None else {"base_numbers": {**base_numbers,
                                                           "value": build_value(base_numbers, chance)}}),
            "unbeaten" if chance is None else "best": [
                {"build": dict(zip(space.types, build)), "changes": space.describe(build, base),
                 "followed": build in leaders, **metrics[build],
                 **({} if chance is None else {"value": build_value(metrics[build], chance)})}
                for build in front],
        }, indent=1) + "\n")
        if args.report:
            return 0

        if args.rounds and rounds_run >= args.rounds:
            say("  stopping: the number of rounds asked for is done")
            return 0
        if stop_at and datetime.datetime.now() >= stop_at:
            say("  stopping: the stop time has passed")
            return 0
        if (directory / "STOP").exists():
            say(f"  stopping: {directory / 'STOP'} exists")
            return 0
        weighted = [(build, 1.0) for build in leaders] + [(build, 0.3) for build in challengers]
        for_base = pick_hands(space, table, [(base, 1.0)], args.base_hands) if args.base_hands else []
        taken = {(hand, context) for _, hand, context, _ in for_base}
        chosen = [pick for pick in pick_hands(space, table, weighted, args.round_hands)
                  if (pick[1], pick[2]) not in taken][:max(0, args.round_hands - len(for_base))]
        if not chosen and not for_base:
            say("  stopping: every hand of every leader and challenger is scored; nothing left to measure")
            return 0
        round_number += 1
        rounds_run += 1
        if chosen:
            say(f"  round {round_number}: scoring {len(chosen)} hands for "
                f"{len({build for *_, build in chosen})} builds; the most important is in "
                f"{100 * chosen[0][0] / len(weighted):.2f}% of their deals, the least in "
                f"{100 * chosen[-1][0] / len(weighted):.3f}%")
        if for_base:
            say(f"  round {round_number}: and {len(for_base)} hands of the base list, together "
                f"{100 * sum(pick[0] for pick in for_base):.1f}% of its deals")
        score_hands(space, for_base + chosen, directory / "rounds" / f"r{round_number:03d}", fill,
                    extra_deck, args)


if __name__ == "__main__":
    sys.exit(main())
