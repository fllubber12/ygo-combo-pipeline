#!/usr/bin/env python3
"""Exactly which deals decide between two lists. Scores nothing.

Stage 0 of docs/research/toon_chimera/MISSION_SPEC.md (section 10). The two lists are
dealt from one shuffled deck, card for card except where they differ, and each deal is
valued in both as count_hand_kinds.py values it. A deal that holds none of the cards
that differ is the same hand in both lists; it counts only where the Deck behind it
changes what the hand is worth. Prints:

1. The two lists as card counts, and what differs.
2. The difference between them, checked against the counter's own two values.
3. Where it comes from: the deals that are the same cards in both, and the deals that
   hold a card that differs; how much of all deals cancels exactly.
4. The deals that add most, each as the hand it is in either list.
5. With --grid-values (a file written by recount_grid.py --out): the difference in
   every cell of the grid, and what that means for any smallest difference that matters.

A list is named by its core and any varied card set differently, e.g.
    --first "14 non-engine" --second "14 non-engine; Gazelle the King of Mythical Claws=2"

Usage:
    python scripts/deal_ledger.py --config config/toon_chimera_hand_kinds.json \\
        --space config/toon_chimera_build_space.json --grid config/toon_chimera_input_grid.json \\
        --scores results/.../c1_*.json --scores-more results/.../c2_*.json \\
        --draws results/.../g4_fuwalos.json --first "..." --second "..."

The cell is the grid file's reference cell unless --cell names another
("opponent | reading | score | further hand trap | kept card").
"""

import argparse
import json
import sys
from collections.abc import Mapping
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import recount_grid as grid

from ygo_combo.build_search import Space
from ygo_combo.hand_kinds import linear
from ygo_combo.input_grid import Valuer, band, describe, ledger, merged, sign, verdict


def find_list(setup: grid.Setup, name: str) -> int:
    """The index of the list a name stands for: 'core' or 'core; Card=copies; ...'."""
    core, *changes = [part.strip() for part in name.split(";")]
    if core not in setup.config["cores"]:
        raise SystemExit(f"No core {core!r}; the cores are {list(setup.config['cores'])}")
    wanted = {card: setup.config["cores"][core][card] for card in setup.config["vary"]}
    for change in changes:
        card, _, copies = change.partition("=")
        if card.strip() not in wanted:
            raise SystemExit(f"{card.strip()!r} is not a varied card: {list(wanted)}")
        wanted[card.strip()] = int(copies)
    for index, (other, choice, _) in enumerate(setup.lists):
        if other == core and choice == wanted:
            return index
    raise SystemExit(f"{name!r} is not one of the lists counted (outside the build space?)")


def card_counts(setup: grid.Setup, space_types: list[str], index: int) -> dict[str, int]:
    """A list as copies of each card, the non-engine cards as one entry."""
    return {name: copies for name, copies in zip(space_types, setup.lists[index][2]) if copies}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    grid.add_inputs(parser)
    parser.add_argument("--first", required=True, help="A list: 'core' or 'core; Card=copies; ...'")
    parser.add_argument("--second", required=True, help="The list it is compared with")
    parser.add_argument("--cell", help="The cell to deal in (default: the grid file's reference cell)")
    parser.add_argument("--grid-values", help="A file written by recount_grid.py --out, for the difference in every cell")
    parser.add_argument("--top", type=int, default=20, help="Deals to print (default: 20)")
    args = parser.parse_args()

    setup = grid.Setup.read(args)
    space_types = list(Space.from_file(json.loads(Path(args.space).read_text())).types)
    reference = setup.grid["reference"]
    cell = tuple(part.strip() for part in args.cell.split("|")) if args.cell else tuple(
        str(reference[name]) for name in grid.AXES)
    axes = setup.axes()
    if len(cell) != len(grid.AXES) or any(value not in axes[name] for name, value in zip(grid.AXES, cell)):
        raise SystemExit(f"A cell is one value of each of {grid.AXES}; see the grid file")
    opponent, reading, score, share, weight = cell
    first, second = find_list(setup, args.first), find_list(setup, args.second)

    _, models = setup.models(opponent, reading, score, [share])
    curve = {weight: linear(float(weight), setup.config["opponent"]["hand_size"])}
    points = curve[weight]

    def worth_in(index: int, more: bool | None = None):
        model = models[share][setup.holds_more(index) if more is None else more]
        fill = setup.fills[index]

        def worth(summary, blanks):
            kind, found = model.best(summary, blanks, fill, points)
            return found.value(points), kind

        return worth

    counted = [Valuer(models[share][setup.holds_more(index)], setup.table.keys, curve)
               .list(setup.deals[index], setup.fills[index])[weight] for index in (first, second)]
    rows = ledger(merged(setup.class_list, setup.lists[first][2]), merged(setup.class_list, setup.lists[second][2]),
                  worth_in(first), worth_in(second), setup.config["opponent"]["hand_size"],
                  setup.config["starting_roles"])

    print("CELL: " + "; ".join(f"{name}: {value}" for name, value in zip(grid.AXES, cell)))
    ours, theirs = card_counts(setup, space_types, first), card_counts(setup, space_types, second)
    print(f"\n1. THE LISTS\n   {'':38s} {'first':>6s} {'second':>6s}")
    for name in space_types:
        if name in ours or name in theirs:
            mark = "   <- differs" if ours.get(name, 0) != theirs.get(name, 0) else ""
            print(f"   {name:38s} {ours.get(name, 0):6d} {theirs.get(name, 0):6d}{mark}")
    more = setup.config.get("more_copies")
    if more and setup.holds_more(first) != setup.holds_more(second):
        print(f"   One list holds {more['from']} or more {more['card']}: its hands are valued from the hands"
              " scored on such a deck.")

    total = sum(row.adds for row in rows)
    print(f"\n2. THE DIFFERENCE, first less second: {total:+.3f}"
          f"\n   The counter values the lists at {counted[0]:.3f} and {counted[1]:.3f}: {counted[0] - counted[1]:+.3f}."
          f" The ledger differs from that by {abs(total - (counted[0] - counted[1])):.1e}.")

    same = [row for row in rows if row.drawn == 0]
    other = [row for row in rows if row.drawn > 0]
    cancels = sum(row.chance for row in rows if row.adds == 0)
    print("\n3. WHERE IT COMES FROM"
          f"\n   Deals that are the same cards in both lists: {sum(row.chance for row in same):6.1%} of deals,"
          f" adding {sum(row.adds for row in same):+.3f}"
          "\n      (the same hand is worth something else because of what is left in the Deck or among the"
          "\n      non-engine cards)"
          f"\n   Deals that hold a card that differs:          {sum(row.chance for row in other):6.1%} of deals,"
          f" adding {sum(row.adds for row in other):+.3f}"
          f"\n   Deals worth exactly the same in both:         {cancels:6.1%} of deals")
    if more and setup.holds_more(first) != setup.holds_more(second):
        # The same two lists, both valued from the one set of scored hands: what is left
        # of the difference is the cards dealt, and the rest is the second set of hands
        with_more = setup.holds_more(first)
        level = sum(row.adds for row in ledger(
            merged(setup.class_list, setup.lists[first][2]), merged(setup.class_list, setup.lists[second][2]),
            worth_in(first, False), worth_in(second, False), setup.config["opponent"]["hand_size"],
            setup.config["starting_roles"]))
        print(f"   Both lists valued from the hands scored with fewer than {more['from']} {more['card']} in the list:"
              f" {level:+.3f}."
              f"\n   So {level:+.3f} is the cards dealt, and {total - level:+.3f} is the {'first' if with_more else 'second'}"
              f" list's hands having been scored again on a deck with {more['from']}.")
    gap = max((abs(row.first_value - row.second_value) for row in rows), default=0.0)
    live = 1 - cancels
    print(f"   Under this counter {live:.1%} of deals do not cancel, and the largest gap on one deal is"
          f" {gap:.0f} points.")

    print(f"\n4. THE {min(args.top, len(rows))} DEALS THAT ADD MOST (of {len(rows)}; chance of the deal, what it is worth"
          " in each list, what it adds)")
    print(f"   {'chance':>7s} {'first':>6s} {'second':>6s} {'adds':>7s}  the hand in the first list -> in the second")
    for row in rows[:args.top]:
        ours_hand, theirs_hand = describe(*row.first), describe(*row.second)
        hands = ours_hand if ours_hand == theirs_hand else f"{ours_hand}  ->  {theirs_hand}"
        kinds = (f"   [valued as: {row.first_kind or 'nothing'}"
                 + (f" -> {row.second_kind or 'nothing'}]" if row.first_kind != row.second_kind else "]"))
        print(f"   {row.chance:7.2%} {row.first_value:6.1f} {row.second_value:6.1f} {row.adds:+7.3f}  {hands}{kinds}")
    shown = sum(row.adds for row in rows[:args.top])
    print(f"   These add {shown:+.3f} of the {total:+.3f}.")

    if args.grid_values:
        result = grid.read_result(args.grid_values)
        numbers = {cell_: column[first] - column[second] for cell_, column in grid.cells_of(result).items()}
        print_cells(numbers, result["axes"], result["reference"])
    return 0


def print_cells(numbers: Mapping[tuple[str, ...], float], axes: Mapping, reference: Mapping) -> None:
    """The difference between the two lists over the grid."""
    found = verdict(numbers, axes, reference)
    ahead = sum(1 for number in numbers.values() if sign(number) > 0)
    behind = sum(1 for number in numbers.values() if sign(number) < 0)
    print(f"\n5. OVER THE GRID ({found.cells} cells): the first list is ahead in {ahead} cells and behind in {behind};"
          f"\n   the difference runs from {found.low:+.2f} to {found.high:+.2f} ({found.reference:+.2f} at the reference cell)."
          f"\n   {band(found).capitalize()}.")
    if not found.holds:
        print("   It turns over: " + (grid.where_it_turns(found, axes) or "nowhere"))


if __name__ == "__main__":
    raise SystemExit(main())
