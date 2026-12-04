#!/usr/bin/env python3
"""Score hands against the opponent's hand traps: each card alone, and sets of them.

For every hand: search it unaided and once per known line, as scripts/evaluate_hands.py
does, then let the opponent use their hand traps on each of those lines. The opponent
holds every card throughout, so the lines are found once and every card is tried on the
same lines. There are two opponents (--opponent):

- first (the default; Zach, 2026-12-03: "hands are supposed to be at first good chance
  they see"): the opponent cannot see our hand and uses each card at its first good
  chance, as config/hand_trap_first_chance.json defines one (PolicySearch.first_chances).
  The player answers once per card used, so the answer can be searched as hard as the
  opening. --sets scores the hand against several cards held together, each used at its
  own first chance; "up to N" scores every set of the cards of that size or smaller.
- worst: the opponent sees our hand and the line we will take, and uses each card at
  the point and on the target that leaves the player worst off after their best answer
  (PolicySearch.worst_interruption). Every table of the Toon Chimera README above
  "The first-chance opponent, built" was made this way. --pairs uses two cards one
  after the other, each at its worst point.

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

With --pairs (--opponent worst), two cards are used one after the other on each line:
the first at its worst point, then the second at its worst point in the player's
answer, in whichever order leaves the player worse off. That is the opponent's best use
of each card in turn, not a search over every way of timing the two together.

Every search is timed, so a small run says what a large one would cost.

Usage:
    YGOPRO_SCRIPTS_PATH=$HOME/ygopro-scripts python -u scripts/score_hand_traps.py \\
        --deck DECK.json --evaluation config/toon_chimera_evaluation.json \\
        --hands HANDS.txt --output OUT.json --workers 4 \\
        --guide config/lines/toon_chimera_rabbit.txt --guide config/lines/toon_chimera_swordknight.txt
"""

import argparse
import itertools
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
from ygo_combo.search.first_chance import FirstChance  # noqa: E402
from ygo_combo.search.policy_search import LinePlayer, Policy, PolicySearch  # noqa: E402

HAND_TRAPS = ("Ash Blossom & Joyous Spring,Ghost Ogre & Snow Rabbit,Effect Veiler,Infinite Impermanence,"
              "Droll & Lock Bird,Skull Meister,Nibiru, the Primal Being,Mulcharmy Fuwalos")
DRAWS_FOR_EVERY_SUMMON = "Mulcharmy Fuwalos"
FIRST_CHANCE = Path(__file__).resolve().parents[1] / "config" / "hand_trap_first_chance.json"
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
    if settings["opponent"] == "first":
        SETTINGS["rule"] = FirstChance.from_file(settings["rule_path"], resolve_card)


def sets_up_to(cards: list, size: int) -> list:
    """Every set of the cards of two up to `size` of them, a card as often as it is listed."""
    found = []
    for count in range(2, size + 1):
        for held in itertools.combinations(sorted(cards), count):
            if held not in found:
                found.append(held)
    return found


def used(line) -> list:
    """Each hand trap used in a line, in order, as text."""
    return [f"{taken.card_name} on {taken.name} after {taken.step}" for taken in line.interruptions]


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

    first = SETTINGS["opponent"] == "first"
    known = {guide: {} for guide in found}     # the answers found on each line, shared by every set of cards
    spent = {"lines": player.lines_played, "duels": player.duels_played}

    def at_first_chances(guide: str, search: PolicySearch, line, held: list):
        """The line after the opponent has used these cards, each at its first good chance."""
        return search.first_chances(line, SETTINGS["rule"], held, ENGINE["trap_iterations"],
                                    helpers=others(search), known=known[guide])

    hit = {}        # (card, guide) -> the line after that card alone, or the line itself if it was never offered
    for card in dict.fromkeys(cards):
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
                if first:
                    worst = at_first_chances(guide, search, line, [card])
                    worst = worst if worst.interruptions else None
                else:
                    worst = search.worst_interruption(line, ENGINE["trap_iterations"], card=card,
                                                      screen=SETTINGS["screen"], keep=SETTINGS["keep"],
                                                      most=SETTINGS["most"], helpers=others(search))
                hit[(card, guide)] = line if worst is None else worst
                entry["against"][guide] = {"offers": len(offers), "before": line.board_score} if worst is None else {
                    **summary(worst, search), "offers": len(offers), "before": line.board_score,
                    "used_against": worst.interrupted.name, "after_actions": worst.interrupted.step,
                    "target": worst.interrupted.choice if not first else (
                        get_card_name(worst.interrupted.target) if worst.interrupted.target else None),
                    "targets": worst.interrupted.choices}
            after = {guide: result.get("board_score", result["before"]) for guide, result in entry["against"].items()}
            blind_guide = best_guide if best_guide in after else next(
                guide for guide, _, line in distinct.values()
                if line.descriptions() == found[best_guide][1].descriptions())
            entry["blind"] = after[blind_guide]
            entry["aware"] = max(after.values())
        record["cards"][name] = entry
        record["seconds"][name] = round(time.perf_counter() - started, 2)
    record["pairs"] = {}
    for held in SETTINGS["pairs"]:
        started = time.perf_counter()
        entry = {"against": {}}
        for guide, search, line in distinct.values():
            if first:
                worst = at_first_chances(guide, search, line, list(held))
            else:
                worst = None
                for one, other in (held, held[::-1]):
                    after_one = hit.get((one, guide), line)
                    after_both = search.worst_interruption(
                        after_one, ENGINE["trap_iterations"], card=other, screen=SETTINGS["screen"],
                        keep=SETTINGS["keep"], most=SETTINGS["most"], helpers=others(search)) or after_one
                    if worst is None or search.worth(after_both) < search.worth(worst):
                        worst = after_both
            entry["against"][guide] = {**summary(worst, search), "before": line.board_score, "used": used(worst)}
        after = {guide: result["board_score"] for guide, result in entry["against"].items()}
        blind_guide = best_guide if best_guide in after else next(
            guide for guide, _, line in distinct.values()
            if line.descriptions() == found[best_guide][1].descriptions())
        entry["blind"], entry["aware"] = after[blind_guide], max(after.values())
        name = " + ".join(get_card_name(card) for card in held)
        record["pairs"][name] = entry
        record["seconds"][name] = round(time.perf_counter() - started, 2)
    record["opponent"] = SETTINGS["opponent"]
    if first:
        record["answers"]["searched"] = sum(len(answers) for answers in known.values())
    record["lines_played"], record["duels_played"] = player.lines_played, player.duels_played
    record["after_lines"] = {"lines_played": player.lines_played - spent["lines"],
                             "duels_played": player.duels_played - spent["duels"]}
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
    parser.add_argument("--opponent", choices=("first", "worst"), default="first",
                        help="'first' (default): each hand trap is used at its first good chance, by an "
                             "opponent who cannot see our hand. 'worst': at the point that leaves us worst "
                             "off, by one who can (the tables made before the first was built)")
    parser.add_argument("--rule", default=str(FIRST_CHANCE),
                        help="What a good chance is for each card, for --opponent first "
                             "(default: config/hand_trap_first_chance.json)")
    parser.add_argument("--pairs", default="",
                        help="Pairs of the cards to use one after the other, as 'A+B;C+D' (default: none)")
    parser.add_argument("--sets", default="",
                        help="For --opponent first: sets of the cards held together, as 'A+B;A+B+C', or "
                             "'up to N' for every set of two to N of --cards (list a card twice there to "
                             "have sets with two copies). Default: none")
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
    cards = [resolve_card(name) for name in split_names(args.cards)]
    draws = resolve_card(DRAWS_FOR_EVERY_SUMMON)
    if args.sets.startswith("up to "):
        sets = sets_up_to([card for card in cards if card != draws], int(args.sets[len("up to "):]))
    else:
        sets = [tuple(resolve_card(name.strip()) for name in held.split("+"))
                for held in f"{args.pairs};{args.sets}".split(";") if held.strip()]
    if args.opponent == "worst" and (args.sets or any(len(held) != 2 for held in sets)):
        raise SystemExit("--opponent worst takes --pairs of two cards; --sets is for --opponent first")
    if any(cards.count(card) < held.count(card) for held in sets for card in held):
        raise SystemExit("A set holds more copies of a card than --cards lists")
    settings = {"cards": cards, "seed": args.seed,
                "seeds": args.seeds, "opponent": args.opponent, "rule_path": args.rule,
                "pairs": sets,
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
