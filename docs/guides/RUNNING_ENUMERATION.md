# Running Combo Enumeration

## Overview

This guide explains how to run combo enumeration from the command line. All commands
are run from the repository root and need the engine set up (see
[Getting Started](GETTING_STARTED.md) and the requirements in the [README](../../README.md)).

## The pipeline

`scripts/run_pipeline.py` connects hand sampling, parallel enumeration and ranking.

```bash
# Sample 100 hands from the default deck (config/locked_library.json)
python scripts/run_pipeline.py --samples 100 --workers 4

# Reproducible sampling, bounded search, report written to a file
python scripts/run_pipeline.py --samples 100 --seed 7 --max-depth 25 --max-paths 5000 \
    --output results/run.json

# One fixed starting hand (card names or passcodes, comma-separated)
python scripts/run_pipeline.py --hand "60764609,10000040,10000040,10000040,10000040"

# Long runs: checkpoint and resume
python scripts/run_pipeline.py --samples 500 --checkpoint-dir ./checkpoints
python scripts/run_pipeline.py --checkpoint-dir ./checkpoints --resume
```

Run `python scripts/run_pipeline.py --help` for every option.

## Running a new deck

1. Export the deck as a `.ydk` file (EDOPro, YGOPRODeck and most deck builders do this).
2. Import it:

   ```bash
   python scripts/import_deck.py path/to/my_deck.ydk
   ```

   Every card is checked against `cards.cdb` and the card scripts, and extra deck
   cards are checked to be in the extra deck. If anything is wrong nothing is
   written. A card that is missing from `cards.cdb` or has no script usually means
   the engine stack is older than the card: see [Updating the Engine](UPDATING_ENGINE.md).

3. Fill in the two files it creates next to the deck file in `config/`:

   | File | What to fill in |
   |------|-----------------|
   | `my_deck_roles.json` | A role for each main deck card: `STARTER`, `EXTENDER`, `PAYOFF`, `UTILITY` or `GARNET`. Starters are tried first, extenders are deprioritized if no starter was activated, and garnets are avoided when possible. |
   | `my_deck_evaluation.json` | The passcodes that make an end board good: `boss_monsters` and `interaction_pieces` (scored on the field) and `gy_targets` (scored in the Graveyard). The file lists the extra deck to copy passcodes from. |

   Both are optional to start with: unclassified cards are treated as `UNKNOWN`,
   and with empty lists a board scores only on how many monsters it has.

4. Run it:

   ```bash
   # One hand
   python scripts/run_pipeline.py --deck config/my_deck_deck.json \
       --roles config/my_deck_roles.json --evaluation config/my_deck_evaluation.json \
       --hand "Card Name,Card Name,Card Name,Card Name,Card Name"

   # A sample of opening hands
   python scripts/run_pipeline.py --deck config/my_deck_deck.json \
       --roles config/my_deck_roles.json --evaluation config/my_deck_evaluation.json \
       --samples 100 --max-depth 25 --max-paths 5000
   ```

### How the deck is modelled

- Opening hands are dealt from the main deck only.
- The duel's deck is the decklist with its real number of copies, minus the five
  cards in the starting hand. No filler cards are added.
- The extra deck is exactly the one in the deck file.
- The opponent has a deck of filler cards.

A deck file can also be written by hand, in either of two shapes:

```json
{"main_deck": [60764609, 60764609, 60764609], "extra_deck": [2463794]}
```

```json
{"cards": {"60764609": {"name": "Fiendsmith Engraver", "count": 3, "is_extra_deck": false}}}
```

## Other entry points

| Command | Use |
|---------|-----|
| `python scripts/random_hand_enumeration.py --max-hands 20 --max-depth 30 --max-paths 5000` | Random hands, one result file per hand in `results/` (built for overnight runs) |
| `python scripts/export_traces.py --hand "<cards>"` or `--random N` | Full action traces for pattern mining |

Both take `--deck` and `--evaluation` like `run_pipeline.py` (the random-hand script
also takes `--roles`) and default to `config/locked_library.json`.

| Command | Use |
|---------|-----|
| `python scripts/validate_engine.py --library config/cb_fiendsmith_library.json` | Quick engine and library checks before a long run |

Generated output (`results/`, `checkpoints/`, `logs/`) is gitignored.

## See Also

- [Search Strategy](../architecture/SEARCH_STRATEGY.md) - How enumeration works
- [Troubleshooting](TROUBLESHOOTING.md) - Common issues
- [Scripts index](../../scripts/README.md) - Every script by purpose
