# Scripts

Run everything from the repository root, e.g. `python scripts/run_pipeline.py --help`.

## Running the pipeline

| Script | Purpose |
|--------|---------|
| `run_pipeline.py` | End-to-end run: sample hands and enumerate in parallel. Its ranking stage is not connected (the report's `top_combos` is always empty); `export_traces.py` gives full lines. `--deck`, `--roles` and `--evaluation` select the deck; `--hand` fixes a starting hand. |
| `find_line.py` | Best line for one starting hand with the learning search, which reaches long combo lines that `run_pipeline.py` cannot. `--hand-trap` gives the opponent a card to use at the worst point; `--waypoints` follows a known line from `config/lines/`. |
| `evaluate_hands.py` | Score many hands with the learning search (`--one-card`, `--two-card` or a file of hands), unaided and steered by each known line, keeping the best board. Scores are lower bounds. `--resume` continues an interrupted run; `--workers N` scores N hands at once, and an engine process that dies or hangs costs only the hand it was on (listed in `<output>.failed.json`). |
| `deal_build_hands.py` | For each build in a build-test file (`config/*_build_test.json`, builds written as changes from a decklist): write its deck file and a file of dealt five-card hands. Builds are dealt from the same places, so they compare hand for hand. No engine needed. |
| `run_build_test.py` | Score those dealt hands with `evaluate_hands.py`, a slice of every build in turn, so the builds stay level whenever it stops. Safe to stop and restart; built for overnight runs (`--stop-at HH:MM`). |
| `summarize_build_test.py` | The builds side by side on the deals scored so far: bricks, board, the same after the opponent's hand trap, and each build against a base build deal by deal, with standard errors. No engine needed; can be run while the test is going. |
| `climb_builds.py` | Climb to the best builds unattended. Each round computes every build's numbers exactly from the hands scored so far (each hand weighted by its exact chance, `src/ygo_combo/build_search.py`), follows the unbeaten builds one change at a time, and scores in the engine the unscored hands those builds are most likely to open. With `--trap-chance` it ranks builds on one number instead (average board plus kept-card points, the hand trap held that share of the time) and follows the best build of each deck size and non-engine count, which with `--deck-size` and `--non-engine` keeps it on a short list. Writes a log of every round and move; safe to stop and restart. `--report` says where it stands without scoring. |
| `score_hand_traps.py` | Score hands against the opponent's hand traps, each card alone and sets of them: the hand's lines are found once (from several seeds if asked), then the cards are used on each line. `--opponent first` (default): each card at its first good chance (`config/hand_trap_first_chance.json`), by an opponent who cannot see our hand; `--sets` scores several cards held together. `--opponent worst`: each card at the point and on the target that leaves the player worst off after their best answer. Mulcharmy Fuwalos is used at once and the turn searched again with a price on each card drawn. The answer is searched less than the opening by default, so scores after a hand trap are lower bounds; `--answer-with all` has every known line's search look for the answer and `--trap-iterations` sets how long. Every step is timed. |
| `read_hand_trap_run.py` | Print what a result file of `score_hand_traps.py` says: every hand against every card and pair as the board alone (kept cards taken out) and in total, the scatter between seeds, Fuwalos by price, and where each card landed. `--halves` compares hands two by two, `--with-second` a first card alone and with each second card, `--against` the same hands in two files. Scores nothing. |
| `count_hand_kinds.py` | Rank lists against several opposing hand traps by counting: how often each list in a hand-kinds file (`config/*_hand_kinds.json`) opens each kind of hand, how often the opponent holds each combination of hand traps, and each hand valued from the hands `score_hand_traps.py` has already scored. Prints each kind's numbers, the lists ranked, what one more copy of each varied card is worth, and how the ranking moves with the kept-card weight; `--curve` counts kept cards on any other shape (the first worth more than the fifth), `--non-engine` compares engines at the same number of non-engine cards, `--read aware` counts with the aware numbers and `--read expected` with the one line of each hand that is worth most over everything the opponent may hold. Hands scored against sets of cards are read set by set; `--scores-more` values lists with more copies of one card (a second Gazelle) from hands scored on decks that hold them. Scores nothing. |
| `recount_grid.py` | Stage 0 of the mission spec: value the lists of a hand-kinds file as `count_hand_kinds.py` does, once in every cell of a grid of inputs (`config/*_input_grid.json`: what the opponent holds, which number of a scored hand is read, a reshaping of the board score that keeps its order, what a further hand trap leaves, the points for a kept card). Prints each open decision about a card with its range over the cells, whether its sign holds in every cell and which input turns it, the same with the ruled inputs held to their rulings, and the best list each value implies. `--out` saves every list's value in every cell; `--from` prints the report again from that file. Scores nothing. |
| `deal_ledger.py` | Exactly which deals decide between two lists: both are dealt from one deck, card for card except where they differ, and each deal is valued in both. Prints the difference checked against the counter's, how much comes from deals that are the same cards in both lists, the deals that add most, and with `--grid-values` the difference in every cell of a grid. Scores nothing. |
| `climb_information.py` | What a climb's scored hands say about scoring more: how much each hand added to the hands inside it, how far two scorings of one hand are apart, what scoring every hand left could still add, how few hands decide the builds, and how the best non-engine count moves with the kept-card weight. Scores nothing. |
| `watch_run.sh` | Watch the machine during a long run: every minute, memory pressure, swap, heat throttling, GPU use, engine memory and power go to `monitor.log`, and under strain it lowers the run's worker count through the `workers` file that `climb_builds.py` reads (and stops the run on a low battery). |
| `compare_builds.py` | From hand scores written by `evaluate_hands.py`, search the builds allowed by a build-space file (`config/*_build_space.json`) and list the ones no other build beats on brick rate, board score, non-engine count and deck size. No engine needed. |
| `random_hand_enumeration.py` | Sample random 5-card hands and enumerate each (built for overnight runs). Takes `--deck`, `--roles`, `--evaluation`. |
| `export_traces.py` | Enumerate fixed or random hands and export full action traces for pattern mining. Takes `--deck`, `--evaluation`. |

## Deck setup

| Script | Purpose |
|--------|---------|
| `import_deck.py` | Import any `.ydk` decklist: checks every card against `cards.cdb` and the card scripts, then writes `<name>_deck.json`, `<name>_roles.json` and `<name>_evaluation.json` to `config/`. Start here for a new deck. |
| `setup_deck.py` | Older setup for the Crystal Beast Fiendsmith deck only (its deck list is hard-coded). |
| `build_cards_db.py` | Build `cards.cdb` from a ProjectIgnis/BabelCDB checkout (merges official, release and prerelease files). See `docs/guides/UPDATING_ENGINE.md`. |
| `validate_engine.py` | Quick checks that a library JSON (`main_deck`/`extra_deck` lists, e.g. `config/cb_fiendsmith_library.json`) loads and the engine imports before a full run. |

## Card data verification

`config/verified_cards.json` and `config/locked_library.json` are locked; these scripts are the only supported way to change or check them.

| Script | Purpose |
|--------|---------|
| `submit_for_verification.py` | Propose a card; adds it to `config/pending_verifications.json`. |
| `review_pending.py` | List pending cards with the commands to approve or reject them. |
| `approve_pending.py` | Human-only: check a pending card against `cards.cdb` and add it to `verified_cards.json`. |
| `reject_pending.py` | Human-only: drop a pending card. |
| `add_verified_card.py` | Add a single card to `verified_cards.json` directly from `cards.cdb`. |
| `bulk_verify_library.py` | Verify every card in `locked_library.json` against `cards.cdb`. |
| `generate_lock_checksum.py` | Recompute the integrity checksum after an audited change. |
| `validate_verified_cards.py` | Check `verified_cards.json` (checksum + CDB consistency). Run by the pre-commit hook. |
| `validate_library_integrity.py` | Check `locked_library.json` against `cards.cdb`. Run by the pre-commit hook. |

## Tooling

| Path | Purpose |
|------|---------|
| `pre-commit` | Git hook that runs the two validators when card data changes. Install with `ln -s ../../scripts/pre-commit .git/hooks/pre-commit`. |
| `dev/bootstrap_venv.sh` | Create `.venv` and install `requirements.txt`. |
