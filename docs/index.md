# YGO-Combo-Pipeline Documentation

Welcome to the YGO-Combo-Pipeline documentation.

## Quick Start

```bash
# Run end-to-end pipeline (sampling → parallel enumeration → ranking)
python scripts/run_pipeline.py --samples 100 --workers 4

# Run with checkpointing for long jobs
python scripts/run_pipeline.py --samples 500 --checkpoint-dir ./checkpoints

# Resume interrupted run
python scripts/run_pipeline.py --checkpoint-dir ./checkpoints --resume
```

## Quick Links

- [Getting Started](guides/GETTING_STARTED.md) - Installation and first run
- [Architecture Overview](architecture/OVERVIEW.md) - System design
- [Search Strategy](architecture/SEARCH_STRATEGY.md) - How combo enumeration works

## Documentation Structure

### Architecture
System design and technical decisions.
- [Overview](architecture/OVERVIEW.md) - High-level architecture
- [Search Strategy](architecture/SEARCH_STRATEGY.md) - IDDFS, transposition tables
- [Decision Log](architecture/DECISION_LOG.md) - Why we chose X over Y
- [Roadmap](architecture/ROADMAP.md) - Implementation priorities
- [Pipeline Roadmap](architecture/PIPELINE_ROADMAP.md) - Detailed pipeline roadmap

### Guides
Step-by-step instructions for common tasks.
- [Getting Started](guides/GETTING_STARTED.md) - Setup and installation
- [Adding Cards](guides/ADDING_CARDS.md) - How to add new card support
- [Running Enumeration](guides/RUNNING_ENUMERATION.md) - How to enumerate combos
- [Troubleshooting](guides/TROUBLESHOOTING.md) - Common issues and solutions
- [Updating the Engine](guides/UPDATING_ENGINE.md) - Rebuild ygopro-core, update card scripts and the card database

### Reference
Technical reference documentation.
- [Game Rules](reference/GAME_RULES.md) - YGO rules reference
- [Card Data](reference/CARD_DATA.md) - Card data format reference
- [Audit History](reference/AUDIT_HISTORY.md) - Past audits and implementation milestones

### Research
Background research and analysis.
- [Toon Chimera deck-building investigation](research/toon_chimera/README.md) - Goal, rulings, findings, open problems (the record of 2026-12-01 to 12-04)
- [Toon Chimera mission spec](research/toon_chimera/MISSION_SPEC.md) - The plan of record since 2026-12-04: the declared game, the staged order of work, how unknowns are handled
- [Stage 0: what holds across the inputs](research/toon_chimera/STAGE0.md) - The saved lists recounted over a grid of inputs, and the ledger of deals between two lists (2026-12-06)
- [Architecture Notes](research/ARCHITECTURE_NOTES.md) - Architecture research
- [YGO Agent Analysis](research/YGO_AGENT_ANALYSIS.md) - ML agent compatibility
- [Fiendsmith Audit](research/FIENDSMITH_AUDIT.md) - Card audit for test deck
- [CFFI Plan](research/CFFI_PLAN.md) - CFFI binding design (historical)
- [Research Log](research/RESEARCH_LOG.md) - Running research notes
- [Message Handler Audit](research/MESSAGE_HANDLERS.md) - January 2026 investigation of unhandled messages (historical)
- [Pipeline Audit](research/PIPELINE_AUDIT.md), [Full Library Audit](research/FULL_LIBRARY_AUDIT.md), [Minimal Engraver Test Plan](research/MINIMAL_ENGRAVER_TEST_PLAN.md) - Point-in-time audits (historical)

### API Reference
Sphinx sources live in `api/`; build with `make -C docs/api html` (output is gitignored).
