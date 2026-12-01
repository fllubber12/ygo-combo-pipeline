#!/usr/bin/env python3
"""
Build cards.cdb from a ProjectIgnis/BabelCDB checkout.

BabelCDB splits card data across several SQLite files: cards.cdb holds the
merged official pool, release-*.cdb holds sets that are out but not merged
yet, and prerelease-*.cdb holds announced cards that still use temporary
passcodes. This script merges them into the single cards.cdb the pipeline
reads. Rush Duel, Skill, unofficial and GOAT files are left out.

Usage:
    git clone --depth 1 https://github.com/ProjectIgnis/BabelCDB.git /path/to/BabelCDB
    python scripts/build_cards_db.py /path/to/BabelCDB
    python scripts/build_cards_db.py /path/to/BabelCDB --no-prerelease --output cards.cdb

An existing output file is kept next to the new one as <output>.bak.
"""

import argparse
import shutil
import sqlite3
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
BASE_FILE = "cards.cdb"
EXCLUDED_MARKERS = ("rush", "skills", "unofficial", "goat")
TABLES = ("datas", "texts")


def select_sources(babel_dir: Path, include_prerelease: bool) -> list[Path]:
    """Return the extra .cdb files to merge on top of cards.cdb, in merge order.

    Args:
        babel_dir: Path to a BabelCDB checkout.
        include_prerelease: Whether to include prerelease-*.cdb files.

    Returns:
        release-*.cdb files followed by prerelease-*.cdb files, each sorted by name.
    """
    def wanted(path: Path) -> bool:
        return not any(marker in path.name for marker in EXCLUDED_MARKERS)

    sources = sorted(p for p in babel_dir.glob("release-*.cdb") if wanted(p))
    if include_prerelease:
        sources += sorted(p for p in babel_dir.glob("prerelease-*.cdb") if wanted(p))
    return sources


def count_cards(conn: sqlite3.Connection) -> int:
    """Return the number of rows in the datas table."""
    return int(conn.execute("SELECT COUNT(*) FROM datas").fetchone()[0])


def merge(babel_dir: Path, output: Path, include_prerelease: bool) -> int:
    """Merge BabelCDB files into one database.

    Cards already present (by id) are never overwritten, so cards.cdb wins over
    release files and release files win over prerelease files.

    Args:
        babel_dir: Path to a BabelCDB checkout.
        output: Path of the merged database to write.
        include_prerelease: Whether to include prerelease-*.cdb files.

    Returns:
        Number of cards in the merged database.

    Raises:
        FileNotFoundError: If babel_dir does not contain cards.cdb.
    """
    base = babel_dir / BASE_FILE
    if not base.exists():
        raise FileNotFoundError(f"{base} not found - is {babel_dir} a BabelCDB checkout?")

    tmp = output.with_name(output.name + ".tmp")
    shutil.copyfile(base, tmp)

    conn = sqlite3.connect(tmp.resolve().as_uri(), uri=True)
    try:
        print(f"  {BASE_FILE}: {count_cards(conn)} cards")
        for source in select_sources(babel_dir, include_prerelease):
            before = count_cards(conn)
            conn.execute("ATTACH DATABASE ? AS src", (f"{source.resolve().as_uri()}?mode=ro",))
            for table in TABLES:
                conn.execute(
                    f"INSERT INTO main.{table} SELECT * FROM src.{table} "
                    f"WHERE id NOT IN (SELECT id FROM main.{table})"
                )
            conn.commit()
            conn.execute("DETACH DATABASE src")
            print(f"  {source.name}: +{count_cards(conn) - before} cards")
        total = count_cards(conn)
        conn.execute("VACUUM")
    finally:
        conn.close()

    if output.exists():
        backup = output.with_name(output.name + ".bak")
        shutil.copyfile(output, backup)
        print(f"Previous database kept as {backup}")
    tmp.replace(output)
    return total


def main() -> int:
    parser = argparse.ArgumentParser(description="Build cards.cdb from a BabelCDB checkout")
    parser.add_argument("babel_dir", type=Path, help="Path to a ProjectIgnis/BabelCDB checkout")
    parser.add_argument(
        "--output", "-o", type=Path, default=REPO_ROOT / "cards.cdb",
        help="Merged database to write (default: cards.cdb in the project root)",
    )
    parser.add_argument(
        "--no-prerelease", action="store_true",
        help="Leave out prerelease-*.cdb (announced cards with temporary passcodes)",
    )
    args = parser.parse_args()

    try:
        print(f"Merging {args.babel_dir} -> {args.output}")
        total = merge(args.babel_dir, args.output, include_prerelease=not args.no_prerelease)
    except (FileNotFoundError, sqlite3.Error) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    print(f"Wrote {args.output} with {total} cards")
    return 0


if __name__ == "__main__":
    sys.exit(main())
