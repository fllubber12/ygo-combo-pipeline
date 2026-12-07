# Inputs-first proposal: sort the inputs by what a change costs, then buy precision where the answer moves

**Where the variance lives (list level, from the record)**

| Source | Size seen | Cost of a change |
|---|---|---|
| Opponent timing | imported list rank 50 of 378, then 674 of 1,138 | new tree, full re-solve (B5) |
| Opponent count | best engine count 18-19 / 24 / 26 at 17 / 11 / 6 hand traps | re-price, no engine (B5) |
| Kept-card weight | best non-engine count 7 / 11 / 14 / 17 at 15 / 25 / 35 / 50 | mostly removed once the owner fixes the count (C2) |
| Fixed line / plan / sees their hand | one list: 109.6 / 117.4 / 126.4 | solver only |
| Score sizes | never varied | unknown |
| Search noise | 1-2 points a list | solver only |

## 1. Sub-problem map

| # | Sub-problem | In → out | Sensitive to | Provably not sensitive to |
|---|---|---|---|---|
| 1 | Sensitivity ledger | saved scores, 1,138 lists → sign of each card-count decision per grid cell | every input (its purpose) | the solver |
| 2 | Tree-changing inputs | owner's examples, engine tests → timing per kind, Dominus rules, Mind Scan behaviour, turn boundary | owner's reading; engine (D) | count, odds, score |
| 3 | Re-pricing inputs | count, kind odds → weights on chance branches | owner | the tree (B5) |
| 4 | Score sizes | judged end positions → a set of admissible scores | owner's judgment, named opponent | the tree, if pruning is score-free |
| 5 | Non-engine count | owner's choice → strata, slot price curve | kept-card weight | nothing in-model (C2) |
| 6 | Hand odds, dead hands | list → exact rates | build space | all other inputs (C1) |
| 7 | Feasibility | a few hands → position counts, key audit | engine; item 2 | count, odds, score |
| 8 | Declared-game hand value | hand, Deck, rule → tree with end features per branch | item 2; Deck thresholds (A5) | items 3, 4 |
| 9 | Paired list differences | item 8 on shared contexts → difference with interval | items 3, 4 by re-pricing | shared hands (A9) |
| 10 | Whole-space valuation | hand table → best core per count | items 3, 4, 5 | search method (lookup, A10) |

## 2. Stages

**S0. Ledger (day 1, no engine, about an hour of compute).**
- **Done:** recount the 1,138 lists over count (11/18/21), weight (15/25/35) within each fixed non-engine count, the three readings, and four order-keeping reshapes of the board score. The owner writes his predicted signs first.
- **Depth:** every named decision has a sign in every cell and a flip point. The decisions are Bifrost, Terraforming, second Chimera Fusion, Apprentice, One for One, second Gazelle, the Chimera package and the core. Rank variance is attributed to each input. No new hands are scored.
- **Owner sees:** one table, "holds everywhere / flips at X".
- **Fails by:** K0, nothing holds, so the inputs are the whole question. Or a reshape alone reorders the top, which puts S2 on the critical path.
- **Hands on:** the open-decision list, and for each the (hand, holding) contexts carrying most of its difference.
- **Caveat:** saved lines were chosen at 25 under the placeholder score, so "flips" is reliable and "holds" is provisional.

**S1. Pin what changes the tree (days 1-2, owner plus existing scripted-duel tests).**
- **Done:** rule on the lone-Ash reading, the Ghost Ogre variant, the three Dominus rules, Fuwalos draws and whether Rahamu's End Phase draw is inside the turn. Test the D items in the engine, above all Mind Scan's reveal (B3).
- **Depth:** each item has a ruling or a test result in config, and at most two timing variants survive. Each question is two saved boards from one hand under the two readings.
- **Fails by:** "both happen" makes that item a grid axis, priced at one extra solve per context. If the engine lacks the reveal, that is a declared limit or the patch of spec item 7.
- **Hands on:** the game S3 to S5 solve. This is the only input whose change voids engine work.

**S2. Sizes where the games are (days 2-3).**
- **Done:** a judgment session on saved end positions, sampled by how often the declared game produces them. 96% of games face a hand trap, and boards keep 0.61 / 0.36 / 0.23 against one, two, three. So it is mostly broken boards and "board plus cards kept", with wins-of-ten anchors and ten blind repeats.
- **Depth:** K4 passes, and the open-decision list is the same under two scores drawn from the admissible set. No point fit; full boards are barely sampled.
- **Owner sees:** the ledger rerun under his own answers.
- **Fails by:** self-agreement under 85%, so readouts only.
- **Hands on:** the score set, and the smallest difference that matters, in wins.

**S3. Feasibility, in parallel from day 2 (machine only).**
- **Done:** harness, key audit, and exhaustion of three hands with no opponent, then one of them with holdings as chance nodes under S1's rule.
- **Why both:** B4 and B6 mean the no-opponent size does not bound the declared size.
- **Owner sees:** his Rabbit and Swordknight lines found unaided, and a route list for the three hands.
- **Fails by:** K2 or K3. Then the product is the ledger plus bounded differences.

**S4. Paired solve of the open decisions (from day 4).**
- **Done:** the declared game on shared contexts only (A9), hands of three or fewer engine cards first (A8, and the record's 4-5 engine hands gained 2.9 and 0).
- **Sizing:** at the K3 cap of one core-hour a hand, about 190 hands a day. The record found 164 hands decide half of every list's deals.
- **Storage:** whole trees with end features per chance branch, so count, odds and score re-price without the engine.
- **Owner sees:** one decision a day as a difference with an interval, starting with two lists he names.
- **Tested by:** brute-force agreement on small hands, identical results across worker counts, and his Rahamu line.
- **Fails by:** an interval inside the S2 threshold, reported as a tie.

**S5. Widen.** A hand table with A11 certificates; every core by lookup at each non-engine count, fills by functional class (A4); the slot price curve and its knee. Lookup is global because swaps are not safe (A10).

The vacuum is not a stage. It is the no-holding branch of every S3 and S4 tree, exact for the 4% cell (B4).

## 3. Why this beats vacuum-first

Vacuum-first is the best alternative, and it loses on five points.

1. **Kill order.** K0 costs an hour and no engine, yet it sits at B0, after the harness, the solver and the route map.
2. **Its insulated output prices 4% of games.** A6 says the vacuum cannot see redundancy. The record's first build comparison was a vacuum ranking and one Ash voided it. A third playable card moved a hand from 115 to 240 (B6).
3. **False carry-forward.** Stage A½ is impossible from stored positions (B4). A position must include holdings and Mind Scan's reveal, so A3's key and store are rebuilt at B2.
4. **The tree-changing rulings come last.** The Dominus rules and timing arrive at B1, after the solver is built, yet timing is the largest measured term.
5. **Its judgment session rates full boards,** which occur about one game in twenty.

What it gets right, and I concede: exhaustion is tested in its easiest setting, the route map is the output the owner recognises fastest, and its early facts are insulated by construction. Mine are insulated only by bracketing. I keep those three as S3, in parallel.

What an exact solver adds once inputs are settled:
- the plan value inside a bracket now 17 points wide (109.6 to 126.4), where Apprentice and the second Gazelle change sign;
- three-card hands, which the count values as their best two;
- the Deck behind the hand (A5);
- the last 1-2 points of noise.

What it cannot add: the non-engine count, the timing, the score, or any robustness to them.

## 4. Strongest objection

S0 to S2 rest on the retired data, and the owner has watched three recounts reverse. Another recount can look like the same shallowness, and it understates sensitivity for the reason in S0's caveat.

My answer: the ledger orders the work and supplies no number to the final answer, and its two verdicts are read asymmetrically.

The objection wins in two cases.
- **Nothing flips** within a fixed non-engine count and the score set. Then inputs-first cost a day or two of the owner's attention for nothing, though parallel S3 loses no machine time.
- **The owner will not answer judgment questions before seeing new machine output.** Then the route map must lead, and my order becomes the spec's with B0 and S1 moved to the front.

## 5. What nobody asked

Which inputs change the tree and which only re-price it, and whether the solver's own shortcuts move an input from the second class to the first.

The spec promises that a refitted score is recomputed without the engine. That holds only if nothing was pruned by score: any bound-based cut made under one score version discards branches another version would choose, so the score silently becomes as costly to change as timing. The rule this needs is that the solver prunes only by dominance that holds under every admissible score. S3 must measure tree size under that rule, not under a scored cut.