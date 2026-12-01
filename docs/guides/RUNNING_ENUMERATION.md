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

## Running a different deck

Pass a deck file and a roles file:

```bash
python scripts/run_pipeline.py --deck config/my_deck.json --roles config/my_roles.json --samples 100
```

The deck file is JSON in either of two shapes:

```json
{"main_deck": [60764609, 60764609, 60764609], "extra_deck": [2463794]}
```

```json
{"cards": {"60764609": {"name": "Fiendsmith Engraver", "count": 3, "is_extra_deck": false}}}
```

The roles file follows `config/card_roles.json`: a `cards` map from passcode to
`{"role": "STARTER" | "EXTENDER" | "PAYOFF" | "UTILITY" | "GARNET", ...}` plus a
`default_role`. Starters are tried first, extenders are deprioritized if no starter
was activated, and garnets are avoided when possible.

Every card in the deck needs its Lua script in `YGOPRO_SCRIPTS_PATH` and a row in
`cards.cdb`. See [Adding Cards](ADDING_CARDS.md) for the verified-card workflow.

## Other entry points

| Command | Use |
|---------|-----|
| `python scripts/random_hand_enumeration.py --max-hands 20 --max-depth 30 --max-paths 5000` | Random hands, one result file per hand in `results/` (built for overnight runs) |
| `python scripts/export_traces.py --hand "<cards>"` or `--random N` | Full action traces for pattern mining |
| `python scripts/validate_engine.py --library config/cb_fiendsmith_library.json` | Quick engine and library checks before a long run |

Generated output (`results/`, `checkpoints/`, `logs/`) is gitignored.

## See Also

- [Search Strategy](../architecture/SEARCH_STRATEGY.md) - How enumeration works
- [Troubleshooting](TROUBLESHOOTING.md) - Common issues
- [Scripts index](../../scripts/README.md) - Every script by purpose
