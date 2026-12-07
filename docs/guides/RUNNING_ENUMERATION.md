# Running Combo Enumeration

## Overview

This guide explains how to run combo enumeration from the command line. All commands
are run from the repository root and need the engine set up (see
[Getting Started](GETTING_STARTED.md) and the requirements in the [README](../../README.md)).

## The pipeline

`scripts/run_pipeline.py` connects hand sampling and parallel enumeration. Its ranking
stage is written but not connected: a run reports the best hand and its score, and
`top_combos` in the report is always empty.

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
   | `my_deck_evaluation.json` | The passcodes that make an end board good: `boss_monsters` (scored in a Monster Zone), `interaction_pieces` (scored in a Monster Zone or a Spell/Trap Zone, set or face-up) and `gy_targets` (scored in the Graveyard). The file lists the extra deck to copy passcodes from. |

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

### What a line can contain

Duels are played under Master Rule 5: Link Monsters go to an Extra Monster Zone or
to a zone a Link Monster points to. Within your first turn the enumerator branches on:

- every activation, Special Summon and Normal Summon the engine offers, and passing;
- Setting a Trap or Quick-Play Spell from the hand (other Spells are not Set);
- every card choice, yes/no question and option an effect asks for;
- which simultaneous trigger effects to activate and in what order (for example a
  Fusion Monster and both of its materials), including activating none;
- one Main Monster Zone your Link Monsters point to and one they do not, when a
  monster could go to either.

It does not:

- chain your own Quick Effects in response to something (they are still used from
  an open game state);
- play lines that need a declaration (a card name, Type, Attribute or number), such
  as the name-declaring effect of "Mind Scan"; a line that reaches one is dropped;
- play the opponent's turn. Interaction that only matters then (a set Counter Trap,
  a negate in the Graveyard) counts through the deck's evaluation file.

Zone prompts and positions are actions too, so a line is longer than its list of
card plays: raise `--max-depth` for decks with long lines (the Mirror Swordknight
line of the Toon Chimera deck is about 70 actions).

### Checking that a deck's cards work

`ygo_combo.engine.scripted_duel.ScriptedDuel` sets up one exact situation, for both
players, and plays one exact line, so a test can check a card against its text:

```python
duel = ScriptedDuel(lib, p0={"hand": [TABLE_OF_CONTENTS], "field": PERFECT_WORLD,
                             "monsters": [RABBIT]})
duel.activate(TABLE_OF_CONTENTS)
duel.yes()                # Perfect World: banish a Toon monster for this resolution?
duel.select(RABBIT)
duel.select(TOON_TERROR)  # Table of Contents resolves
duel.settle()
assert RABBIT in duel.codes(0, "monsters")      # and Rabbit is back
```

The Toon Chimera deck (`config/toon_chimera_*.json`) is covered this way, card by
card, in `tests/integration/test_toon_cards.py`, `test_chimera_cards.py` and
`test_toon_chimera_extra_deck.py`; `test_toon_chimera_combo.py` plays a published
combo line and then follows the same line through the enumerator's own branches.
Use them as the pattern for a new deck. Cards being considered for other builds of
that deck, which are not in the imported decklist, are checked the same way in
`test_toon_chimera_candidates.py`.

A deck file can also be written by hand, in either of two shapes:

```json
{"main_deck": [60764609, 60764609, 60764609], "extra_deck": [2463794]}
```

```json
{"cards": {"60764609": {"name": "Fiendsmith Engraver", "count": 3, "is_extra_deck": false}}}
```

## Finding one hand's best line (long combos)

`run_pipeline.py` tries every branch, which cannot reach a long line: 20,000 lines
from a hand of Funny Dark Rabbit and four hand traps took ten minutes and got no
further than 59 actions and a 70-point board. `scripts/find_line.py` plays whole
lines instead and learns from the best ones
(`src/ygo_combo/search/policy_search.py`); 1,200 lines take about 20 seconds.

```bash
python scripts/find_line.py --deck config/toon_chimera_deck.json \
    --evaluation config/toon_chimera_evaluation.json \
    --hand "Funny Dark Rabbit,Ash Blossom & Joyous Spring,Mulcharmy Fuwalos,Droll & Lock Bird,Ghost Ogre & Snow Rabbit" \
    --show-line
```

- `--hand-trap "Ash Blossom & Joyous Spring"` gives the opponent that card. After
  the best line is found, the opponent uses it at each point where the engine
  offers it, the best continuation is searched for, and the worst case is reported.
- `--waypoints FILE` gives the search the plays of a known line, in order (see
  `config/lines/`). It is rewarded for each one it passes and works out the prompts
  in between. Unaided, the search finds good boards but not a specific 100-prompt
  line.
- `--policy FILE` loads what earlier searches learned and saves it back, so later
  hands of the same deck start from it.

The options at each prompt are the enumerator's own branches, so everything under
"What a line can contain" applies here too.

`scripts/evaluate_hands.py` does this for many hands at once: every card of the deck
on its own (`--one-card`), every pair (`--two-card`) or a file of hands. Each hand is
searched unaided and once per known line, and the best board is kept. Every score is
a board the engine reached, so it is a lower bound: a hand reported as weak may only
not have been solved yet. `scripts/compare_builds.py` then compares builds from those
scores.

To test builds directly, list them in a build-test file as changes from a decklist
(`config/toon_chimera_build_test.json`), then:

```bash
# A deck file and 2,000 dealt five-card hands for each build
python scripts/deal_build_hands.py --builds config/toon_chimera_build_test.json \
    --deals 2000 --output-dir results/toon_chimera_build_test

# Score them, 50 deals of every build in turn, until the hands run out or 07:30
YGOPRO_SCRIPTS_PATH=$HOME/ygopro-scripts nice -n 19 caffeinate -i \
    python -u scripts/run_build_test.py --dir results/toon_chimera_build_test \
    --evaluation config/toon_chimera_evaluation.json \
    --guide config/lines/toon_chimera_rabbit.txt --guide config/lines/toon_chimera_swordknight.txt \
    --hand-trap "Ash Blossom & Joyous Spring" --workers 4 --stop-at 07:30

# The builds side by side, at any time
python scripts/summarize_build_test.py --dir results/toon_chimera_build_test
```

Each hand is dealt from the build's own deck and searched with the rest of that
deck behind it, so this measures what the table of one- and two-card scores cannot:
what is left to fetch, dead second copies, starters competing for the Normal Summon,
three cards together. Builds of the same size are dealt from the same places in
their lists, so deal N differs between two builds only in the cards they changed,
and the builds are compared deal by deal. The run can be stopped and started again
with the same command.

The Toon Chimera investigation that these tools were built for, with its
results and open problems, is written up in
[docs/research/toon_chimera](../research/toon_chimera/README.md).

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
