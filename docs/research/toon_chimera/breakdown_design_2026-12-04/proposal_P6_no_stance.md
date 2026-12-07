# Proposal (control, no lens): order the unknowns, not the parts of the game

**Framing.** "Vacuum, then hand traps" sequences parts of the game. By B1 the declared game is a one-player game with chance, and the vacuum already needs chance nodes (A3). So there is one solver and one stored object: a hand's tree with chance branches and end-position features. "No opponent" is that solver's first test setting and one permanent column of the result (the 4% cell, A6), not a stage that yields deck conclusions. I sequence unknowns: free kills, then one hand, then scale. Score sizes, opponent count and odds are bound last, onto stored trees (B5). The hybrid: risk-first picks day 1, vacuum-first proves the solver, a vertical slice adds the opponent, decision-backward scales, inputs-first decides what is stored.

## 1. Sub-problem map

| # | Sub-problem | In | Out | Sensitive to | Provably not sensitive to |
|---|---|---|---|---|---|
| 1 | Engine truth | Card text, the seven questions of facts D, scripted duels | Yes or no per fact | Engine version | Opponent and score inputs |
| 2 | Position identity | Engine state digest | An audited merge key | Engine internals | Deck, opponent, score |
| 3 | Hand tree, opponent holds five blanks | Hand, fullest Deck | Reachable end positions as features; Deck cards touched | Copies left at thresholds, draws (A5, A3) | Score, opponent count, odds, timing (C1) |
| 4 | Dead-hand set | Witness lines and exhaustion from 3 | The set; every core's exact dead rate | Zach's meaning of "nothing meaningful" | Opponent inputs, score sizes (C1) |
| 5 | Hand tree with first-chance nodes | Solver of 3, rule file | Tree with chance branches | Opponent timing; Mind Scan behaviour (B3, B5) | Opponent count, odds, score sizes (B5) |
| 6 | Interaction order | Full five-card trees | Whether sub-hands predict a hand | Opponent on or off (A6, B6) | Odds of hands |
| 7 | Score | Zach's judgments of generated boards | Admissible scores | Named opponent, kept-card weight | Nothing; but 3 to 5 are insulated from it |
| 8 | Paired list difference | Trees of hands that differ | Difference with interval | Every input, by re-pricing | Hands both lists share (A9) |
| 9 | Candidate search and slot price | Contested counts, Zach's non-engine count | Best and tied lists; price curve | Non-concavity (A10); kept-card weight (C2) | Fill inside a functional class (A4, A10) |

## 2. Stages

Days are sizes, not promises. Zach rules four one-liners: tie margin; engine patch (spec item 7); Dominus rules (item 8); the non-engine count at the end.

**Stage 0, day 1, no search.**
- **Done:** (a) the spec's step B0 moved to the front: recount the 1,138 saved lists across the input grid, about an hour. (b) The facts-D questions settled by scripted duels, shown as seven yes/no lines. (c) Zach writes his predictions and the smallest difference he would change a card for.
- **Done when:** (b) agrees with card text and with him.
- **Shallow:** (a) rests on inexact scores; it only names the contested counts and the inputs that flip them, and none of its numbers is reused.
- **He reacts to:** the holds/flips table; seven facts about his own cards.
- **Fails:** nothing survives the grid (K0: settle inputs first); the engine contradicts a card (fix before any solve).
- **Hands on:** the decision list; the vacuum defined as "five blanks", a cell of the declared game; the tie margin, which sizes per-hand accuracy (A9).

**Stage 1, days 2 to 4: can one hand be exhausted?**
- **Done:** harness, then position counts under a conservative and a candidate key on three hands against blanks: a brick (shown day 2), Swordknight alone, Rabbit alone. Output is each hand's non-dominated end boards; no score is used.
- **Done when:** audited merged positions have identical subtrees; results match across runs, worker counts and brute force on the brick; his two boards appear unaided or are beaten by boards he accepts.
- **Shallow:** three hands, no lists.
- **Fails:** over 10^7 positions or a core-hour (K3). Then the no-hand-trap branch is carried as an interval (his replayed line below, a ceiling above) and stage 2 still runs.
- **Hands on:** solver, key, real boards for judgment session one (K4).

**Stage 2, days 4 to 6: same solver, opponent on, same hands plus his two Rahamu hands.**
- **Done:** holdings enter as chance nodes.
- **Done when:** the Rahamu line comes out unaided; a value re-priced from the stored tree at 11 and 21 hand traps equals a fresh engine solve; cost per hand is measured by branch.
- **He reacts to:** his line, the exploit list, board kept against 0 to 3 hand traps.
- **Shallow:** five hands.
- **Fails:** declared hands cost over about 20 times vacuum hands (his threshold to set; see section 4); or re-pricing disagrees, so B5 is false and every count needs the engine.
- **Hands on:** the cost that sizes everything after; boards for session two (kept cards, named opponent).

**Stage 3, from day 6, a result daily: his two lists.**
- **Done:** only hands holding a differing card are solved (A9), in descending probability. The unsolved tail is bounded by its mass times the score range, so the interval is deterministic and narrows daily. The first 50 hands also answer sub-problem 6. In parallel, the dead set for the whole space: replay a live sub-hand's line as witness, exhaust hands with none.
- **Compute:** four low-priority processes (the measured safe load) solve about 1,150 hands a day at today's cost.
- **Done when:** the interval excludes zero or sits inside the tie margin.
- **Fails:** neither within budget; reported undecided, with the open mass.
- **Hands on:** every tree, valid for any list its certificate covers (A11).

**Stage 4: widen.** Single swaps on the contested counts, double swaps for cards the stored plans use together (A10), across the grid; the slot price curve; the spec's section 5 report.

## 3. Why this order

The best alternative is the spec's. Its error is carrying the vacuum through to ranked lists (step A5).
- **Wrong cell:** that ranking is the 4% cell (A6), blind to redundancy, and the spec's own guard predicts it wrong: a fifth reversal, planned (C3).
- **Wrong budget:** a vacuum hand table over the space spends the scale budget on trees that give the declared game one cell, a prefix and lower bounds (B4).
- **Not computable:** stage A-half cannot be computed as written (B4).
- **Kill order:** B0, an hour with no engine, waits behind days of solver work. The cost of a declared-game hand, which sizes the mission, is not measured until B2.

What the spec gets right I keep: first exhaustion with no opponent, where a failure has one cause, and no contested input before day 4. A pure vertical slice loses that; I concede the point to the vacuum.

## 4. Strongest objection

"You leave the vacuum after three hands, so Zach never gets the one complete input-free product, and by day 4 the opponent's rule is inside the work."

Answer: the complete input-free products survive (the dead set, every core's exact dead rate, reachable boards), because none needs a list ranking. Count and odds are re-priced; timing is in the grid at a re-solve cost stage 2 measures.

The objection wins in one case: stage 2 finds declared hands far costlier than vacuum hands. Then a declared table is out of reach on this laptop, the vacuum table with replayed lower bounds is the only whole-space product, and the spec's order is right, with the declared game reduced to checking single decisions.

## 5. What nobody asked

K3 gates the mission on the wrong branch. The no-opponent Rabbit tree is the simplest to state but the deepest (about 110 actions; 20,000 lines reached 59), and it is the cell with 4% weight. A list tolerance t allows an error of t/0.04 there: 25 points of slack per point. Branches where a first effect is negated carry far more weight and are predicted, not proven, to be shallower: a lone starter keeps 8 of 223 after Ash. So set accuracy per branch by its weight, test exhaustion where the weight is, and let a K3 failure produce an interval on one cell, not the end of the exact mission.