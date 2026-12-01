# Test Suite

## Layout

| Directory | What it covers | Needs the engine? |
|-----------|----------------|-------------------|
| `unit/` | State, hashing, handlers, responses, sum utilities, roles, sampling, ranking, checkpointing, ML encoding | Mostly no |
| `property/` | Hypothesis property tests for sum enumeration and enumeration invariants | `test_enumeration_properties.py` does |
| `integration/` | Duel creation, card validation, Engraver activation, enumeration against ygopro-core | Yes |
| `regression/` | Known combo counts and baseline metrics (see `regression/BASELINE_METRICS.md`) | Yes |

## Running Tests

```bash
# Run all tests
python -m pytest tests/

# Unit tests only
python -m pytest tests/unit/

# With coverage (requires pytest-cov)
python -m pytest tests/ --cov=src/ygo_combo --cov-report=html
```

## Engine Requirements

Engine-dependent tests need:
1. `cards.cdb` - card database in the project root
2. `YGOPRO_SCRIPTS_PATH` - set to a ProjectIgnis/CardScripts checkout (the directory containing `utility.lua`)
3. `libygo.dylib` (or `.so`/`.dll`) built in `src/ygo_combo/build/`
