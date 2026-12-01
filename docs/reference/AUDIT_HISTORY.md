# Audit History

Moved from `CLAUDE.md`. File paths below are the ones in use at the time of each
entry; the package was later reorganised into `engine/`, `enumeration/`, `search/`,
`cards/`, `encoding/` and `utils/` subpackages.

### Windows Port (February 2026) - COMPLETED

Ported enumeration pipeline to Windows PC:

| Component | Status |
|-----------|--------|
| `libygo.dll` | Built with MinGW-w64 GCC 15.2.0 |
| `cards.cdb` | Updated to BabelCDB latest (14,237 cards) |
| Lua scripts | Downloaded missing scripts (Buio, Luce, Mutiny) |
| `.venv` activation | Auto-sets YGOPRO_SCRIPTS_PATH |

### Deck Setup Tools (January 2026) - COMPLETED

Added Crystal Beast Fiendsmith deck setup scripts:

| Component | Status |
|-----------|--------|
| `scripts/setup_deck.py` | Created - Card lookup and validation from cards.cdb |
| `scripts/validate_engine.py` | Created - Engine validation tests |
| `docs/CB_FIENDSMITH_SETUP_GUIDE.md` | Created - Deck setup guide |

**Key Features:**
- Multi-strategy card lookup (exact, fuzzy, alternate names)
- Validation report with passcode verification
- Library and roles JSON generation
- Engine import testing

### P4 Implementation: ML Encoding (January 2026) - COMPLETED

Implemented ygo-agent compatible state encoding for ML integration:

| Component | Status |
|-----------|--------|
| `src/ygo_combo/ml_encoding.py` | Created - StateEncoder, ActionEncoder, ObservationEncoder |
| `tests/unit/test_ml_encoding.py` | Created - 45 tests |

**Key Features:**
- 41-feature card encoding (ygo-agent compatible)
- 23-feature global state encoding
- 14-feature action encoding
- 16-step action history buffer
- Batch encoding utilities for training data
- BoardSignature integration

### P3 Implementation: Iterative Deepening (January 2026) - COMPLETED

Implemented iterative deepening wrapper for shortest-first combo discovery:

| Component | Status |
|-----------|--------|
| `src/ygo_combo/iterative_deepening.py` | Created - SearchConfig, IterativeDeepeningSearch |
| `tests/unit/test_iterative_deepening.py` | Created - 22 tests |

**Key Features:**
- Depth-limited search iterations (1, 2, 3, ... max_depth)
- Configurable stopping conditions (target score/tier, time/path budget)
- Transposition table preserved across iterations
- Anytime behavior (can stop early with valid results)
- Finds shortest combos first

### P2 Implementation: Card Role Classification (January 2026) - COMPLETED

Implemented card role classification for move ordering and pruning:

| Component | Status |
|-----------|--------|
| `src/ygo_combo/card_roles.py` | Created - CardRole enum, CardRoleClassifier |
| `config/card_roles.json` | Created - Fiendsmith library classifications |
| `tests/unit/test_card_roles.py` | Created - 20 tests |

**Key Features:**
- CardRole enum: STARTER, EXTENDER, PAYOFF, UTILITY, GARNET
- Priority-based action sorting (starters first)
- Extender pruning heuristic (skip if no starter activated)
- Config-driven classification with heuristic fallback

### V8 Audit (January 2026) - COMPLETED

Post-P1 audit to verify all files are committed and consistent.

| Priority | Issue | Status |
|----------|-------|--------|
| Critical | P1 files not committed (parallel_search.py, test_parallel.py) | Fixed |
| Critical | transposition_table.py verified (creation_depth, Union[int,str]) | Already correct |
| High | state_representation.py verified (zobrist_hash() methods) | Already correct |
| High | combo_enumeration.py verified (enumerate_from_hand() stub) | Fixed |
| Medium | README.md structure updated with parallel_search.py | Fixed |
| Medium | test_state.py verified (uses creation_depth) | Already correct |

### P1 Implementation: Parallel Search (January 2026) - COMPLETED

Implemented parallel enumeration across C(n,k) starting hands for near-linear speedup:

| Component | Status |
|-----------|--------|
| `src/ygo_combo/parallel_search.py` | Created - ParallelConfig, ComboResult, ParallelResult, process pool |
| `src/ygo_combo/combo_enumeration.py` | Updated - enumerate_from_hand() stub added |
| `tests/unit/test_parallel.py` | Created - 13 tests |
| CLI interface | --workers, --estimate flags |

**Key Features:**
- Process pool across C(n,k) starting hands (658,008 for 40-card deck, 5-card hand)
- Auto-calculated batch sizes for load balancing
- Progress tracking with ETA
- Runtime estimation mode
- Near-linear speedup with worker count (8 workers ≈ 8x faster)

### P0 Implementation: Zobrist Hashing (January 2026) - COMPLETED

Implemented O(1) incremental hashing for transposition table performance:

| Component | Status |
|-----------|--------|
| `src/ygo_combo/zobrist.py` | Created - ZobristHasher, StateChange, CardState |
| `src/ygo_combo/transposition_table.py` | Updated - int/str hash support, enhanced stats |
| `src/ygo_combo/state_representation.py` | Updated - zobrist_hash() methods on BoardSignature, IntermediateState |
| `tests/unit/test_zobrist.py` | Created - 14 tests |

**Key Features:**
- Lazy key generation (handles large state space efficiently)
- Deterministic with seed (reproducible across sessions)
- Backwards compatible (string MD5 hashes still work)
- StateChange helpers for common operations (card_moved, card_added, etc.)

### V7 Audit (January 2026) - COMPLETED

Post-P0 Zobrist implementation audit.

| Priority | Issue | Status |
|----------|-------|--------|
| Critical | transposition_table.py verified (creation_depth, depth-preferred eviction) | Done |
| Critical | state_representation.py verified (zobrist_hash() methods present) | Done |
| Critical | test_state.py verified (uses creation_depth) | Done |
| Medium | ocg_bindings.py verified (uses paths.py) | Done |
| Medium | README.md structure updated (includes zobrist.py) | Done |
| Medium | CLAUDE.md Key Files updated, Audit Process added | Done |

### V6 Audit (January 2026) - COMPLETED

| Priority | Issue | Status |
|----------|-------|--------|
| High | transposition_table.py regression check (already correct) | Done |
| Medium | README.md doesn't reference new docs (RESEARCH.md, IMPLEMENTATION_ROADMAP.md) | Done |
| Medium | README.md structure section needs docs subfolder | Done |
| Medium | CLAUDE.md missing V6 audit entry | Done |

**New Documentation Added:**
- `docs/RESEARCH.md` - Comprehensive algorithm research and related work analysis
- `docs/IMPLEMENTATION_ROADMAP.md` - Prioritized improvement plan (P0-P4)

### V4 Audit (January 2026) - COMPLETED

| Priority | Issue | Status |
|----------|-------|--------|
| High | `depth_to_terminal` → `creation_depth` in tests | Done |
| Medium | README.md file structure outdated | Done |
| Medium | QUERY_* constants duplicated | Done |
| Medium | Logging imports inside exception handlers | Done |
| Medium | Missing config warning | Done |
| Medium | Unused BOSS_MONSTERS import | Done |
| Low | Library description unclear | Done |
| Low | Dev tools TODO comments | Done |
| Low | tests/README.md missing | Done |
| Low | Refactoring TODO for Phase 6 | Done |

### V3 Audit (January 2026) - COMPLETED

- C1: Extracted engine_interface.py from test file
- C2: Added EngineContext for safe state management
- C3: Removed risky /tmp fallback paths
- H1-H6: Consolidated constants, fixed imports, added config
- M11, M13: Platform detection, evaluation config
