#!/usr/bin/env python3
"""Print what a result file of scripts/score_hand_traps.py says. Scores nothing.

Every score in a result file is the board plus the points for each non-engine card
still in hand. Hands that hold different numbers of hand traps cannot be compared on
that, so the tables here show the board alone (the kept cards taken out) and, for the
main table, the total as well.

"Blind" is the hand's best line hit by the card at its worst point. "Aware" is the
best of the hand's lines once each has been hit.

Usage:
    python scripts/read_hand_trap_run.py RESULT.json              # cards, pairs, seeds, Fuwalos
    python scripts/read_hand_trap_run.py RESULT.json --halves     # hands 1,2 / 3,4 / ... compared
    python scripts/read_hand_trap_run.py RESULT.json --with-second  # a first card alone and with each second card
    python scripts/read_hand_trap_run.py RESULT.json --against OTHER.json  # the same hands in two files
"""

import argparse
import json
import statistics
from collections.abc import Sequence

FILL = {"Ash Blossom & Joyous Spring": "A", "Ghost Ogre & Snow Rabbit": "O",
        "Mulcharmy Purulia": "P"}
SHORT = {"Ash Blossom & Joyous Spring": "Ash", "Effect Veiler": "Veiler",
         "Ghost Ogre & Snow Rabbit": "Ogre", "Droll & Lock Bird": "Droll",
         "Skull Meister": "Meister", "Nibiru, the Primal Being": "Nibiru",
         "Mulcharmy Fuwalos": "Fuwalos", "Infinite Impermanence": "Imperm"}
NAMES = {"Funny Dark Rabbit": "Rabbit", "Mirror Swordknight": "Swordknight",
         "Cornfield Coatl": "Coatl", "Nightmare Apprentice": "Apprentice",
         "Toon World the Perfect World": "Toon World", "Toon Table of Contents": "Contents",
         "Gazelle the King of Mythical Claws": "Gazelle", "Big-Winged Berfomet": "Berfomet",
         "Rainbow Bridge Bifrost": "Bifrost", "Toon Bookmark": "Bookmark"}
DRAWS_FOR_EVERY_SUMMON = "Mulcharmy Fuwalos"
Score = tuple[float, float]     # (total, board alone)


def engine(hand: Sequence[str]) -> list[str]:
    """The hand without the hand traps that fill it out."""
    return [card for card in hand if card not in FILL]


def hand_name(hand: Sequence[str]) -> str:
    """A hand as its engine cards and a letter for each hand trap, e.g. "Rabbit + Coatl [AAO]"."""
    fill = "".join(FILL[card] for card in hand if card in FILL)
    return " + ".join(NAMES.get(card, card) for card in engine(hand)) + f" [{fill}]"


def label(name: str) -> str:
    """A card or a pair of cards as a column heading."""
    return "+".join(SHORT.get(part, part) for part in name.split(" + "))


def both(result: dict, kept: float) -> Score:
    """A line's total and its board alone."""
    return result["board_score"], result["board_score"] - kept * result["non_engine_in_hand"]


def unhit(record: dict, kept: float) -> Score:
    """The hand's best line with no hand trap."""
    return both(record["lines"][record["best_line"]], kept)


def after(record: dict, entry: dict, which: str, kept: float) -> Score:
    """A hand after a card or a pair of cards.

    Args:
        record: One hand of the result file.
        entry: The card's or the pair's entry for that hand.
        which: "blind" (the hand's best line, hit) or "aware" (the best line once hit).
        kept: Points a non-engine card in hand was scored at.

    Returns:
        (total, board alone). A line the card was never offered on stands as it was.
    """
    results, lines, best = entry["against"], record["lines"], record["best_line"]

    def one(guide: str) -> Score:
        result = results[guide]
        return both(result if "board_score" in result else lines[guide], kept)

    if which == "aware":
        return max((one(guide) for guide in results), key=lambda score: score[0])
    if best not in results:     # the best line played the same as another and was tried once
        best = next(guide for guide in results
                    if results[guide].get("before") == lines[best]["board_score"])
    return one(best)


def columns(records: Sequence[dict]) -> list[tuple[str, str]]:
    """(name, "cards" or "pairs") for every card and pair scored the ordinary way."""
    first = records[0]
    return ([(card, "cards") for card in first["cards"] if card != DRAWS_FOR_EVERY_SUMMON]
            + [(pair, "pairs") for pair in first.get("pairs", {})])


def cells(record: dict, kept: float) -> dict[tuple[str, str], Score]:
    """Every card and pair against one hand: (name, "blind" or "aware") -> score."""
    return {(name, which): after(record, record[kind][name], which, kept)
            for name, kind in columns([record]) for which in ("blind", "aware")}


def mean(values: Sequence[float]) -> float:
    return statistics.mean(values)


def print_main(records: Sequence[dict], kept: float) -> None:
    """Every hand against every card and pair, the seeds, Fuwalos, and where each card landed."""
    cols = columns(records)
    width = max(len(hand_name(record["hand"])) for record in records) + 1
    found = [record for record in records if "best_line" in record]
    for index, title in ((1, "BOARD ALONE (kept cards taken out)"),
                         (0, f"TOTAL (board + {kept:g} a kept non-engine card)")):
        print(f"\n{title}: no hand trap, then after each card or pair, blind/aware"
              f"   [{len(records)} hands]")
        print(f"{'hand':{width}s} {'none':>5s} " + " ".join(f"{label(c):>11s}" for c, _ in cols))
        by_size: dict[int, list] = {}
        for record in records:
            if "best_line" not in record:
                print(f"{hand_name(record['hand']):{width}s}  no line found")
                continue
            none, hit = unhit(record, kept), cells(record, kept)
            by_size.setdefault(len(engine(record["hand"])), []).append((none, hit))
            print(f"{hand_name(record['hand']):{width}s} {none[index]:5.0f} " + " ".join(
                f"{hit[(c, 'blind')][index]:5.0f}/{hit[(c, 'aware')][index]:<5.0f}"
                for c, _ in cols))
        for size, members in sorted(by_size.items()):
            name = f"mean, {size} engine cards (n={len(members)})"
            print(f"{name:{width}s} {mean([none[index] for none, _ in members]):5.0f} " + " ".join(
                f"{mean([hit[(c, 'blind')][index] for _, hit in members]):5.0f}"
                f"/{mean([hit[(c, 'aware')][index] for _, hit in members]):<5.0f}"
                for c, _ in cols))

    print("\nSEED SCATTER (total): what each seed reached, per search")
    spreads = []
    for record in records:
        bits = []
        for guide, line in record["lines"].items():
            reached = [score for score in line["each_seed"] if score is not None]
            if len(reached) > 1:
                spreads.append(max(reached) - min(reached))
            bits.append(f"{guide.replace('toon_chimera_', '')}: " + "/".join(
                "-" if score is None else f"{score:.0f}" for score in line["each_seed"]))
        print(f"{hand_name(record['hand']):{width}s} " + "   ".join(bits))
    if spreads:
        print(f"spread between seeds of one search: median {statistics.median(spreads):.0f}, "
              f"max {max(spreads):.0f}, over {len(spreads)} searches")

    if any(DRAWS_FOR_EVERY_SUMMON in record["cards"] for record in found):
        print("\nFUWALOS: total / board alone / cards the opponent drew, by price a draw "
              "(the search worth most at that price)")
        for record in found:
            by_price: dict[float, list] = {}
            for result in record["cards"].get(DRAWS_FOR_EVERY_SUMMON, {}).get("against", {}).values():
                by_price.setdefault(result["price"], []).append(result)
            bits = []
            for price, results in sorted(by_price.items()):
                chosen = max(results, key=lambda result: result["worth"])
                total, board = both(chosen, kept)
                bits.append(f"@{price:g}: {total:.0f} / {board:.0f} / {chosen['opponent_draws']} draws"
                            + (" (answered)" if chosen["we_answered_with"] else ""))
            total, board = unhit(record, kept)
            print(f"{hand_name(record['hand']):{width}s} none {total:.0f} / {board:.0f}   "
                  + "   ".join(bits))

    print("\nWHERE EACH LANDED on the best line (in answer to what, after how many of our actions)")
    for record in found:
        bits = []
        for card, kind in cols:
            against = record[kind][card]["against"]
            result = against.get(record["best_line"]) or next(iter(against.values()))
            if kind == "pairs":
                continue
            bits.append(f"{label(card)}: never offered" if "used_against" not in result else
                        f"{label(card)}: {NAMES.get(result['used_against'], result['used_against'])[:18]}"
                        f" @{result['after_actions']}")
        print(f"{hand_name(record['hand']):{width}s} " + " | ".join(bits))
        for pair, kind in cols:
            if kind == "pairs":
                against = record[kind][pair]["against"]
                result = against.get(record["best_line"]) or next(iter(against.values()))
                print(f"{'':{width}s}   {label(pair)}: " + "; ".join(result["used"]))
    seconds = [sum(record["seconds"].values()) for record in records]
    print(f"\nSECONDS a hand, one process: mean {mean(seconds):.0f}, max {max(seconds):.0f}, "
          f"sum {sum(seconds):.0f}")


def print_compared(rows: Sequence[tuple[str, dict, dict]], names: tuple[str, str],
                   cols: Sequence[tuple[str, str]], kept: float) -> None:
    """Hands two by two on the board alone, with means and how often the first is higher."""
    width = max(len(name) for name, _, _ in rows) + 1
    print(f"BOARD ALONE, blind/aware: {names[0]} (1) and {names[1]} (2)")
    print(f"{'':{width}s}   {'none':>5s} " + " ".join(f"{label(c):>11s}" for c, _ in cols))
    table = []
    for name, first, second in rows:
        pair = [(unhit(record, kept)[1], {key: score[1] for key, score in cells(record, kept).items()})
                for record in (first, second)]
        table.append(pair)
        for number, (none, hit) in enumerate(pair, 1):
            print(f"{name if number == 1 else '':{width}s} {number} {none:5.0f} " + " ".join(
                f"{hit[(c, 'blind')]:5.0f}/{hit[(c, 'aware')]:<5.0f}" for c, _ in cols))
    for number in (0, 1):
        print(f"{'mean, ' + names[number]:{width}s}   {mean([pair[number][0] for pair in table]):5.0f} "
              + " ".join(f"{mean([pair[number][1][(c, 'blind')] for pair in table]):5.0f}"
                         f"/{mean([pair[number][1][(c, 'aware')] for pair in table]):<5.0f}"
                         for c, _ in cols))

    def count(differences: Sequence[float]) -> str:
        return f"{sum(d > 0 for d in differences)}/{sum(d < 0 for d in differences)}"

    unhit_count = count([pair[0][0] - pair[1][0] for pair in table])
    print(f"{'(1) higher/lower, blind':{width}s}   {unhit_count:>5s} " + " ".join(
        f"{count([pair[0][1][(c, 'blind')] - pair[1][1][(c, 'blind')] for pair in table]):>11s}"
        for c, _ in cols))


def print_with_second(records: Sequence[dict], kept: float) -> None:
    """A first engine card alone and with each second card: means over the first cards."""
    cols = columns(records)
    table: dict[str, dict[str, tuple]] = {}
    for record in records:
        cards = engine(record["hand"])
        second = cards[1] if len(cards) > 1 else "(nothing)"
        table.setdefault(second, {})[cards[0]] = (
            unhit(record, kept)[1], {key: score[1] for key, score in cells(record, kept).items()})
    firsts = sorted(set.intersection(*(set(rows) for rows in table.values())))
    print("BOARD ALONE, blind/aware, mean over " + ", ".join(NAMES.get(c, c) for c in firsts)
          + " held with:")
    print(f"{'':12s} {'none':>5s} " + " ".join(f"{label(c):>11s}" for c, _ in cols))
    for second, rows in table.items():
        print(f"{NAMES.get(second, second):12s} {mean([rows[f][0] for f in firsts]):5.0f} " + " ".join(
            f"{mean([rows[f][1][(c, 'blind')] for f in firsts]):5.0f}"
            f"/{mean([rows[f][1][(c, 'aware')] for f in firsts]):<5.0f}" for c, _ in cols))
    print("\nfirst cards on which the second card left more / less than nothing did (blind):")
    for second, rows in table.items():
        if second == "(nothing)":
            continue
        bits = []
        for c, _ in cols:
            differences = [rows[f][1][(c, "blind")] - table["(nothing)"][f][1][(c, "blind")]
                           for f in firsts]
            bits.append(f"{sum(d > 0 for d in differences)}/{sum(d < 0 for d in differences)}")
        print(f"{NAMES.get(second, second):12s} {'':5s} " + " ".join(f"{bit:>11s}" for bit in bits))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("result", help="A result file of score_hand_traps.py")
    parser.add_argument("--kept", type=float, default=25,
                        help="Points a non-engine card in hand was scored at (default: 25)")
    parser.add_argument("--halves", action="store_true",
                        help="Compare hands two by two as listed: 1 with 2, 3 with 4, ...")
    parser.add_argument("--with-second", action="store_true",
                        help="Group hands by their second engine card and compare with the first alone")
    parser.add_argument("--against", help="Another result file: compare the hands both hold")
    args = parser.parse_args()
    with open(args.result) as handle:
        records = json.load(handle)
    if args.halves:
        rows = [(" + ".join(NAMES.get(c, c) for c in engine(records[i + 1]["hand"])),
                 records[i], records[i + 1]) for i in range(0, len(records) - 1, 2)]
        print_compared(rows, ("first of each two", "second of each two"), columns(records), args.kept)
    elif args.with_second:
        print_with_second(records, args.kept)
    elif args.against:
        with open(args.against) as handle:
            others = {tuple(record["hand"]): record for record in json.load(handle)}
        rows = [(hand_name(record["hand"]), record, others[tuple(record["hand"])])
                for record in records if tuple(record["hand"]) in others]
        print_compared(rows, (args.result.split("/")[-1], args.against.split("/")[-1]),
                       columns(records), args.kept)
    else:
        print_main(records, args.kept)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
