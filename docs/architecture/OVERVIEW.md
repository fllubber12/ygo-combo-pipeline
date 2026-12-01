# Architecture Overview

## System Components

```
+---------------------------------------------------------------------------+
|                          YGO-COMBO-PIPELINE                                |
+---------------------------------------------------------------------------+

                            EXTERNAL DEPENDENCIES
+--------------------+  +------------------+  +-----------------------------+
|  ygopro-core       |  |  ygopro-scripts  |  |  cards.cdb (SQLite)         |
|  (C++ Engine)      |  |  (~13K Lua files)|  |  - Card data                |
+--------+-----------+  +--------+---------+  +--------------+--------------+
         +---------------------------+---------------------------+
                                 |
                    +------------v------------+
                    |     ENGINE LAYER        |
                    |  - CFFI bindings        |
                    |  - Message parsing      |
                    |  - State representation |
                    +------------+------------+
                                 |
                    +------------v------------+
                    |     SEARCH LAYER        |
                    |  - DFS / IDDFS          |
                    |  - Transposition table  |
                    |  - Backtracking         |
                    +------------+------------+
                                 |
                    +------------v------------+
                    |   ENUMERATION LAYER     |
                    |  - Action enumeration   |
                    |  - Message handlers     |
                    |  - Terminal recording   |
                    +------------+------------+
                                 |
                    +------------v------------+
                    |     OUTPUT LAYER        |
                    |  - Combo sequences      |
                    |  - ML encoding          |
                    +-------------------------+
```

## Data Flow

1. **Input:** Starting hand (5 card codes)
2. **Engine:** Create duel, set up decks, draw hand
3. **Search:** DFS/IDDFS explores action space
4. **Enumeration:** Handle MSG_* messages, enumerate choices
5. **Output:** List of terminal states with action sequences

## Key Design Decisions

See [Decision Log](DECISION_LOG.md) for detailed rationale.

- **IDDFS over MCTS:** We need complete enumeration, not optimization
- **Transposition tables:** Avoid re-exploring duplicate states
- **Failed choice tracking:** Skip choices already known to dead-end from the same context
- **Zobrist hashing:** O(1) incremental state hashing

## Module Hierarchy

Inside `src/ygo_combo/`:

```
engine/bindings.py   -> Constants & CFFI (canonical source)
       |
engine/paths.py      -> Centralized path configuration
       |
engine/interface.py  -> Callbacks, parsing, EngineContext
       |
combo_enumeration.py, engine/state.py, search/transposition.py
```

## Key Files

| File | Purpose |
|------|---------|
| `src/ygo_combo/engine/bindings.py` | CFFI bindings, MSG_*/QUERY_* constants |
| `src/ygo_combo/engine/interface.py` | EngineContext, callbacks, parsing |
| `src/ygo_combo/combo_enumeration.py` | Core DFS enumeration engine |
| `src/ygo_combo/enumeration/handlers.py` | MSG_* handlers used during enumeration |
| `src/ygo_combo/engine/state.py` | BoardSignature, IntermediateState |
| `src/ygo_combo/search/transposition.py` | Memoization cache |
| `src/ygo_combo/utils/hashing.py` | O(1) incremental hashing |
| `src/ygo_combo/search/iddfs.py` | IDDFS search wrapper |
| `src/ygo_combo/search/parallel.py` | Parallel enumeration across hands |
| `src/ygo_combo/encoding/ml.py` | ML-compatible state encoding |
