#!/usr/bin/env python3
"""Count the saved lists again in every cell of a grid of inputs. Scores nothing.

Stage 0 of docs/research/toon_chimera/MISSION_SPEC.md (section 10). The lists of a
hand-kinds file are valued as count_hand_kinds.py values them, from the same scored
hands, once for every combination of the inputs in a grid file (config/*_input_grid.json):
what the opponent holds, which number of a scored hand is read, a reshaping of the board
score that keeps its order, what a further hand trap leaves, and the points for a kept
card. Prints:

0. The grid, and the count at the reference cell beside the record's own numbers.
1. Every open decision about a card (one more copy for a non-engine card; one more of
   a card for one of another; one core for the other): its number at the reference
   cell, its range over all cells, whether its sign holds in every cell, and if not,
   along which input alone it turns over.
2. For each decision, what that means for any smallest difference that matters.
3. The best list of every cell: how many different lists that is, and how many
   non-engine cards they hold.

If no decision holds in every cell, the inputs are the whole question (the spec's K0).

Usage:
    python scripts/recount_grid.py --config config/toon_chimera_hand_kinds.json \\
        --space config/toon_chimera_build_space.json --grid config/toon_chimera_input_grid.json \\
        --scores results/.../c1_*.json --scores-more results/.../c2_*.json \\
        --draws results/.../g4_fuwalos.json --out results/toon_chimera_stage0/grid.json

    python scripts/recount_grid.py ... --from results/toon_chimera_stage0/grid.json   # print again

The numbers are those of the saved hands and the placeholder score. They order the work
and say which inputs matter; none of them is a value for a list (the spec, section 11).
"""

import argparse
import gzip
import itertools
import json
import multiprocessing
import sys
import time
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import count_hand_kinds as count

from ygo_combo.build_search import BLANK, Space
from ygo_combo.engine.paths import CDB_PATH
from ygo_combo.hand_kinds import CardClass, Fill, Kind, Model, kind_rows, linear
from ygo_combo.input_grid import (
    DealTable,
    Decision,
    Valuer,
    Verdict,
    band,
    decisions_of,
    gain,
    reshape,
    reshaped,
    verdict,
)

AXES = ("opponent", "reading", "score", "further hand trap", "kept card")
JOIN = " | "


@dataclass
class Setup:
    """Everything a cell is counted from that does not depend on the cell."""
    config: dict
    grid: dict
    kept: float                                     # points a kept card was scored at in the files
    classes: dict[str, CardClass]
    kinds: list[Kind]
    monster_roles: tuple[str, ...]
    lists: list[tuple[str, dict, tuple]]            # (core, copies of the varied cards, build)
    class_list: list[CardClass | None]
    fills: list[Fill]
    table: DealTable
    deals: list[tuple]
    records: list[dict]
    records_more: list[dict]
    unanswered_draws: float
    _shaped: dict[str, tuple[list[dict], list[dict]]] = field(default_factory=dict, repr=False)

    @classmethod
    def read(cls, args: argparse.Namespace) -> "Setup":
        config = json.loads(Path(args.config).read_text())
        grid = json.loads(Path(args.grid).read_text())
        space_file = json.loads(Path(args.space).read_text())
        space = Space.from_file(space_file)
        order = space_file["non_engine_fill"]
        monsters = count.monsters_among([name for name in space.types if name != BLANK] + sorted(set(order)),
                                        CDB_PATH)
        classes = count.card_classes(space, config, monsters)
        opponent = config["opponent"]
        if count.opponents_of([*args.scores, *args.scores_more]) != {"first"}:
            raise SystemExit("The grid is counted from hands scored with --opponent first")
        more = config.get("more_copies")
        if bool(args.scores_more) != bool(more):
            raise SystemExit("--scores-more and 'more_copies' in the hand-kinds file go together")
        lists = count.lists_of(space, config)
        class_list = [classes.get(name) for name in space.types]
        table = DealTable(opponent["hand_size"], config["starting_roles"])
        unanswered, _ = count.unanswered_draws_share(args.draws, opponent["draws"], args.draw_price, args.kept)
        return cls(
            config=config, grid=grid, kept=args.kept, classes=classes,
            kinds=[Kind.from_file(kind) for kind in config["kinds"]],
            monster_roles=tuple(role for role, names in config["roles"].items()
                                if all(name in monsters for name in names)),
            lists=lists, class_list=class_list,
            fills=[count.fill_of(build[-1], order, opponent["answer"], monsters) for _, _, build in lists],
            table=table, deals=[table.of(class_list, build) for _, _, build in lists],
            records=count.records_of(args.scores), records_more=count.records_of(args.scores_more),
            unanswered_draws=unanswered)

    def axes(self) -> dict[str, list[str]]:
        """Each input's values, as the words cells are named by."""
        return {"opponent": list(self.grid["opponents"]), "reading": list(self.grid["readings"]),
                "score": list(self.grid["scores"]),
                "further hand trap": [str(share) for share in self.grid["further hand trap"]],
                "kept card": [f"{weight:g}" for weight in self.grid["kept card"]]}

    def holds_more(self, index: int) -> bool:
        """Whether a list holds the copies from which the --scores-more hands stand for it."""
        more = self.config.get("more_copies")
        core, choice, _ = self.lists[index]
        return bool(more) and {**self.config["cores"][core], **choice}.get(more["card"], 0) >= more["from"]

    def models(self, opponent: str, reading: str, score: str,
               shares: Sequence[str]) -> tuple[float, dict[str, tuple[Model, Model]]]:
        """The counter's model for one opponent, reading and score, at each further-hand-trap share.

        Returns:
            (the measured share, share name -> (model, model for lists with more copies)).
        """
        config = {**self.config, "opponent": {**self.config["opponent"], **self.grid["opponents"][opponent]}}
        shape = self.grid["scores"][score]
        if score not in self._shaped:
            if shape is None:
                self._shaped[score] = (self.records, self.records_more)
            else:
                shaped = reshape(shape["power"], shape["at"])
                self._shaped[score] = (reshaped(self.records, shaped, self.kept),
                                       reshaped(self.records_more, shaped, self.kept))
        records, records_more = self._shaped[score]
        rows = kind_rows(self.kinds, count.measurements_of(records, self.classes, config, self.kept, reading))
        rows_more = (kind_rows(self.kinds, count.measurements_of(records_more, self.classes, config,
                                                                  self.kept, reading))
                     if records_more else rows)
        measured = count.second_hit_share_of(records, self.kept, config, reading)[0]
        target = config["opponent"]
        hands = count.hands_of_opponent(target)

        def model(share: float, table: dict) -> Model:
            return Model(kinds=self.kinds, rows=table, opponent=count.opposing_cards(target),
                         deck_size=target["deck_size"], draws=target["draws"], second_hit=share,
                         unanswered_draws=self.unanswered_draws, monster_roles=self.monster_roles,
                         hand_size=target["hand_size"], one_a_turn=frozenset(target.get("one_a_turn", [])),
                         hands=hands)

        found = {}
        for name in shares:
            share = measured if name == "measured" else float(name)
            found[name] = (model(share, rows), model(share, rows_more))
        return measured, found

    def block(self, opponent: str, reading: str, score: str) -> tuple[float, dict[str, list[float]]]:
        """Every list's value in every cell with this opponent, reading and score.

        Returns:
            (the measured share, "share | kept" -> the lists' values in the lists' order).
        """
        axes = self.axes()
        curves = {name: linear(float(name), self.config["opponent"]["hand_size"]) for name in axes["kept card"]}
        measured, models = self.models(opponent, reading, score, axes["further hand trap"])
        values: dict[str, list[float]] = {}
        for share, (model, model_more) in models.items():
            valuers = (Valuer(model, self.table.keys, curves), Valuer(model_more, self.table.keys, curves))
            columns: dict[str, list[float]] = {name: [] for name in curves}
            for index, (deals, fill) in enumerate(zip(self.deals, self.fills)):
                for name, value in valuers[self.holds_more(index)].list(deals, fill).items():
                    columns[name].append(value)
            for name, column in columns.items():
                values[JOIN.join((share, name))] = column
        return measured, values


SETUP: Setup | None = None


def _block(block: tuple[str, str, str]) -> tuple[tuple[str, str, str], float, dict[str, list[float]]]:
    assert SETUP is not None
    measured, values = SETUP.block(*block)
    return block, measured, values


def recount(setup: Setup, workers: int) -> dict:
    """The whole grid: every list's value in every cell."""
    global SETUP
    SETUP = setup
    axes = setup.axes()
    blocks = list(itertools.product(axes["opponent"], axes["reading"], axes["score"]))
    result: dict = {
        "axes": axes, "reference": setup.grid["reference"],
        "lists": [{"core": core, "copies": choice, "non_engine": build[-1]} for core, choice, build in setup.lists],
        "measured": {}, "values": {},
    }
    started = time.time()
    with multiprocessing.get_context("fork").Pool(workers) as pool:
        for done, (block, measured, values) in enumerate(pool.imap_unordered(_block, blocks), 1):
            result["measured"][JOIN.join(block)] = measured
            for rest, column in values.items():
                result["values"][JOIN.join((*block, rest))] = column
            print(f"  {done}/{len(blocks)} {JOIN.join(block)}  ({time.time() - started:.0f} s)",
                  file=sys.stderr, flush=True)
    return result


def read_result(path: str) -> dict:
    """A file written by --out, or the same file compressed with gzip (.gz)."""
    if path.endswith(".gz"):
        with gzip.open(path, "rt") as file:
            return dict(json.load(file))
    return dict(json.loads(Path(path).read_text()))


def cells_of(result: Mapping) -> dict[tuple[str, ...], list[float]]:
    """Cell -> the lists' values, a cell being one value per input in AXES order."""
    return {tuple(key.split(JOIN)): column for key, column in result["values"].items()}


def label(entry: Mapping, varied: Sequence[str]) -> str:
    return (f"{entry['core']:14s} " + " ".join(f"{entry['copies'][name]:>3d}" for name in varied)
            + f" {entry['non_engine']:>4d}")


def where_it_turns(result: Verdict, axes: Mapping[str, Sequence[str]]) -> str:
    """In words: along which input alone a decision changes sign, or that it takes two."""
    if result.holds:
        return ""
    if result.alone:
        return "; ".join(f"{name} at {', '.join(values)}" for name, values in result.alone.items())
    if result.together is not None:
        return "only with two or more inputs moved, e.g. " + JOIN.join(result.together)
    return "level at the reference cell"


def restricted(cells: Mapping[tuple[str, ...], list[float]], axes: Mapping[str, Sequence[str]],
               ruled: Mapping[str, Sequence]) -> tuple[dict[tuple[str, ...], list[float]], dict[str, list[str]]]:
    """The cells in which every ruled input has one of its ruled values, and the axes of that part."""
    kept = {name: [str(value) for value in ruled[name]] if name in ruled else list(axes[name]) for name in AXES}
    unknown = [f"{name}: {value}" for name in AXES for value in kept[name] if value not in axes[name]]
    if unknown:
        raise SystemExit(f"'ruled' in the grid file names values that are not in the grid: {unknown}")
    return ({cell: column for cell, column in cells.items()
             if all(value in kept[name] for name, value in zip(AXES, cell))}, kept)


def report(result: Mapping, decisions: Sequence[Decision], varied: Sequence[str], top: int = 5,
           ruled: Mapping[str, Sequence] | None = None) -> None:
    axes, reference = result["axes"], result["reference"]
    cells = cells_of(result)
    lists = result["lists"]
    home = tuple(str(reference[name]) for name in AXES)
    print(f"THE GRID: {len(cells)} cells, {len(lists)} lists. A cell is one value of each input:")
    for name in AXES:
        print(f"   {name:18s} " + "; ".join(f"[{value}]" if value == home[AXES.index(name)] else value
                                             for value in axes[name]))
    print("   [ ] marks the reference cell, where the record's last count was printed.")
    shares = sorted(result["measured"].values())
    print(f"   'measured' for a further hand trap is read in each cell: {shares[0]:.2f} to {shares[-1]:.2f}.")

    values = cells[home]
    order = sorted(range(len(lists)), key=lambda index: -values[index])
    print("\n0. THE REFERENCE CELL, for checking against the record's count"
          f"\n   {'rank':>4s} {'core':14s} " + " ".join(f"{name[:3]:>3s}" for name in varied) + f" {'NE':>4s} {'value':>6s}")
    as_is = [index for index, entry in enumerate(lists) if entry.get("as_is")]
    for index in [*order[:top], *(index for index in as_is if index not in order[:top])]:
        print(f"   {order.index(index) + 1:4d} {label(lists[index], varied)} {values[index]:6.1f}"
              + ("   (the core as it is)" if index in as_is else ""))

    verdicts = [(decision, verdict({cell: gain(decision, column).mean for cell, column in cells.items()},
                                   axes, reference),
                 gain(decision, values)) for decision in decisions]
    holding = [entry for entry in verdicts if entry[1].holds]
    print(f"\n1. DECISIONS: {len(holding)} of {len(verdicts)} keep their sign in every cell."
          "\n   The number is what the second list is worth more than the first, averaged over the pairs of"
          "\n   lists that differ in that way alone; + is for the change, - against. 'ref' is the reference"
          "\n   cell, 'pairs there' the smallest and largest single pair in it, then the range of the average"
          "\n   over all cells and how many cells have the other sign.")
    for title, wanted in (("HOLD IN EVERY CELL", True), ("DO NOT", False)):
        print(f"\n   {title}")
        print(f"   {'':68s} {'ref':>6s} {'pairs there':>15s} {'all cells':>15s} {'against':>9s}")
        for decision, result_, there in verdicts:
            if result_.holds != wanted:
                continue
            print(f"   {decision.name[:68]:68s} {result_.reference:+6.1f} "
                  f"{f'{there.low:+.1f} to {there.high:+.1f}':>15s} "
                  f"{f'{result_.low:+.1f} to {result_.high:+.1f}':>15s} {result_.against:>4d}/{result_.cells:<4d}"
                  + (f"  turns: {where_it_turns(result_, axes)}" if not wanted else ""))

    print("\n   WHICH INPUT turns a decision over when it alone is moved from the reference cell:")
    for name in AXES:
        turned = sum(1 for _, result_, _ in verdicts if name in result_.alone)
        print(f"   {name:18s} {turned:3d} of {len(verdicts)}")
    both = sum(1 for _, result_, _ in verdicts if not result_.holds and not result_.alone and result_.together)
    print(f"   {'two or more only':18s} {both:3d} of {len(verdicts)}")

    if ruled:
        part, part_axes = restricted(cells, axes, ruled)
        inside = [(decision, verdict({cell: gain(decision, column).mean for cell, column in part.items()},
                                     part_axes, reference)) for decision in decisions]
        print(f"\n   AT THE RULINGS IN FORCE ({len(part)} cells): the inputs Zach has ruled are held to his words"
              "\n   and only the others move.")
        for name in AXES:
            print(f"   {name:18s} " + ("; ".join(part_axes[name]) if name in ruled else "every value (not ruled)"))
        kept_there = [entry for entry in inside if entry[1].holds]
        print(f"   {len(kept_there)} of {len(inside)} decisions keep their sign in every one of these cells:")
        print(f"   {'':68s} {'ref':>6s} {'these cells':>15s}")
        for decision, result_ in kept_there:
            print(f"   {decision.name[:68]:68s} {result_.reference:+6.1f} "
                  f"{f'{result_.low:+.1f} to {result_.high:+.1f}':>15s}")
        print("   The rest change sign inside these cells:")
        for decision, result_ in inside:
            if not result_.holds:
                print(f"   {decision.name[:68]:68s} {result_.reference:+6.1f} "
                      f"{f'{result_.low:+.1f} to {result_.high:+.1f}':>15s}  turns: {where_it_turns(result_, part_axes)}")

    print("\n2. MARGINS: what each decision says for any smallest difference that matters")
    for decision, result_, _ in verdicts:
        print(f"   {decision.name[:68]:68s} {band(result_)}")

    best = {cell: max(range(len(lists)), key=lambda index: column[index]) for cell, column in cells.items()}
    winners: dict[int, int] = {}
    for index in best.values():
        winners[index] = winners.get(index, 0) + 1
    print(f"\n3. THE BEST LIST of each cell: {len(winners)} different lists over {len(cells)} cells")
    print(f"   {'cells':>5s} {'core':14s} " + " ".join(f"{name[:3]:>3s}" for name in varied) + f" {'NE':>4s}")
    for index, won in sorted(winners.items(), key=lambda item: -item[1])[:top * 2]:
        print(f"   {won:5d} {label(lists[index], varied)}")
    print("   Non-engine cards in the best list, by the points for a kept card (fewest to most over the"
          " other inputs):")
    at = AXES.index("kept card")
    for weight in axes["kept card"]:
        held = [lists[index]["non_engine"] for cell, index in best.items() if cell[at] == weight]
        print(f"   {weight:>4s}: {min(held)} to {max(held)}")
    print("\n   THE LIST EACH VALUE IMPLIES: the best list when one input is moved and the others stay at"
          "\n   the reference cell")
    print(f"   {'':46s} {'core':14s} " + " ".join(f"{name[:3]:>3s}" for name in varied) + f" {'NE':>4s} {'value':>6s}")
    for at, name in enumerate(AXES):
        for value in axes[name]:
            cell = home[:at] + (value,) + home[at + 1:]
            print(f"   {f'{name}: {value}'[:46]:46s} {label(lists[best[cell]], varied)} {cells[cell][best[cell]]:6.1f}")
    ranks = {index: [sorted(column, reverse=True).index(column[index]) + 1 for column in cells.values()]
             for index in as_is}
    for index, places in ranks.items():
        print(f"   The {lists[index]['core']} list as it is ranks {min(places)} to {max(places)} of {len(lists)}.")

    print(f"\nK0: {len(holding)} of {len(verdicts)} decisions hold in every cell. "
          + ("Something holds: the inputs are not the whole question."
             if holding else "NOTHING HOLDS: the inputs are the whole question; settle them before building."))


def mark_as_is(result: dict, config: Mapping) -> None:
    """Mark the lists that are a core with no varied card changed."""
    for entry in result["lists"]:
        entry["as_is"] = all(config["cores"][entry["core"]][name] == copies
                             for name, copies in entry["copies"].items())


def add_inputs(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--config", required=True, help="A hand-kinds file (config/*_hand_kinds.json)")
    parser.add_argument("--space", required=True, help="The build-space file (config/*_build_space.json)")
    parser.add_argument("--grid", required=True, help="An input-grid file (config/*_input_grid.json)")
    parser.add_argument("--scores", nargs="+", required=True,
                        help="Result files of score_hand_traps.py --opponent first --sets")
    parser.add_argument("--scores-more", nargs="+", default=[],
                        help="The same hands scored on decks holding the config's 'more_copies' of its card")
    parser.add_argument("--draws", nargs="+", required=True,
                        help="Result files with hands scored against the card that draws")
    parser.add_argument("--draw-price", type=float, default=50, help="The price a draw was scored at (default: 50)")
    parser.add_argument("--kept", type=float, default=25,
                        help="Points a non-engine card in hand was scored at in the result files (default: 25)")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    add_inputs(parser)
    parser.add_argument("--out", help="Write every list's value in every cell to this file")
    parser.add_argument("--from", dest="saved",
                        help="Print the report of a file written by --out (or that file gzipped); counts nothing")
    parser.add_argument("--workers", type=int, default=2, help="Processes to count with (default: 2)")
    parser.add_argument("--top", type=int, default=5, help="Lists to print from the top (default: 5)")
    args = parser.parse_args()

    config = json.loads(Path(args.config).read_text())
    if args.saved:
        result = read_result(args.saved)
    else:
        result = recount(Setup.read(args), args.workers)
        mark_as_is(result, config)
        if args.out:
            Path(args.out).parent.mkdir(parents=True, exist_ok=True)
            Path(args.out).write_text(json.dumps(result))
    lists = [(entry["core"], entry["copies"], ()) for entry in result["lists"]]
    report(result, decisions_of(lists, config["cores"], config["vary"]), list(config["vary"]), args.top,
           json.loads(Path(args.grid).read_text()).get("ruled"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
