# Stage 0: what holds across the inputs (2026-12-06)

Stage 0 of [MISSION_SPEC.md](MISSION_SPEC.md) section 10: "Day 1, no engine. His
predictions and his margin. The 1,138 saved lists recounted across the input grid. A
ledger of exactly which deals differ between two lists he names."

**Status.** The recount and the ledger are built, tested and run. Zach's predictions
were asked for on 2026-12-06 before any result was shown to him and are not in yet;
this page is the result they will be set beside. Nothing here has been shown to him or
ruled. No engine was run and no hand was scored.

**What these numbers are.** They come from the hands scored on 2026-12-03 by the
learning search under the placeholder score, both of which the spec retires as a source
of numbers (section 11). Stage 0 uses them for one thing: to see which inputs the answer
depends on before anything is built. A decision that changes sign here is not settled by
that data. A decision that keeps its sign is not settled either; it is only not
contradicted. No number on this page is a value for a list.

Every table: [stage0_2026-12-06/](stage0_2026-12-06/). `grid.txt` is the whole report,
`grid_values.json.gz` every list's value in every cell, `ledger_*.txt` the two ledgers.

## What was built

- `scripts/recount_grid.py` (`src/ygo_combo/input_grid.py`, inputs in
  `config/toon_chimera_input_grid.json`): values the 1,138 lists exactly as
  `count_hand_kinds.py` does, once in every cell of a grid of inputs, and says for each
  open decision about a card whether its sign holds in every cell, and if not, which
  input turns it.
- `scripts/deal_ledger.py`: deals two lists from one deck, card for card except where
  they differ, and prints the deals the difference comes from.
- An opponent given as a number of hand traps and how often each is seen
  (`hand_kinds.weighted_hands`), for Zach's words of 2026-12-04.
- 60 unit tests (`test_input_grid.py`, `test_recount_grid.py`, and additions to
  `test_hand_kinds.py` and `test_count_hand_kinds.py`).

Nothing in the code names a card. The lists, kinds, opponent and grid are files.

## The grid

648 cells: one value of each of five inputs. Which values are in it is the model's
choice except where marked.

| Input | Values | Whose |
|---|---|---|
| Opponent | his card list of 17 (2026-12-02), dealt exactly; 11, 18 and 21 hand traps in 40 with every card as likely and Droll a third as likely | The list and "18, equal, Droll a third" are Zach's words. That the number held follows 18 in 40 and each card is then drawn at those weights is the model's reading. 11 and 21 are the spec's proposed range. |
| Reading of a scored hand | expected (the one line worth most over what they may hold); blind; aware | Expected is the model's reading of Zach's player of 2026-12-03. The other two are its two sides. |
| Score | as scored; first pieces count most (square root); only a full board counts (square). Both keep the order of any two boards and leave a board of 250 where it is. | Model. The score is a placeholder. |
| What a further hand trap leaves | measured in the cell (0.80 to 0.96); 0; 1 | Model. Applies only past the three-card sets that were scored. |
| Points for a kept card | 10, 15, 20, 25, 35, 50 | 25 is Zach's (2026-12-03). The rest are the weights the record counted at. |

Not in the grid, and why:

- **The three Dominus cards.** No hand has ever been scored against them. Their share
  of the 18 is given to the other eight cards. Counted as cards that do nothing they
  would make 18 act like about 13, which is inside the range.
- **The opponent's timing.** The hands behind the 1,138 lists were scored against the
  first-chance opponent only. The record's own comparison stands in: the imported list
  ranked 50th of 378 against the opponent who picks the worst point and 674th of 1,138
  against this one (README, "The first-chance run, read").
- **"Wait on the Ash", Ghost Ogre's other habit, the End Phase.** Each changes what
  the hands do and needs the engine (stage 1).

## Checked against the record

- At the cell the record's last count was printed at, the recount gives the same
  numbers: best list 117.5 (14-non-engine core, 2 Chimera Fusion, 3 Apprentice, 13
  non-engine), the 14-non-engine list as it is 117.4 and 2nd, the imported list as it
  is 110.6 and 674th. The blind and aware cells give the record's 113.4 and 127.5.
- On a sample of 12 lists the recount and `list_numbers` agree to the last digit.
- The ledger's rows add up to the counter's difference between the two lists to within
  10^-12, on both pairs below. This is the stage's "done when".

## A defect found on the way: the count was not repeatable

Run twice, the saved counter gave the 14-non-engine list 117.44556 and 117.44530. Where
two scored sets of hand traps left a kind the same board, which of them stood for a
larger set was decided by the order Python happened to put a set of strings in, which
changes from one run to the next, and the two can differ in how many kept cards the
line used. The sets are now gone through in a fixed order (`Model.against`). Three
runs under three different hash seeds give the same value to the last digit, and a
test holds it there. Every number in the README printed to one decimal is unchanged.

The spec's first principle is that deterministic means repeatable. The count was not,
by two parts in a million.

## The result

### In every cell: 2 of 55

55 decisions: for each of the two cores, each further copy of each varied card in
place of a non-engine card (24); one more of one varied card in place of one of
another, the number of non-engine cards unchanged (30); and the 14-non-engine core in
place of the imported one.

Two keep their sign in all 648 cells, and they are one finding: on the 14-non-engine
core, **a Chimera Fusion is worth more than a Bifrost or a Terraforming** (+0.2 to
+2.5).

The spec's K0 reads "fails if no conclusion holds in every cell: then the inputs are
the whole question". It does not fail, by that one finding. Read plainly, the inputs
are nearly the whole question.

Which input turns a decision over when it alone is moved from the reference cell:

| Input | Decisions it turns, of 55 |
|---|---|
| Points for a kept card | 31 |
| Opponent | 14 |
| Reading | 13 |
| Score's shape | 11 |
| What a further hand trap leaves | 4 |
| None alone, but two or more together | 18 |

The 18 are what section 17.3 warned of: decisions that no single input turns and two
together do.

Near misses, each against in fewer than 60 of the 648 cells and only with two or more
inputs moved: Apprentice over Bifrost or Terraforming (23 to 35 cells against);
Chimera Fusion over Bifrost or Terraforming on the imported core (44, 45); the second
and third Bifrost and Terraforming costing a slot on the 14-non-engine core (36 to
62); a third Gazelle costing one (37).

### With Zach's ruled inputs held to his rulings: 37 of 55

Kept card at 25, the expected reading, and the opponent as his list of 17 or his 18
with every card as likely. Only the score's shape and what a further hand trap leaves
move. 18 cells. This is the second of the two columns section 17.3 asks for, and it is
conditional on those rulings.

Hold in all 18, as groups (ranges over the 18 cells; every row is in `grid.txt`):

| What | Both cores | Range |
|---|---|---|
| Each Bifrost, and Terraforming, in place of a non-engine card | costs the slot | -0.5 to -2.3 |
| A second and a third Gazelle in place of a non-engine card | costs the slot | -0.7 to -2.8 |
| One for One in place of a non-engine card | costs a little | -0.3 to -1.6 |
| Apprentice in place of a Bifrost, a Terraforming or a Gazelle | better | +1.1 to +2.2 |
| Chimera Fusion in place of a Bifrost, a Terraforming or a Gazelle | better | +0.3 to +2.3 |
| One for One in place of a Bifrost, a Terraforming or a Gazelle | better | +0.3 to +1.8 |
| On the imported core only: a second and third Chimera Fusion in place of a non-engine card | costs a little | -0.3 to -1.2 |
| On the imported core only: Apprentice in place of One for One | better | +0.7 to +1.5 |
| On the imported core only: Apprentice in place of a Chimera Fusion | better | +0.2 to +1.6 |
| On the 14-non-engine core only: Chimera Fusion in place of One for One | better | +0.2 to +0.7 |

Change sign inside the 18 cells, so not decided even at his rulings:

| What | Range | Turned by |
|---|---|---|
| Each Apprentice in place of a non-engine card, both cores | -1.0 to +1.5 | the score's shape; 17 against 18 |
| A second and third Chimera Fusion in place of a non-engine card, 14-non-engine core | -0.7 to +0.3 | the score's shape; 17 against 18 |
| The 14-non-engine core in place of the imported core | -1.4 to +2.6 | "only a full board counts" |
| Chimera Fusion against Apprentice, and against One for One on the imported core | -0.5 to +0.7 | 17 against 18; the score's shape |
| Bifrost or Terraforming against a Gazelle | -0.5 to +0.7 | several |
| Apprentice against One for One, 14-non-engine core | 0.0 to +0.7 | two inputs together |

Bifrost against Terraforming is level in every cell by construction: the count treats
them as one card. That is an assumption of the kinds file, not a finding.

### The list each value implies

The best list when one input is moved and the rest stay at the reference cell:

| Moved to | Core | Chimera Fusion | Apprentice | Bifrost | Terraforming | One for One | Gazelle | Non-engine |
|---|---|---|---|---|---|---|---|---|
| (reference) | 14-non-engine | 2 | 3 | 0 | 0 | 0 | 1 | 13 |
| Opponent: 11 | 14-non-engine | 3 | 3 | 0 | 0 | 0 | 1 | 12 |
| Opponent: 18, every card as likely | imported | 1 | 3 | 0 | 0 | 0 | 1 | 18 |
| Opponent: 21 | imported | 1 | 2 | 0 | 0 | 0 | 1 | 19 |
| Reading: blind | 14-non-engine | 1 | 0 | 0 | 0 | 1 | 2 | 15 |
| Reading: aware | 14-non-engine | 3 | 3 | 0 | 0 | 0 | 1 | 12 |
| Score: first pieces count most | 14-non-engine | 1 | 3 | 0 | 0 | 0 | 1 | 14 |
| Score: only a full board counts | imported | 1 | 2 | 0 | 0 | 0 | 1 | 19 |
| Kept card: 10 | 14-non-engine | 3 | 3 | 0 | 0 | 1 | 3 | 9 |
| Kept card: 15 | 14-non-engine | 3 | 3 | 0 | 0 | 1 | 1 | 11 |
| Kept card: 20 | 14-non-engine | 3 | 3 | 0 | 0 | 0 | 1 | 12 |
| Kept card: 35 | imported | 1 | 2 | 0 | 0 | 0 | 1 | 19 |
| Kept card: 50 | imported | 1 | 0 | 1 | 1 | 0 | 1 | 19 |

- **His 17 and his 18 give different decks.** The card list of 2026-12-02 gives the
  14-non-engine core with 13 non-engine cards; "18, every card as likely" gives the
  imported core with 18. One more hand trap, spread evenly instead of three Ash, three
  Ogre and three Fuwalos, is enough. The two statements are both his.
- **The number of non-engine cards is the kept-card weight returned.** Over all the
  other inputs the best list holds 8 to 11 at 10 a card, 9 to 13 at 15, 10 to 19 at
  20 and at 25, 15 to 19 at 35 and 19 at 50. At his 25 the other inputs decide it.
- Over the 648 cells 34 different lists are best somewhere. The imported list as it is
  ranks between 76th and 1,108th; the 14-non-engine list as it is between 1st and 546th.

## The ledger

### The 14-non-engine list with a second Gazelle, against itself without

The pair the record's two methods disagree on most (the count said -1.5 for a second
Gazelle; Zach's own three-card hand went from 115 to 240 with one). At the reference
cell the list with the second Gazelle is 2.69 behind.

| Where it comes from | Share of deals | Adds |
|---|---|---|
| Deals that hold the card that differs (a Gazelle where the other list holds a non-engine card) | 12.5% | -2.19 |
| Deals that are the same five cards in both lists | 87.5% | -0.50 |

Split the other way: valued from one set of scored hands, the two lists are 1.90
apart; the other 0.79 is the same hands having been scored a second time on a deck with
two Gazelle and coming out lower.

- **That 0.79 is the search, not the card.** A hand of the same five cards, with a
  second Gazelle in the Deck where a non-engine card was, has every line it had before
  and more. Going first, nothing fetches a non-engine card from the Deck. So it cannot
  be worth less, and here it is, by 0.8 of a 2.7 difference. [Argued from the card
  pool, not proven; the fill of non-engine cards also differs by one card.] It is a
  direct measure of how far two searches of the same hands sit apart in this data:
  about a point on a list.
- **The largest single row is the count's known blind spot.** Starter, Apprentice and
  Gazelle with two non-engine cards is valued as starter and Apprentice with the
  Gazelle counting for nothing, 128 against 163 for the same hand holding a hand trap
  in its place. The count values a hand of three playable cards as its best two (README,
  "Limits"). So the ledger shows where the -1.5 comes from: mostly from hands in which
  the count cannot see what the Gazelle does.
- Over the grid the list with the second Gazelle is ahead in 204 cells and behind in
  444, from -5.2 to +4.7. The reading alone turns it (blind).

### The 14-non-engine list against the imported list

His two lists. +6.84 for the 14-non-engine list at the reference cell. They share 36%
of deals card for card, and those add +0.16; the rest is the cards that differ. The
rows that add most are Apprentice beside Toon World where the imported list holds a
field fetcher beside it (177 against 134), and a starter where the imported list holds
a non-engine card (starter with Toon World 154 against Toon World alone 129); against
that, the further copies of the starters, where a second starter in hand adds nothing
and takes the place of a kept card (127 against 153). No row
adds more than 0.22; the twenty largest add 1.2 of the 6.8. The difference is many
small rows, not a few hands.

Over the grid: ahead in 477 cells, behind in 171, from -15.2 to +23.5. The kept-card
weight alone turns it, at 50.

## What it says about the next stages

The model's reading, not ruled.

1. **The dominant input is the points for a kept card,** and it is an exchange rate
   between two things the tool cannot compare by itself: board now, and a hand trap
   for the opponent's turn. The spec already says the tool reports the best engine at
   each number of non-engine cards and Zach picks the number (section 14, item 2).
   Stage 0 agrees: of the 30 decisions that leave that number alone, 21 hold at his
   rulings; of the 24 that change it, 16 do, and all 16 say "costs the slot".
2. **His 17 and his 18 have to be reconciled** before any contest is called: they pick
   different cores. This is a question only he can settle and it has a concrete form
   (the two decks above).
3. **The score's shape turns what is still open at his rulings** (Apprentice, the
   second Chimera Fusion, the core). Stage 4, the score fitted to his judgment, is on
   the path of those three and not of the fetchers.
4. **The fetchers are the nearest thing to settled.** At his rulings Bifrost and
   Terraforming lose to Chimera Fusion, Apprentice and One for One (against a second
   Gazelle they are level), and across the whole grid they cost a slot in all but the
   lowest weights. If one contest is to be checked first in the engine for
   agreement with this data, it is the cheapest: the prediction is one-sided.
5. **A point on a list is inside the noise of this data** (the 0.79 above). Nearly
   every range at his rulings is under two and a half points.

## Limits

- Everything under "What these numbers are".
- The grid's values are the model's choice. A wider grid can only turn more decisions,
  never fewer.
- The lines were found under the score as it is and at 25 a kept card. A reshaped cell
  re-reads the same lines; it does not search for the lines that score would prefer.
- What the card that draws leaves when it is not answered (0.42) is read once from the
  five hands scored for it and is the same in every cell.
- A decision's number is a mean over pairs of lists. In the reference cell a single
  pair can sit on the other side of zero from the mean; `grid.txt` prints the
  smallest and largest pair beside each.
- Kinds, roles and the assumption that Bifrost and Terraforming are one card are the
  hand-kinds file's, unchanged.

## Running it again

```bash
D=results/toon_chimera_hand_traps    # unpack first_chance_run_2026-12-03_results.tar.gz and g4_fuwalos.json there
N="s1 s2_apprentice s2_one_for_one s2_third_fusion g2_fetchers g3_second_line g1_fusion pilot f1_fusion_targets gz_gazelle"
python scripts/recount_grid.py --config config/toon_chimera_hand_kinds.json \
    --space config/toon_chimera_build_space.json --grid config/toon_chimera_input_grid.json \
    --scores $(for g in $N; do echo $D/c1_$g.json; done) \
    --scores-more $(for g in $N; do echo $D/c2_$g.json; done) \
    --draws $D/g4_fuwalos.json --out results/toon_chimera_stage0/grid.json --workers 3
```

25 minutes on three low-priority processes. `--from stage0_2026-12-06/grid_values.json.gz`
prints the report again in a second. `scripts/deal_ledger.py` takes the same inputs and
`--first`, `--second`, `--grid-values`.
