## 1. Scores

| | First output | Kill order | Insulation | Carry-forward | Reaches goal | Independent check | Machine and owner | Facts | Total |
|---|---|---|---|---|---|---|---|---|---|
| P0 | 2 | 2 | 4 | 1 | 2 | 3 | 2 | 1 | 17 |
| P1 | 5 | 3 | 4 | 3 | 4 | 4 | 3 | 3 | 29 |
| P2 | 4 | 5 | 3 | 4 | 3 | 4 | 4 | 3 | 30 |
| P3 | 5 | 5 | 3 | 4 | 4 | 5 | 4 | 4 | 34 |
| P4 | 4 | 4 | 2 | 4 | 3 | 5 | 4 | 4 | 30 |
| P5 | 3 | 3 | 3 | 3 | 3 | 3 | 3 | 3 | 24 |
| P6 | 4 | 4 | 4 | 4 | 4 | 4 | 3 | 3 | 30 |

- **P0:** its bridge (A½ from stored positions) is impossible by B4, and its widest stage is a table E3 makes unaffordable.
- **P1:** best insulation and the only candidate-set rule, but declared-game size is measured only after two days of vacuum facts.
- **P2:** both games sized by day 4, but with no upper bound (B4) its first contest sits in the hands least likely to exhaust.
- **P3:** sound key first, reductions only on failure, and tests with known right answers.
- **P4:** best oracles, but five layers are built before the kill test.
- **P5:** spends the owner's rulings and a judgment session on retired data before a solver is known to exist.
- **P6:** the right reading of K3, sized on the wrong cost figure.

## 2. Does "vacuum first, hand traps second" win?

Yes as the order of tests on one hand; no as the order of products across hands.

- **Yes:** with no opponent the Main Phase is pure reachability (E1), so a missing known line has one suspect. After a negation, play is one-sided again (E5), so that reachability engine is the core every later stage reuses.
- **No:** a vacuum table and list ranking before any hand trap buys the 4% cell (A6) and hands no positions to the declared game (B4). At E3's 10^7 to 10^9 positions for Rabbit alone, I judge it unaffordable over 10^5 units.
- **Correction to all seven:** the vacuum is not the "easiest setting"; Rabbit alone is the deepest tree in the problem. It goes first because a failure there has one cause.

## 3. Convergence and forks

All six agree on these:
- The recount (K0) moves to day 1.
- A½ is deleted.
- Nobody builds a vacuum hand table or ranks lists by it as a product.
- Each test hand is exhausted with no opponent before hand traps are added.
- Two lists are decided by paired difference (A9) before widening.
- Trees are stored and re-priced.

Five also probe the section-D questions in the engine first.

Forks:
1. **What follows the three-hand kill.** P1 does two days of vacuum facts. P2, P3, P4 and P6 go to the declared game on the same hands, because its size is what sizes the mission. Call: declared next; the dead set runs in the background.
2. **What a K3 failure means.** P0 to P5 say the mission becomes bounds. P6 says an interval on one 4% cell. E3 predicts the failure, so this fork decides the project. Call: P6, conditionally.
3. **When the owner's judgment is spent.** P3 and P5 spend it early, before new boards exist. P1, P4 and P6 wait for real boards. P2 asks only at flip points. Call: P2; no score session before a solver exists.

## 4. Best single idea

- **P1:** candidates chosen by input-free features over all 19 million cores, with a test that can fail and a weaker claim if it does.
- **P2:** the difference ledger: pure counting, checked by reproducing the old counter exactly, and able to close contests as ties with zero compute.
- **P3:** the margin fixes the precision needed, and so the K3 threshold.
- **P4:** a no-merge replay solver as ground truth for the key, plus the declared-to-vacuum size ratio.
- **P5:** inputs split into tree-changing and re-pricing; any score-based cut silently moves the score into the first class.
- **P6:** accuracy per branch by weight: tolerance t allows t/0.04 on the no-hand-trap cell.

## 5. Contradicted or unsound

- **P0:** A½ (B4). K3 at 10^7 is the bottom of E3's range, so the gate is predicted to trip with no designed branch behind it.
- **P1, P2, P6:** "frontier", "dominated by", "every monotone score". By E4 nothing dominates without a ranking of zones per card, which is an owner input inside stages sold as input-free.
- **P1 ("the whole instrument, unchanged"), P6 ("one solver"):** a key audited against five blanks has never carried negation flags or the opponent's Graveyard (E5). K2 must be rerun in the declared game.
- **P6:** "1,150 hands a day at today's cost" is the retired inexact search's cost, not exhaustion's. "Negated branches are shallower" rests on one lone starter. By B2 the plan seeks negations that cost little, and I expect those subtrees to be near full size.
- **All six:** re-pricing from stored trees (B5, argued only). A re-weighted chance node can change the best choice above it, so the whole decision graph must be kept. Nobody sized that storage; only P3 and P6 test the claim.
- **All seven:** K2 by "identical subtrees" cannot be checked where it matters without the unmerged solve. State held outside the board (E6) passes a small-hand audit.

## 6. Recommended order

No proposal as it stands. P3 is the spine, with P2's ledger, P4's oracle, P6's K3 and P1's candidate rule, and a capped census before any solve.

| Stage | Done | Test | Left shallow | Owner sees |
|---|---|---|---|---|
| 1. Day 1, no engine | Recount; his predictions and margin; ledger for two lists he names | K0; ledger reproduces the old counter exactly | No number reused | Holds/flips table |
| 2. Days 1-2 | D and E items as scripted positions; digest carrying all of E2 plus off-board state | Text-versus-engine table; equal digests must offer identical prompts under the same random actions | No key reduction | Table in card terms |
| 3. Days 2-4, vacuum census | Positions by depth, capped at 10^7 or one core-hour: a brick, a weak searcher, Rabbit alone, his three-card hand | Merged equals no-merge replay on small hands; same at any worker count; his boards are in the end set | No score, dominance or routes | End boards; lines found or not; growth curve |
| 4. Days 4-6, negation census | Reachability restarted from every negated position, cheap baits included | Zero-trap cell equals stage 3; fixed line ≤ plan ≤ sees-their-hand; re-pricing equals a fresh solve; Rahamu line appears; graph bytes recorded | Recorded rules only | His hand against each holding |
| 5. Days 6-9 | His two lists, differing hands heaviest first; judgment at flip points | Interval excludes zero or sits inside the margin, else a tie | No fitted score | One difference, daily |
| 6. Background from day 3 | Dead set; dead rate of every core; candidate rule | Brute-force sample; his predicted dead hands | No values | Dead-hand list |
| 7. Widen | A contest a day; cores by lookup only if stage 4's cost allows | Features predict solved signs | Whole-space table | Section 5 report |

A cap hit in stage 3 does not end exactness: that cell becomes [replayed line, score cap] at 4% weight, and stage 4 runs. The decision with the owner follows stage 4.

## 7. Strongest objection

Stage 4 is itself unsized: negated starts times subtree size may exceed the vacuum. By day 6 the owner has feasibility tables and a dead-hand list, which is his "shallow" complaint again.

I would switch to P2 as written, on replayed lower bounds, if stages 3 and 4 both still grow at the cap under every sound key. If Rabbit exhausts under 10^6, E3 (a conjecture) was wrong and P1's vacuum-facts stage is cheap enough to insert before stage 4.