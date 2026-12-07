# Yu-Gi-Oh! Combo Enumeration Pipeline

A research project for exhaustively enumerating combo paths in Yu-Gi-Oh! using the ygopro-core engine via CFFI bindings.

## Project Status

**Phase 1: Complete** ✅
- State representation (BoardSignature, IntermediateState)
- Transposition table with 39.3% hit rate
- Basic enumeration engine
- 26-card Fiendsmith library verified

**Phase 2: In Progress** 🔄
- Search strategy optimization
- State space analysis

## Quick Start

```bash
# Requires: Python 3.10+, ygopro-core built as src/ygo_combo/build/libygo.dylib,
# cards.cdb in the project root, and YGOPRO_SCRIPTS_PATH pointing at a
# ProjectIgnis/CardScripts checkout (the directory containing utility.lua).
python -m venv .venv && .venv/bin/pip install -e '.[dev]' -r requirements.txt

# End-to-end pipeline (sampling -> parallel enumeration; the ranking stage is not connected)
python scripts/run_pipeline.py --samples 100 --workers 4

# Tests (engine-dependent tests need the library and card scripts)
python -m pytest tests/
```

To run your own deck, import a `.ydk` with `scripts/import_deck.py`; see
[Running Enumeration](docs/guides/RUNNING_ENUMERATION.md#running-a-new-deck).
See [Getting Started](docs/guides/GETTING_STARTED.md) for the original Crystal Beast
Fiendsmith setup and
[Updating the Engine](docs/guides/UPDATING_ENGINE.md) for building the engine,
card scripts and card database.

## Key Results

- Caesar (Rank 6 Xyz) found at depth 23
- S:P Little Knight found at depth 17+
- 150 unique terminal boards discovered
- Problem identified: DFS exhausts suboptimal branches first

## Documentation

Start at the [documentation index](docs/index.md).

- [Architecture Overview](docs/architecture/OVERVIEW.md) - System design
- [Search Strategy](docs/architecture/SEARCH_STRATEGY.md) - IDDFS, transposition tables
- [Roadmap](docs/architecture/ROADMAP.md) - Implementation priorities
- [Running Enumeration](docs/guides/RUNNING_ENUMERATION.md) - How to enumerate combos
- [Adding Cards](docs/guides/ADDING_CARDS.md) - Card verification workflow
- [Scripts index](scripts/README.md) - Every script by purpose

## Structure

```
├── src/ygo_combo/           # Core package
│   ├── engine/                  # CFFI bindings, paths, duel setup, board capture
│   ├── enumeration/             # Message handlers, parsers, responses, sum utilities
│   ├── search/                  # Iterative deepening, parallel search, transposition table
│   ├── cards/                   # Card roles and verified-card validation
│   ├── encoding/                # ML-compatible state encoding
│   ├── utils/                   # Zobrist hashing
│   ├── deps/                    # Vendored Lua 5.3.5 (for building ygopro-core)
│   ├── combo_enumeration.py     # Main DFS traversal
│   ├── sampling.py, ranking.py, checkpoint.py, cli.py
├── scripts/                 # Pipeline runners, deck setup, card verification (see scripts/README.md)
├── config/                  # Deck files, card roles, board-scoring configs, verified card data
├── docs/                    # Architecture, guides, reference, research, API sources
└── tests/                   # unit/, integration/, property/, regression/
```

## Dependencies

- Python 3.10+
- ygopro-core (edo9300 fork)
- cffi

## License

MIT (see [LICENSE](LICENSE)). ygopro-core is AGPL-3.0; card data and scripts are the property of Konami and are used for research purposes only.
