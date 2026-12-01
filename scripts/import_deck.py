#!/usr/bin/env python3
"""
Import a .ydk decklist for use with the combo pipeline.

Reads a .ydk file (as exported by EDOPro, YGOPRODeck, etc.), checks every card
against cards.cdb and the card scripts, and writes two files:

    config/<name>_deck.json         main, extra and side deck passcodes
    config/<name>_roles.json        one entry per main deck card, for you to classify
    config/<name>_evaluation.json   which cards make a good end board, for you to fill in

Usage:
    python scripts/import_deck.py decklists/my_deck.ydk
    python scripts/import_deck.py decklists/my_deck.ydk --name my_deck
    python scripts/run_pipeline.py --deck config/my_deck_deck.json \\
        --roles config/my_deck_roles.json --evaluation config/my_deck_evaluation.json \\
        --samples 100

Nothing is written if a card is missing from cards.cdb, has no script, or is in
the wrong part of the deck. Existing roles and evaluation files are kept unless
--force is given.
"""

import argparse
import json
import os
import sqlite3
import sys
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]

# Card type flags (constant.lua in the card scripts)
TYPE_MONSTER = 0x1
TYPE_NORMAL = 0x10
TYPE_EFFECT = 0x20
TYPE_FUSION = 0x40
TYPE_SYNCHRO = 0x2000
TYPE_XYZ = 0x800000
TYPE_PENDULUM = 0x1000000
TYPE_LINK = 0x4000000
EXTRA_DECK_TYPES = TYPE_FUSION | TYPE_SYNCHRO | TYPE_XYZ | TYPE_LINK

SCRIPT_FOLDERS = ("official", "pre-release", "")
MAIN_DECK_RANGE = (40, 60)
EXTRA_DECK_MAX = 15
SIDE_DECK_MAX = 15
MAX_COPIES = 3


@dataclass
class Deck:
    """A parsed decklist: passcodes, one entry per copy."""
    main: list[int] = field(default_factory=list)
    extra: list[int] = field(default_factory=list)
    side: list[int] = field(default_factory=list)

    def all_codes(self) -> list[int]:
        """Unique passcodes across all three sections, in first-seen order."""
        return list(dict.fromkeys(self.main + self.extra + self.side))


@dataclass(frozen=True)
class Card:
    """The card database fields the import needs."""
    code: int
    name: str
    type: int
    alias: int

    @property
    def is_extra_deck(self) -> bool:
        return bool(self.type & EXTRA_DECK_TYPES)

    @property
    def needs_script(self) -> bool:
        """Normal Monsters have no script; everything else does."""
        is_plain_normal = (
            self.type & TYPE_MONSTER
            and self.type & TYPE_NORMAL
            and not self.type & (TYPE_EFFECT | TYPE_PENDULUM)
        )
        return not is_plain_normal


@dataclass
class Report:
    """Problems found in a deck. Errors block the import; warnings do not."""
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)


def parse_ydk(text: str) -> Deck:
    """Parse .ydk text into a Deck.

    Args:
        text: Contents of a .ydk file.

    Returns:
        The parsed deck.

    Raises:
        ValueError: If a card line is not a number or appears before any section.
    """
    deck = Deck()
    sections = {"#main": deck.main, "#extra": deck.extra, "!side": deck.side}
    current: list[int] | None = None

    for number, raw in enumerate(text.splitlines(), start=1):
        line = raw.strip()
        if not line:
            continue
        if line.lower() in sections:
            current = sections[line.lower()]
            continue
        if line.startswith(("#", "!")):
            continue  # comment such as "#created by ..."
        if not line.isdigit():
            raise ValueError(f"line {number}: expected a card passcode, got {line!r}")
        if current is None:
            raise ValueError(f"line {number}: card listed before #main, #extra or !side")
        current.append(int(line))

    return deck


def lookup_cards(codes: list[int], db_path: Path) -> dict[int, Card]:
    """Look up cards in cards.cdb.

    Args:
        codes: Passcodes to look up.
        db_path: Path to cards.cdb.

    Returns:
        Card for each passcode that exists in the database; missing ones are absent.
    """
    cards: dict[int, Card] = {}
    conn = sqlite3.connect(db_path.resolve().as_uri() + "?mode=ro", uri=True)
    try:
        for code in codes:
            row = conn.execute(
                "SELECT t.name, d.type, d.alias FROM datas d JOIN texts t ON t.id = d.id "
                "WHERE d.id = ?",
                (code,),
            ).fetchone()
            if row:
                cards[code] = Card(code=code, name=row[0], type=row[1], alias=row[2] or 0)
    finally:
        conn.close()
    return cards


def find_script(card: Card, scripts_path: Path) -> Path | None:
    """Find a card's Lua script, falling back to the card it is an alternate art of."""
    for code in dict.fromkeys((card.code, card.alias)):
        if not code:
            continue
        for folder in SCRIPT_FOLDERS:
            candidate = scripts_path / folder / f"c{code}.lua"
            if candidate.exists():
                return candidate
    return None


def check_deck(deck: Deck, cards: dict[int, Card], scripts_path: Path | None) -> Report:
    """Check a deck against the card database and card scripts.

    Args:
        deck: Parsed deck.
        cards: Result of lookup_cards for the deck's passcodes.
        scripts_path: Card scripts directory, or None to skip script checks.

    Returns:
        Report with blocking errors and non-blocking warnings.
    """
    report = Report()

    def label(code: int) -> str:
        return f"{cards[code].name} ({code})"

    for code in deck.all_codes():
        if code not in cards:
            report.errors.append(
                f"{code}: not in cards.cdb (rebuild it with scripts/build_cards_db.py "
                "if the card is new)"
            )

    if scripts_path is None:
        report.warnings.append(
            "card scripts were not checked (YGOPRO_SCRIPTS_PATH is not set)"
        )
    else:
        for code in deck.all_codes():
            card = cards.get(code)
            if card and card.needs_script and find_script(card, scripts_path) is None:
                report.errors.append(f"{label(code)}: no card script found under {scripts_path}")

    for code in dict.fromkeys(deck.main):
        if code in cards and cards[code].is_extra_deck:
            report.errors.append(f"{label(code)} is an Extra Deck card but is listed in the main deck")
    for code in dict.fromkeys(deck.extra):
        if code in cards and not cards[code].is_extra_deck:
            report.errors.append(f"{label(code)} is not an Extra Deck card but is listed in the extra deck")

    low, high = MAIN_DECK_RANGE
    if not low <= len(deck.main) <= high:
        report.warnings.append(f"main deck has {len(deck.main)} cards (expected {low}-{high})")
    if len(deck.extra) > EXTRA_DECK_MAX:
        report.warnings.append(f"extra deck has {len(deck.extra)} cards (maximum {EXTRA_DECK_MAX})")
    if len(deck.side) > SIDE_DECK_MAX:
        report.warnings.append(f"side deck has {len(deck.side)} cards (maximum {SIDE_DECK_MAX})")
    for code, copies in Counter(deck.main + deck.extra + deck.side).items():
        if copies > MAX_COPIES and code in cards:
            report.warnings.append(f"{label(code)}: {copies} copies (maximum {MAX_COPIES})")

    return report


def write_deck_files(
    deck: Deck,
    cards: dict[int, Card],
    name: str,
    output_dir: Path,
    source: str,
    force: bool = False,
) -> tuple[Path, Path, Path]:
    """Write the deck, roles and evaluation files for the pipeline.

    Args:
        deck: Parsed deck.
        cards: Result of lookup_cards for the deck's passcodes.
        name: Deck name; used in the file names.
        output_dir: Directory to write into (created if missing).
        source: Where the deck came from, recorded in the deck file.
        force: Overwrite existing roles and evaluation files.

    Returns:
        Tuple of (deck_path, roles_path, evaluation_path).
    """
    output_dir.mkdir(parents=True, exist_ok=True)
    deck_path = output_dir / f"{name}_deck.json"
    roles_path = output_dir / f"{name}_roles.json"
    evaluation_path = output_dir / f"{name}_evaluation.json"

    deck_data = {
        "name": name,
        "source": source,
        "main_deck": deck.main,
        "extra_deck": deck.extra,
        "side_deck": deck.side,
        "card_names": {str(code): cards[code].name for code in deck.all_codes() if code in cards},
    }
    deck_path.write_text(json.dumps(deck_data, indent=2) + "\n")

    if force or not roles_path.exists():
        roles_data = {
            "_instructions": (
                "Set each role to STARTER, EXTENDER, PAYOFF, UTILITY or GARNET. "
                "Cards left as UNKNOWN are treated as unclassified."
            ),
            "cards": {
                str(code): {
                    "role": "UNKNOWN",
                    "tags": [],
                    "priority_boost": 0,
                    "notes": cards[code].name,
                }
                for code in dict.fromkeys(deck.main) if code in cards
            },
            "default_role": "UNKNOWN",
        }
        roles_path.write_text(json.dumps(roles_data, indent=2) + "\n")

    if force or not evaluation_path.exists():
        evaluation_data = {
            "_instructions": (
                "List the passcodes that make an end board good for this deck. "
                "boss_monsters score in a Monster Zone; interaction_pieces score in a "
                "Monster Zone or a Spell/Trap Zone (set or face-up); "
                "gy_targets score while in the Graveyard. extra_deck_cards is a "
                "reference list to copy passcodes from and is not used for scoring."
            ),
            "tier_thresholds": {"S": 100, "A": 70, "B": 40, "C": 20},
            "score_weights": {
                "boss_monster": 50,
                "interaction_piece": 30,
                "equipped_link": 20,
                "monster_on_field": 5,
                "gy_target": 10,
            },
            "boss_monsters": [],
            "interaction_pieces": [],
            "gy_targets": [],
            "extra_deck_cards": {
                str(code): cards[code].name for code in dict.fromkeys(deck.extra) if code in cards
            },
        }
        evaluation_path.write_text(json.dumps(evaluation_data, indent=2) + "\n")

    return deck_path, roles_path, evaluation_path


def print_deck(deck: Deck, cards: dict[int, Card]) -> None:
    """Print the deck grouped by section with copy counts."""
    for title, codes in (("Main deck", deck.main), ("Extra deck", deck.extra), ("Side deck", deck.side)):
        print(f"\n{title} ({len(codes)} cards)")
        for code, copies in Counter(codes).items():
            name = cards[code].name if code in cards else "??? not in cards.cdb"
            print(f"  {copies}x {name} ({code})")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Import a .ydk decklist for the combo pipeline",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    parser.add_argument("ydk", type=Path, help="Path to the .ydk decklist")
    parser.add_argument("--name", help="Deck name for the output files (default: the file name)")
    parser.add_argument("--output-dir", type=Path, default=REPO_ROOT / "config",
                        help="Where to write the deck and roles files (default: config/)")
    parser.add_argument("--db", type=Path, default=REPO_ROOT / "cards.cdb",
                        help="Card database (default: cards.cdb in the project root)")
    parser.add_argument("--scripts-path", type=Path,
                        default=os.environ.get("YGOPRO_SCRIPTS_PATH"),
                        help="Card scripts directory (default: $YGOPRO_SCRIPTS_PATH)")
    parser.add_argument("--force", action="store_true",
                        help="Overwrite existing roles and evaluation files")
    args = parser.parse_args(argv)

    name = args.name or args.ydk.stem
    try:
        deck = parse_ydk(args.ydk.read_text())
        cards = lookup_cards(deck.all_codes(), args.db)
    except (OSError, ValueError, sqlite3.Error) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    report = check_deck(deck, cards, Path(args.scripts_path) if args.scripts_path else None)
    print_deck(deck, cards)
    print()
    for warning in report.warnings:
        print(f"WARNING: {warning}")
    for error in report.errors:
        print(f"ERROR: {error}")
    if report.errors:
        print(f"\n{len(report.errors)} error(s); nothing was written.")
        return 1

    deck_path, roles_path, evaluation_path = write_deck_files(
        deck, cards, name, args.output_dir, source=str(args.ydk), force=args.force,
    )
    print(f"Wrote {deck_path}")
    print(f"Roles file: {roles_path} (set a role for each card)")
    print(f"Evaluation file: {evaluation_path} (list the cards that make a good end board)")
    print("\nNext:")
    print(f"  python scripts/run_pipeline.py --deck {deck_path} --roles {roles_path} "
          f"--evaluation {evaluation_path} --samples 100")
    return 0


if __name__ == "__main__":
    sys.exit(main())
