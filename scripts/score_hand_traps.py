#!/usr/bin/env python3
"""Score hands against each of the opponent's hand traps, one card at a time.

For every hand: search it unaided and once per known line, as scripts/evaluate_hands.py
does, then let the opponent use each hand trap on each of those lines at the point and
on the target that leaves the player worst off after their best answer
(PolicySearch.worst_interruption). The opponent holds one copy of every card throughout,
so the lines are found once and every card is tried on the same lines.

The answer is searched far less than the opening by default (--trap-iterations 20,10
against --iterations 30,60) and only by the search that found the line hit, so the
scores after a hand trap are lower bounds. --answer-with all and a larger
--trap-iterations tighten them at a cost in time.

Two numbers come out for each card:

- blind: the hand's best line, hit by the card. The player did not know it was coming.
- aware: the best of the hand's lines once each has been hit. The player knew which
  card the opponent held and chose the line that stands up to it best.

Mulcharmy Fuwalos is different: the opponent uses it at their first chance, the player
knows from then on, and the turn is searched again with a price on every card the
opponent draws (--draw-prices), which gives the board the player can still reach and
the cards it costs.

With --pairs, two cards are used one after the other on each line: the first at its
worst point, then the second at its worst point in the player's answer, in whichever
order leaves the player worse off. That is the opponent's best use of each card in
turn, not a search over every way of timing the two together.

Every search is timed, so a small run says what a large one would cost.

Usage:
    YGOPRO_SCRIPTS_PATH=$HOME/ygopro-scripts python -u scripts/score_hand_traps.py \\
        --deck DECK.json --evaluation config/toon_chimera_evaluation.json \\
        --hands HANDS.txt --output OUT.json --workers 4 \\
        --guide config/lines/toon_chimera_rabbit.txt --guide config/lines/toon_chimera_swordknight.txt
"""

import argparse
import json
import multiprocessing
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import evaluate_hands  # noqa: E402
from evaluate_hands import ENGINE, read_waypoints, resolve_card  # noqa: E402
from ygo_combo.engine.duel_factory import remove_hand_from_deck  # noqa: E402
from ygo_combo.engine.interface import get_card_name, init_card_database  # noqa: E402
from ygo_combo.search.policy_search import LinePlayer, Policy, PolicySearch  # noqa: E402

HAND_TRAPS = ("Ash Blossom & Joyous Spring,Ghost Ogre & Snow Rabbit,Effect Veiler,Infinite Impermanence,"
              "Droll & Lock Bird,Skull Meister,Nibiru, the Primal Being,Mulcharmy Fuwalos")
DRAWS_FOR_EVERY_SUMMON = "Mulcharmy Fuwalos"
SETTINGS: dict = {}


def split_names(text: str) -> list:
    """Card names separated by commas; a name with a comma of its own ("Nibiru, the Primal Being") is kept whole."""
    names, parts = [], [part.strip() for part in text.split(",")]
    while parts:
        name = parts.pop(0)
        if name == "Nibiru" and parts and parts[0].startswith("the "):
            name = f"{name}, {parts.pop(0)}"
        names.append(name)
    return [name for name in names if name]


def load(engine_setup: tuple, settings: dict) -> None:
    """Load the engine and this run's settings into a process."""
    evaluate_hands.load_engine(*engine_setup)
    SETTINGS.update(settings)


def summary(line, search) -> dict:
    """What the result file keeps of a finished line."""
    return {"board_score": line.board_score, "worth": search.worth(line), "brick": line.is_brick,
            "opponent_draws": line.opponent_draws,
            "non_engine_in_hand": line.evaluation.get("non_engine_in_hand", 0),
            "end_board": line.end_board(), "actions": len(line.steps)}


def score_hand(hand: list) -> dict:
    """One hand: its lines, and each of them against each hand trap."""
    lib, extra_deck = ENGINE["lib"], ENGINE["extra_deck"]
    deck = remove_hand_from_deck(ENGINE["main_deck"], hand)
    cards = SETTINGS["cards"]
    player = LinePlayer(lib, deck, extra_deck, hand, cards)
    record = {"hand": [get_card_name(code) for code in hand], "lines": {}, "cards": {}, "seconds": {}}

    started = time.perf_counter()
    found = {}
    for guide, waypoints in ENGINE["guides"].items():
        # The same search from several seeds: the best line is kept, and what each
        # seed reached says how far one search can be trusted
        reached = []
        for seed in range(SETTINGS["seed"], SETTINGS["seed"] + SETTINGS["seeds"]):
            search = PolicySearch(player, Policy(), seed=seed, waypoints=waypoints)
            line = search.best_line(ENGINE["iterations"])
            reached.append(line.board_score if line.valid else None)
            if line.valid and (guide not in found or line.board_score > found[guide][1].board_score):
                found[guide] = (search, line)
        if guide in found:
            record["lines"][guide] = {**summary(found[guide][1], found[guide][0]), "each_seed": reached}
    record["seconds"]["lines"] = round(time.perf_counter() - started, 2)
    if not found:
        return record
    # Lines that play the same are tried once
    distinct = {}
    for guide, (search, line) in found.items():
        distinct.setdefault(tuple(line.descriptions()), (guide, search, line))
    best_guide = max(found, key=lambda guide: found[guide][1].board_score)
    record["best_line"] = best_guide
    record["answers"] = {"iterations": list(ENGINE["trap_iterations"]), "with": SETTINGS["answer_with"]}

    def others(search: PolicySearch) -> list:
        """The hand's other searches, when the answer to a hand trap is looked for under every known line."""
        if SETTINGS["answer_with"] != "all":
            return []
        return [other for other, _ in found.values() if other is not search]

    hit = {}        # (card, guide) -> the line after that card alone, or the line itself if it was never offered
    for card in cards:
        name = get_card_name(card)
        started = time.perf_counter()
        entry = {"against": {}}
        if name == DRAWS_FOR_EVERY_SUMMON:
            for price in SETTINGS["draw_prices"]:
                for guide, (_, line) in found.items():
                    offer = next((offer for offer in line.offers if offer.card == card), None)
                    if offer is None:
                        continue
                    search = PolicySearch(player, Policy(), seed=SETTINGS["seed"],
                                          waypoints=ENGINE["guides"][guide], draw_price=price)
                    answered = search.answer(line, offer, 0, ENGINE["iterations"])
                    if answered is None:
                        continue
                    ours = [step.action.description for step in answered.steps[:6]
                            if step.action.action_type == "CHAIN"]
                    entry["against"][f"{guide} @ {price:g} a draw"] = {
                        **summary(answered, search), "price": price, "guide": guide,
                        "we_answered_with": ours}
        else:
            for guide, search, line in distinct.values():
                offers = [offer for offer in line.offers if offer.card == card]
                worst = search.worst_interruption(line, ENGINE["trap_iterations"], card=card,
                                                  screen=SETTINGS["screen"], keep=SETTINGS["keep"],
                                                  most=SETTINGS["most"], helpers=others(search))
                hit[(card, guide)] = line if worst is None else worst
                entry["against"][guide] = {"offers": len(offers), "before": line.board_score} if worst is None else {
                    **summary(worst, search), "offers": len(offers), "before": line.board_score,
                    "used_against": worst.interrupted.name, "after_actions": worst.interrupted.step,
                    "target": worst.interrupted.choice, "targets": worst.interrupted.choices}
            after = {guide: result.get("board_score", result["before"]) for guide, result in entry["against"].items()}
            blind_guide = best_guide if best_guide in after else next(
                guide for guide, _, line in distinct.values()
                if line.descriptions() == found[best_guide][1].descriptions())
            entry["blind"] = after[blind_guide]
            entry["aware"] = max(after.values())
        record["cards"][name] = entry
        record["seconds"][name] = round(time.perf_counter() - started, 2)
    record["pairs"] = {}
    for first, second in SETTINGS["pairs"]:
        started = time.perf_counter()
        entry = {"against": {}}
        for guide, search, line in distinct.values():
            worst = None
            for one, other in ((first, second), (second, first)):
                after_one = hit.get((one, guide), line)
                after_both = search.worst_interruption(
                    after_one, ENGINE["trap_iterations"], card=other, screen=SETTINGS["screen"],
                    keep=SETTINGS["keep"], most=SETTINGS["most"], helpers=others(search)) or after_one
                if worst is None or search.worth(after_both) < search.worth(worst):
                    worst = after_both
            entry["against"][guide] = {
                **summary(worst, search), "before": line.board_score,
                "used": [f"{used.card_name} on {used.name} after {used.step}" for used in worst.interruptions]}
        after = {guide: result["board_score"] for guide, result in entry["against"].items()}
        blind_guide = best_guide if best_guide in after else next(
            guide for guide, _, line in distinct.values()
            if line.descriptions() == found[best_guide][1].descriptions())
        entry["blind"], entry["aware"] = after[blind_guide], max(after.values())
        name = f"{get_card_name(first)} + {get_card_name(second)}"
        record["pairs"][name] = entry
        record["seconds"][name] = round(time.perf_counter() - started, 2)
    record["lines_played"], record["duels_played"] = player.lines_played, player.duels_played
    return record


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--deck", required=True, help="Deck JSON file")
    parser.add_argument("--evaluation", required=True, help="The deck's board-scoring JSON")
    parser.add_argument("--hands", required=True, help="Text file with one hand per line (five comma-separated cards)")
    parser.add_argument("--output", required=True, help="Result JSON")
    parser.add_argument("--guide", action="append", default=[], help="Waypoint file of a known line (repeatable)")
    parser.add_argument("--cards", default=HAND_TRAPS, help="The opponent's hand traps, comma-separated")
    parser.add_argument("--iterations", default="30,60", help="Lines per level for each search (default: 30,60)")
    parser.add_argument("--trap-iterations", default="20,10",
                        help="Lines per level for each answer to a hand trap (default: 20,10)")
    parser.add_argument("--screen", default="6,4",
                        help="Lines per level for the first pass over every point a hand trap could be used "
                             "(default: 6,4); 'none' runs the full search on every point")
    parser.add_argument("--answer-with", choices=("own", "all"), default="own",
                        help="Which searches look for the player's answer to a hand trap: 'own', the one that "
                             "found the line hit (default), or 'all', every known line's search, the player "
                             "taking the best answer. 'all' finds a second line the hand still has; it costs "
                             "as many times more as there are known lines")
    parser.add_argument("--keep", type=int, default=3, help="Points given the full search after the screen (default: 3)")
    parser.add_argument("--most", type=int, default=40,
                        help="At most this many points tried for one card on one line (default: 40)")
    parser.add_argument("--pairs", default="",
                        help="Pairs of the cards to use one after the other, as 'A+B;C+D' (default: none)")
    parser.add_argument("--draw-prices", default="0,25",
                        help="Points charged for each card the opponent draws, each tried (default: 0,25)")
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--seeds", type=int, default=1,
                        help="Search each hand's lines from this many seeds and keep the best (default: 1)")
    parser.add_argument("--workers", type=int, default=1, help="Hands scored at once (default: 1)")
    args = parser.parse_args()

    if not init_card_database():
        raise SystemExit("Could not open cards.cdb")
    guides = {"unaided": []}
    guides.update({Path(path).stem: read_waypoints(path) for path in args.guide})
    engine_setup = (args.deck, args.evaluation, [], guides, [int(n) for n in args.iterations.split(",")],
                    None, tuple(int(n) for n in args.trap_iterations.split(",")))
    settings = {"cards": [resolve_card(name) for name in split_names(args.cards)], "seed": args.seed,
                "seeds": args.seeds,
                "pairs": [tuple(resolve_card(name.strip()) for name in pair.split("+"))
                          for pair in args.pairs.split(";") if pair.strip()],
                "screen": None if args.screen == "none" else tuple(int(n) for n in args.screen.split(",")),
                "keep": args.keep, "most": args.most, "answer_with": args.answer_with,
                "draw_prices": [float(price) for price in args.draw_prices.split(",")]}
    hands = [[resolve_card(name) for name in split_names(row)]
             for row in Path(args.hands).read_text().splitlines() if row.strip() and not row.startswith("#")]

    started = time.time()
    results = []
    if args.workers > 1:
        with multiprocessing.Pool(args.workers, initializer=load, initargs=(engine_setup, settings)) as pool:
            for record in pool.imap(score_hand, hands):
                results.append(record)
                print(f"[{time.time() - started:5.0f}s] {' + '.join(record['hand'])}: "
                      f"{sum(record['seconds'].values()):.0f}s", flush=True)
                Path(args.output).write_text(json.dumps(results, indent=1) + "\n")
    else:
        load(engine_setup, settings)
        for hand in hands:
            results.append(score_hand(hand))
            print(f"[{time.time() - started:5.0f}s] {' + '.join(results[-1]['hand'])}: "
                  f"{sum(results[-1]['seconds'].values()):.0f}s", flush=True)
            Path(args.output).write_text(json.dumps(results, indent=1) + "\n")
    print(f"{len(results)} hands in {time.time() - started:.0f} s; results in {args.output}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
