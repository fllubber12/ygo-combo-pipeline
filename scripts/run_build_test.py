#!/usr/bin/env python3
"""Score the dealt hands of every build in a build-test directory, a slice at a time.

The directory is the one scripts/deal_build_hands.py wrote: a deck file and a file
of dealt hands for each build. This runs scripts/evaluate_hands.py on the first
--chunk hands of every build, then the next --chunk of every build, and so on, so
that whenever it stops (the hands run out, --stop-at passes, or it is interrupted)
every build has had about the same deals scored and can be compared hand for hand.

It is safe to stop and start: every slice resumes from the result files. To stop it,
create a file called STOP in the directory (it finishes the slice it is on, at most
a few minutes) or kill it (it stops at once and loses under a minute of work).
Results are <build>.results.json, hands that gave no result
<build>.results.failed.json, and each build's rows <build>.log, all in the directory.

Usage:
    YGOPRO_SCRIPTS_PATH=$HOME/ygopro-scripts nice -n 19 caffeinate -i \\
        python -u scripts/run_build_test.py --dir results/toon_chimera_build_test \\
        --evaluation config/toon_chimera_evaluation.json \\
        --guide config/lines/toon_chimera_rabbit.txt --guide config/lines/toon_chimera_swordknight.txt \\
        --hand-trap "Ash Blossom & Joyous Spring" --workers 4 --stop-at 07:30

    # How the builds compare so far (any time, also while it runs)
    python scripts/summarize_build_test.py --dir results/toon_chimera_build_test
"""

import argparse
import datetime
import signal
import subprocess
import sys
import time
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent


def next_time(clock: str, now: datetime.datetime) -> datetime.datetime:
    """The next moment the clock reads HH:MM, today or tomorrow."""
    hour, minute = (int(part) for part in clock.split(":"))
    moment = now.replace(hour=hour, minute=minute, second=0, microsecond=0)
    return moment if moment > now else moment + datetime.timedelta(days=1)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--dir", required=True, help="Directory written by deal_build_hands.py")
    parser.add_argument("--evaluation", required=True, help="The deck's board-scoring JSON")
    parser.add_argument("--guide", action="append", default=[], help="Waypoint file of a known line (repeatable)")
    parser.add_argument("--hand-trap", help="A card the opponent holds and uses once against each hand")
    parser.add_argument("--builds", help="Comma-separated builds to run (default: every build in --dir)")
    parser.add_argument("--chunk", type=int, default=50, help="Deals scored for each build per round (default: 50)")
    parser.add_argument("--deals", type=int, default=0, help="Stop after this many deals per build (default: all)")
    parser.add_argument("--workers", type=int, default=4, help="Engine processes (default: 4)")
    parser.add_argument("--stop-at", help="Clock time (HH:MM) after which no new slice is started")
    args = parser.parse_args()

    directory = Path(args.dir)
    builds = (args.builds.split(",") if args.builds
              else sorted(path.name[:-len(".deck.json")] for path in directory.glob("*.deck.json")))
    if not builds:
        raise SystemExit(f"No <build>.deck.json in {directory}")
    dealt = {build: sum(1 for row in (directory / f"{build}.hands.txt").read_text().splitlines() if row.strip())
             for build in builds}
    last = min(min(dealt.values()), args.deals or max(dealt.values()))
    stop_at = next_time(args.stop_at, datetime.datetime.now()) if args.stop_at else None
    started = time.time()
    print(f"builds: {', '.join(builds)}; {last} deals each in rounds of {args.chunk}; "
          f"stop at {stop_at:%Y-%m-%d %H:%M}" if stop_at else
          f"builds: {', '.join(builds)}; {last} deals each in rounds of {args.chunk}", flush=True)

    # Killing this script stops the slice it is running too
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(143))
    stop_file = directory / "STOP"
    failures_in_a_row = 0
    for target in range(args.chunk, last + args.chunk, args.chunk):
        target = min(target, last)
        for build in builds:
            reason = ("stop time reached" if stop_at and datetime.datetime.now() >= stop_at
                      else f"{stop_file} exists" if stop_file.exists() else None)
            if reason:
                print(f"{datetime.datetime.now():%H:%M} {reason}; "
                      f"every build has at least {target - args.chunk} deals scored", flush=True)
                return 0
            command = [sys.executable, "-u", str(SCRIPTS / "evaluate_hands.py"),
                       "--deck", str(directory / f"{build}.deck.json"),
                       "--hands", str(directory / f"{build}.hands.txt"),
                       "--evaluation", args.evaluation,
                       "--output", str(directory / f"{build}.results.json"),
                       "--first", str(target), "--resume", "--workers", str(args.workers)]
            for guide in args.guide:
                command += ["--guide", guide]
            if args.hand_trap:
                command += ["--hand-trap", args.hand_trap]
            slice_started = time.time()
            with open(directory / f"{build}.log", "a") as log:
                slice_run = subprocess.Popen(command, stdout=log, stderr=subprocess.STDOUT)
                try:
                    code = slice_run.wait()
                finally:
                    if slice_run.poll() is None:
                        slice_run.terminate()
                        slice_run.wait()
            print(f"{datetime.datetime.now():%H:%M} {build}: deals 1 to {target} "
                  f"{'done' if code == 0 else f'FAILED (exit {code}), see {build}.log'} "
                  f"in {time.time() - slice_started:.0f} s [{(time.time() - started) / 3600:.2f} h]", flush=True)
            failures_in_a_row = 0 if code == 0 else failures_in_a_row + 1
            if failures_in_a_row >= 2 * len(builds):
                print("Every build has failed twice in a row; stopping", flush=True)
                return 1
    print(f"{datetime.datetime.now():%H:%M} all {last} deals of every build scored", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
