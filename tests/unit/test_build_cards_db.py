"""Unit tests for scripts/build_cards_db.py (merging BabelCDB files into cards.cdb)."""

import sqlite3
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parents[2] / "scripts"))

import build_cards_db


def make_cdb(path: Path, cards: dict) -> None:
    """Create a minimal card database with the given {id: name} rows."""
    conn = sqlite3.connect(path)
    conn.execute("CREATE TABLE datas (id INTEGER PRIMARY KEY, atk INTEGER)")
    conn.execute("CREATE TABLE texts (id INTEGER PRIMARY KEY, name TEXT)")
    for card_id, name in cards.items():
        conn.execute("INSERT INTO datas VALUES (?, ?)", (card_id, 1000))
        conn.execute("INSERT INTO texts VALUES (?, ?)", (card_id, name))
    conn.commit()
    conn.close()


def read_names(path: Path) -> dict:
    """Return {id: name} for every card present in both tables."""
    conn = sqlite3.connect(path)
    rows = conn.execute(
        "SELECT d.id, t.name FROM datas d JOIN texts t ON t.id = d.id"
    ).fetchall()
    conn.close()
    return dict(rows)


@pytest.fixture
def babel_dir(tmp_path):
    """A fake BabelCDB checkout with one file of every kind."""
    babel = tmp_path / "BabelCDB"
    babel.mkdir()
    make_cdb(babel / "cards.cdb", {1: "Base One", 2: "Base Two"})
    make_cdb(babel / "release-abcd.cdb", {2: "Release Overwrite", 3: "Released"})
    make_cdb(babel / "prerelease-efgh.cdb", {3: "Prerelease Overwrite", 100000001: "Announced"})
    make_cdb(babel / "cards-rush.cdb", {900: "Rush"})
    make_cdb(babel / "prerelease-cards-rush.cdb", {901: "Rush Prerelease"})
    make_cdb(babel / "cards-skills.cdb", {902: "Skill"})
    make_cdb(babel / "cards-unofficial.cdb", {903: "Unofficial"})
    make_cdb(babel / "goat-entries.cdb", {904: "Goat"})
    return babel


class TestMerge:
    """Test merging BabelCDB files."""

    def test_merges_release_and_prerelease(self, babel_dir, tmp_path):
        """Base, release and prerelease cards all end up in the output."""
        output = tmp_path / "out.cdb"

        total = build_cards_db.merge(babel_dir, output, include_prerelease=True)

        assert total == 4
        assert set(read_names(output)) == {1, 2, 3, 100000001}

    def test_earlier_files_win_on_conflict(self, babel_dir, tmp_path):
        """cards.cdb beats release files, release files beat prerelease files."""
        output = tmp_path / "out.cdb"

        build_cards_db.merge(babel_dir, output, include_prerelease=True)

        names = read_names(output)
        assert names[2] == "Base Two"
        assert names[3] == "Released"

    def test_no_prerelease_flag(self, babel_dir, tmp_path):
        """Prerelease files are skipped when include_prerelease is False."""
        output = tmp_path / "out.cdb"

        total = build_cards_db.merge(babel_dir, output, include_prerelease=False)

        assert total == 3
        assert 100000001 not in read_names(output)

    def test_excludes_rush_skill_unofficial_goat(self, babel_dir, tmp_path):
        """Rush, Skill, unofficial and GOAT files are never merged."""
        output = tmp_path / "out.cdb"

        build_cards_db.merge(babel_dir, output, include_prerelease=True)

        assert not {900, 901, 902, 903, 904} & set(read_names(output))

    def test_existing_output_is_backed_up(self, babel_dir, tmp_path):
        """An existing database is kept as <output>.bak."""
        output = tmp_path / "out.cdb"
        make_cdb(output, {7: "Old"})

        build_cards_db.merge(babel_dir, output, include_prerelease=True)

        assert read_names(tmp_path / "out.cdb.bak") == {7: "Old"}
        assert 7 not in read_names(output)

    def test_source_files_are_not_modified(self, babel_dir, tmp_path):
        """The BabelCDB checkout is left untouched."""
        build_cards_db.merge(babel_dir, tmp_path / "out.cdb", include_prerelease=True)

        assert read_names(babel_dir / "cards.cdb") == {1: "Base One", 2: "Base Two"}

    def test_missing_base_file_raises(self, tmp_path):
        """A directory without cards.cdb is rejected."""
        empty = tmp_path / "empty"
        empty.mkdir()

        with pytest.raises(FileNotFoundError):
            build_cards_db.merge(empty, tmp_path / "out.cdb", include_prerelease=True)
