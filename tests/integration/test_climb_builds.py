"""The climb's report, run as a command on the Toon Chimera build space with no hands scored.

Requires cards.cdb (card names). No engine: --report scores nothing.
"""

import json
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]

pytestmark = pytest.mark.skipif(not (ROOT / "cards.cdb").exists(), reason="cards.cdb not available")


def report(directory: Path, *options: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "climb_builds.py"), "--dir", str(directory),
         "--builds", "config/toon_chimera_build_test.json", "--max-builds", "6", "--report", *options],
        cwd=ROOT, capture_output=True, text=True, timeout=300, check=False)


class TestBaseListOutsideTheBuildsFollowed:
    """The imported list has 17 non-engine cards; the builds followed here have 14 to 16."""

    OPTIONS = ("--deck-size", "40-40", "--non-engine", "14-16", "--trap-chance", "0.3376", "--leaders", "3")

    def test_the_base_list_is_still_reported(self, tmp_path):
        run = report(tmp_path, *self.OPTIONS)

        assert run.returncode == 0, run.stderr
        assert "  base      40 cards, 17 non-engine: value " in run.stdout

    def test_the_base_list_is_not_followed(self, tmp_path):
        run = report(tmp_path, *self.OPTIONS)

        assert run.returncode == 0, run.stderr
        best = json.loads((tmp_path / "best.json").read_text())
        assert best["base_numbers"]["non_engine"] == 17
        assert best["best"]
        assert all(14 <= entry["non_engine"] <= 16 for entry in best["best"])

    def test_a_second_run_reads_the_first_ones_list(self, tmp_path):
        report(tmp_path, *self.OPTIONS)
        saved = json.loads((tmp_path / "best.json").read_text())["best"]

        second = report(tmp_path, *self.OPTIONS)

        assert saved
        assert second.returncode == 0, second.stderr
        assert json.loads((tmp_path / "best.json").read_text())["best"]


class TestUnbeatenBuilds:
    def test_without_a_trap_chance_the_unbeaten_builds_are_written_as_before(self, tmp_path):
        run = report(tmp_path)

        assert run.returncode == 0, run.stderr
        assert "unbeaten" in run.stdout
        assert "unbeaten" in json.loads((tmp_path / "leaders.json").read_text())
        assert not (tmp_path / "best.json").exists()
