# Adding New Card Support

## Overview

This guide explains how to add support for new cards to the combo pipeline.

## Prerequisites

- Access to cards.cdb (SQLite card database)
- Card's Lua script from ygopro-scripts
- Understanding of the card's effects

## Steps

### 1. Verify Card Exists in Database

```bash
sqlite3 cards.cdb "SELECT id, name FROM texts WHERE name LIKE '%Card Name%';"
```

### 2. Add to Verified Cards

`config/verified_cards.json` is checksum-locked, so do not edit it by hand. Use the
verification scripts (see [scripts/README.md](../../scripts/README.md)):

```bash
# Propose the card, then have a human review and approve it against cards.cdb
python scripts/submit_for_verification.py 12345678 "Card Name" --reason "New deck"
python scripts/review_pending.py
python scripts/approve_pending.py 12345678

# Or add it directly from cards.cdb with a verification source
python scripts/add_verified_card.py 12345678 --source "https://yugipedia.com/wiki/Card_Name"

# After an audited change, refresh the integrity checksum
python scripts/generate_lock_checksum.py
```

### 3. Update Card Roles (if applicable)

Edit `config/card_roles.json` to classify the card:
- **STARTER**: Cards that begin combos
- **EXTENDER**: Cards that continue combos
- **PAYOFF**: End-goal cards
- **UTILITY**: Supporting cards
- **GARNET**: Cards that should stay in deck

### 4. Run Verification

```bash
python scripts/validate_verified_cards.py
```

### 5. Update Library (if needed)

If the card is part of the test library, add it to `config/locked_library.json`.

## See Also

- [Card Data Reference](../reference/CARD_DATA.md) - Card data format
