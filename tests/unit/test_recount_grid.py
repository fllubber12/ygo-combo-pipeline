"""Unit tests for how scripts/recount_grid.py and scripts/deal_ledger.py read a counted grid (no engine)."""

import gzip
import json
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))

import deal_ledger
import recount_grid as grid

from ygo_combo.input_grid import decisions_of, verdict

CORES = {"a": {"X": 0, "Y": 1}, "b": {"X": 1, "Y": 1}}
VARY = {"X": [0, 1], "Y": [0, 1]}
LISTS = [{"core": core, "copies": {"X": x, "Y": y}, "non_engine": 20 - x - y}
         for core in CORES for x in VARY["X"] for y in VARY["Y"]]
AXES = {"opponent": ["17", "11"], "reading": ["expected"], "score": ["as scored"],
        "further hand trap": ["measured"], "kept card": ["10", "25"]}
REFERENCE = {"opponent": "17", "reading": "expected", "score": "as scored",
             "further hand trap": "measured", "kept card": 25}


def result():
    """X earns its slot only at 10 a kept card; Y costs one in every cell; core b is ahead everywhere."""
    values = {}
    for opponent in AXES["opponent"]:
        for weight in AXES["kept card"]:
            column = [100 + (2 if weight == "10" else -1) * entry["copies"]["X"] - 3 * entry["copies"]["Y"]
                      + (5 if entry["core"] == "b" else 0) for entry in LISTS]
            values[grid.JOIN.join((opponent, "expected", "as scored", "measured", weight))] = column
    return {"axes": AXES, "reference": REFERENCE, "lists": [dict(entry) for entry in LISTS],
            "measured": {"17 | expected | as scored": 0.9, "11 | expected | as scored": 0.8}, "values": values}


def as_lists(found):
    return [(entry["core"], entry["copies"], ()) for entry in found["lists"]]


class TestCells:
    def test_a_cell_is_one_value_of_each_input_in_order(self):
        cells = grid.cells_of(result())
        assert len(cells) == 4
        assert cells[("11", "expected", "as scored", "measured", "10")][1] == 97     # X 0, Y 1 on core a

    def test_the_cores_as_they_are_are_marked(self):
        found = result()
        grid.mark_as_is(found, {"cores": CORES})
        assert [entry["as_is"] for entry in found["lists"]] == [False, True, False, False, False, False, False, True]


class TestSavedResult:
    def test_a_saved_grid_reads_the_same_plain_or_gzipped(self, tmp_path):
        plain, packed = tmp_path / "grid.json", tmp_path / "grid.json.gz"
        plain.write_text(json.dumps(result()))
        with gzip.open(packed, "wt") as file:
            json.dump(result(), file)
        assert grid.read_result(str(plain)) == grid.read_result(str(packed)) == result()


class TestReport:
    def verdicts(self):
        found = result()
        cells = grid.cells_of(found)
        return {decision.name: verdict({cell: grid.gain(decision, column).mean for cell, column in cells.items()},
                                       AXES, REFERENCE)
                for decision in decisions_of(as_lists(found), CORES, VARY)}

    def test_a_decision_that_turns_with_the_weight_says_so_in_words(self):
        turns = self.verdicts()["a: X, copy 1, for a non-engine card"]
        assert not turns.holds and turns.reference == pytest.approx(-1)
        assert grid.where_it_turns(turns, AXES) == "kept card at 10"

    def test_a_decision_that_holds_has_nowhere_to_turn(self):
        holds = self.verdicts()["a: Y, copy 1, for a non-engine card"]
        assert holds.holds and grid.where_it_turns(holds, AXES) == ""

    def test_the_report_counts_what_holds_and_names_the_kill_criterion(self, capsys):
        found = result()
        grid.mark_as_is(found, {"cores": CORES})
        grid.report(found, decisions_of(as_lists(found), CORES, VARY), list(VARY))
        printed = capsys.readouterr().out
        assert "THE GRID: 4 cells, 8 lists" in printed
        # Holding: Y's copy and the X-for-Y swap on each core, and core b for core a. Turning: X's copy on each
        assert "K0: 5 of 7 decisions hold in every cell. Something holds" in printed
        assert "kept card            2 of 7" in printed

    def test_what_holds_with_the_ruled_inputs_held_to_their_rulings(self, capsys):
        found = result()
        grid.mark_as_is(found, {"cores": CORES})
        grid.report(found, decisions_of(as_lists(found), CORES, VARY), list(VARY), ruled={"kept card": [25]})
        printed = capsys.readouterr().out
        # At 25 a kept card alone, X's copy costs a slot whatever the opponent: all seven hold
        assert "AT THE RULINGS IN FORCE (2 cells)" in printed
        assert "7 of 7 decisions keep their sign in every one of these cells" in printed

    def test_the_ruled_part_of_the_grid(self):
        part, axes = grid.restricted(grid.cells_of(result()), AXES, {"kept card": [25], "opponent": ["11"]})
        assert list(part) == [("11", "expected", "as scored", "measured", "25")]
        assert axes["kept card"] == ["25"] and axes["reading"] == ["expected"]
        with pytest.raises(SystemExit):
            grid.restricted(grid.cells_of(result()), AXES, {"kept card": [30]})

    def test_nothing_holding_is_said_plainly(self, capsys):
        found = result()
        for key, column in found["values"].items():
            if key.startswith("11"):
                found["values"][key] = [200 - value for value in column]
        grid.mark_as_is(found, {"cores": CORES})
        grid.report(found, decisions_of(as_lists(found), CORES, VARY), list(VARY))
        assert "NOTHING HOLDS" in capsys.readouterr().out


class TestNamingAList:
    SETUP = SimpleNamespace(config={"cores": CORES, "vary": VARY}, lists=as_lists({"lists": LISTS}))

    def test_a_core_by_its_name_is_the_core_as_it_is(self):
        assert deal_ledger.find_list(self.SETUP, "a") == 1
        assert deal_ledger.find_list(self.SETUP, "b") == 7

    def test_a_varied_card_set_differently(self):
        assert deal_ledger.find_list(self.SETUP, "a; X=1; Y = 0") == 2

    def test_an_unknown_core_card_or_list_is_refused(self):
        for name in ("c", "a; Z=1", "a; X=3"):
            with pytest.raises(SystemExit):
                deal_ledger.find_list(self.SETUP, name)
