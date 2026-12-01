# CLAUDE.md for YGO-Combo-Pipeline

> **ultrathink** — Take a deep breath. We're not here to write code. We're here to make a dent in the universe.

---

## The Vision

A research project for exhaustively enumerating combo paths in Yu-Gi-Oh! using the ygopro-core engine via CFFI bindings. The goal is to find every possible combo line from a given starting hand, enabling optimal deck building and play pattern analysis.

---

## CRITICAL: User Commands

**STOP/HALT REQUESTS**: When the user says "stop", "halt", "stop running code", "killall", or any similar urgent command, Claude must:
1. **Immediately cease all tool execution** - do not continue running commands
2. **Do not analyze results** - stop processing and wait
3. **Acknowledge the request** - confirm you have stopped
4. **Wait for instructions** - do not take further action until directed

This applies regardless of how the message appears (direct message, system-reminder, or embedded in tool results).

---

## Architecture Principles

This project follows a clean module hierarchy inside `src/ygo_combo/`:

```
engine/bindings.py   → Constants & CFFI (canonical source)
       ↓
engine/paths.py      → Centralized path configuration
       ↓
engine/interface.py  → Callbacks, parsing, EngineContext
       ↓
combo_enumeration.py, engine/state.py, search/transposition.py
```

**Rules:**
- All MSG_* and QUERY_* constants live in `engine/bindings.py`
- Production code never imports from test files
- Configuration lives in `config/` directory, not hardcoded
- Use `EngineContext` for safe resource management

---

## CARD DATA RULES (ANTI-HALLUCINATION)

**CRITICAL: Claude must NEVER provide card data from memory.**

### Prohibited Actions

Claude must **NEVER**:
- Provide card IDs/passcodes from memory
- State card levels, ATK, DEF, types from memory
- Assume card effects without verification
- Make up card names or attributes
- Trust "common knowledge" about cards

### Required Data Sources

All card data **MUST** come from (in order of preference):

1. **config/verified_cards.json** (PRIMARY)
   - Human-verified card data
   - Audited against official sources
   - Use `CardValidator` class for lookups

2. **cards.cdb database queries** (SECONDARY)
   ```sql
   SELECT id, name, level, atk, def FROM datas
   JOIN texts ON datas.id = texts.id
   WHERE id = ?;
   ```

3. **User-provided information** (when adding new cards)
   - User searches official sources
   - User verifies data
   - Added to verified_cards.json

### Adding New Cards Protocol

1. User provides card name
2. Claude searches YGOProDeck API, Yugipedia, or Official Neuron DB
3. User verifies the search results
4. Add to `config/verified_cards.json` with `"verified": true`

### Validation Module

Use `src/ygo_combo/cards/validator.py`:

```python
from ygo_combo.cards.validator import CardValidator, get_verified_card

validator = CardValidator()

# Get verified data
card = validator.get_card(60764609)
print(card['level'])  # 6

# Validate engine data
validator.validate(60764609, 'level', engine_level, source="SELECT_SUM")
```

### Known Issues

- None currently. (An earlier note here said the engine sent wrong levels in
  `MSG_SELECT_SUM`; that was a parsing error on our side, fixed December 2026.)
- Validated via `compare_cdb_to_verified()` function

### LOCKED CARD DATA (CRITICAL)

**Status: LOCKED as of 2026-01-26**

The `config/verified_cards.json` file has been **triple-verified** against official sources and is now **cryptographically locked**.

#### Lock Mechanism

1. **Integrity Checksum**: SHA256 hash of all card data stored in metadata
2. **Pre-commit Hook**: Validates checksum on every commit attempt
3. **Automatic Rejection**: Any modification without re-verification is BLOCKED

#### Modifying Locked Data

Claude must **NEVER** modify `verified_cards.json` without:

1. **Explicit user request** stating the specific card and field to change
2. **Verification from official source** (YGOProDeck API, Konami DB, Yugipedia)
3. **User confirmation** of the verified data
4. **Re-running the lock script**: `python scripts/generate_lock_checksum.py`

#### Pre-commit Validation

Every commit touching card data files triggers:
```
1. Integrity checksum verification (CRITICAL)
2. CDB consistency check (name, level, ATK/DEF)
3. Extra deck flag validation
```

If ANY check fails, the commit is **REJECTED**.

#### Emergency Override

If the pre-commit hook must be bypassed (NOT RECOMMENDED):
```bash
git commit --no-verify -m "EMERGENCY: [reason]"
```

This should ONLY be used for critical fixes and requires immediate re-verification.

---

## Bash Guidelines

### IMPORTANT: Avoid commands that cause output buffering issues

- **DO NOT** pipe output through `head`, `tail`, `less`, or `more` when monitoring
- **DO NOT** use `| head -n X` or `| tail -n X` to truncate output
- Instead, use native command flags when possible

### Examples

```bash
# BAD - causes buffering issues
git log | head -20
cat large_file.txt | tail -100

# GOOD - use native flags
git log -n 20
tail -n 100 large_file.txt
```

---

## Testing Philosophy

- Tests should be deterministic (fixed seeds, sorted outputs)
- Use meaningful assertions, not just "it didn't crash"
- Test edge cases: empty boards, max depth, duplicate states
- Integration tests verify the engine, unit tests verify logic

### Running Tests

```bash
# Run all tests
python -m pytest tests/ -v

# Run unit tests only
python -m pytest tests/unit/ -v

# Run with coverage
python -m pytest tests/ --cov=src/ygo_combo --cov-report=html
```

---

## Code Quality Standards

- Type hints on all public functions
- Docstrings with Args/Returns/Raises
- No bare `except:` — always catch specific exceptions
- Logging at module level, not inside functions
- Constants in SCREAMING_SNAKE_CASE

---

## Audit History

Past audits and implementation milestones (V3–V8 audits, P0–P4 implementations,
deck setup tools, Windows port) are recorded in
[docs/reference/AUDIT_HISTORY.md](docs/reference/AUDIT_HISTORY.md).

---

## Future Audit Checklist

When running the next audit, verify:

- [ ] All constants defined in single canonical location
- [ ] No circular imports between modules
- [ ] All test files use current field names
- [ ] Configuration files required (not silently defaulted)
- [ ] README reflects actual project structure
- [ ] Logging configured at module level
- [ ] No production→test imports
- [ ] EngineContext used for resource management

---

## Audit Process

### Claude Code ↔ Claude Chat Audit Loop

**CRITICAL:** All code changes require verification through this loop:

1. **Claude Code** commits and pushes changes
2. **Claude Code** generates AUDIT INFO block:
   ```bash
   echo "=== AUDIT INFO ==="
   echo "Repo: $(git remote get-url origin)"
   echo "SHA: $(git rev-parse HEAD)"
   echo "Message: $(git log -1 --pretty=%s)"
   echo "Changed files:"
   git show --name-only --format="" HEAD
   echo "=== END AUDIT INFO ==="
   ```
3. **Claude Code** provides verification URL(s) to user
4. **Claude Chat** fetches code using SHA-pinned URLs and audits
5. **Claude Chat** confirms OR identifies issues
6. **Only proceed to next task after audit passes**

### Standard Implementation Cycle

1. **Run tests**: `python -m pytest tests/ -v`
2. **Commit**: `git add . && git commit -m "description"`
3. **Push**: `git push`
4. **Output verification block** (see Post-Commit Audit Protocol below)
5. **Paste URLs** to auditor for verification
6. **Iterate** if issues found

### Post-Commit Audit Protocol

After every `git push`, output the following for audit verification:

**1. Commit Info:**
```
Commit: [FULL_SHA]
Message: [commit message]
Files changed: [list]
```

**2. Verification URLs**

Commit-pinned RAW URLs for every file the commit changed:
```bash
SHA=$(git rev-parse HEAD)
echo "Commit: $SHA"
echo ""
echo "Verification URLs:"
git show --name-only --format="" HEAD | while read -r f; do
  echo "https://raw.githubusercontent.com/fllubber12/ygo-combo-pipeline/$SHA/$f"
done
```

**CRITICAL:** Use `raw.githubusercontent.com/{owner}/{repo}/{FULL_SHA}/path` format.
- Commit-pinned raw URLs bypass CDN cache
- Do NOT use branch names (main) - they have 5-15 min cache delays
- Do NOT use blob URLs - they return HTML, not raw content

**3. Test Summary:**
```
Tests: [X] passed, [Y] skipped, [Z] failed
```

### Fix Document Format

Each fix instruction includes:
- **Issue**: What's wrong
- **Location**: File and line numbers
- **Action**: Exact change (replace/add/remove)
- **Code**: Complete code block to use

This ensures fixes can be applied mechanically without ambiguity.

---

## Key Files

| File | Purpose |
|------|---------|
| `src/ygo_combo/engine/bindings.py` | CFFI bindings, MSG_*/QUERY_* constants |
| `src/ygo_combo/engine/interface.py` | EngineContext, callbacks, parsing |
| `src/ygo_combo/engine/paths.py` | Centralized path configuration |
| `src/ygo_combo/engine/state.py` | BoardSignature, IntermediateState, evaluation |
| `src/ygo_combo/engine/duel_factory.py` | Duel creation and deck loading |
| `src/ygo_combo/engine/scripted_duel.py` | `ScriptedDuel`: set up any position for both players and play one exact line (card-behaviour tests) |
| `src/ygo_combo/combo_enumeration.py` | Core DFS enumeration engine |
| `src/ygo_combo/enumeration/handlers.py` | MSG_* handlers used during enumeration |
| `src/ygo_combo/search/transposition.py` | Memoization cache with depth-preferred eviction |
| `src/ygo_combo/search/parallel.py` | Parallel enumeration across starting hands |
| `src/ygo_combo/search/iddfs.py` | Iterative deepening search wrapper |
| `src/ygo_combo/search/policy_search.py` | Learning search: plays whole lines and adapts a policy towards the best (long combos, opponent hand trap) |
| `src/ygo_combo/utils/hashing.py` | O(1) incremental Zobrist hashing |
| `src/ygo_combo/cards/roles.py` | Card role classification for move ordering |
| `src/ygo_combo/cards/validator.py` | Verified card data validation (anti-hallucination) |
| `src/ygo_combo/encoding/ml.py` | ML-compatible state encoding (ygo-agent format) |
| `src/ygo_combo/sampling.py`, `ranking.py`, `checkpoint.py` | Hand sampling, result ranking, resumable runs |
| `config/locked_library.json` | **LOCKED** - Crystal Beast Fiendsmith library (19 extra deck). DO NOT MODIFY without user approval. |
| `config/verified_cards.json` | **LOCKED** - Triple-verified card data (48 cards). Checksum-protected. DO NOT MODIFY without audit. |
| `config/card_roles.json` | Manual card role overrides |
| `config/evaluation_config.json` | Board evaluation weights |
| `scripts/run_pipeline.py` | End-to-end pipeline (sampling → enumeration → ranking) |
| `scripts/import_deck.py` | Import a `.ydk` decklist as deck, roles and evaluation files |
| `scripts/find_line.py` | Best line for one hand with the learning search; optional opponent hand trap and waypoints |
| `scripts/setup_deck.py` | Card lookup and deck validation (Crystal Beast Fiendsmith only) |
| `scripts/validate_engine.py` | Engine validation tests |
| `scripts/validate_verified_cards.py` | Pre-commit validation with integrity checksum |
| `scripts/validate_library_integrity.py` | Pre-commit library validation |
| `scripts/generate_lock_checksum.py` | Generate/update integrity checksum after audit |
| `scripts/README.md` | Index of every script by purpose |
| `docs/index.md` | Documentation index |

---

## Environment Requirements

```bash
# Required environment variable: a ProjectIgnis/CardScripts checkout
# (the directory containing utility.lua and official/)
export YGOPRO_SCRIPTS_PATH=/path/to/CardScripts

# Required files (both gitignored)
cards.cdb                         # Card database in project root
src/ygo_combo/build/libygo.dylib  # Built ygopro-core library
```

The engine, card scripts and card database must be updated together; see
`docs/guides/UPDATING_ENGINE.md` for the procedure and the installed versions.

---

> "The people who are crazy enough to think they can change the world are the ones who do."
