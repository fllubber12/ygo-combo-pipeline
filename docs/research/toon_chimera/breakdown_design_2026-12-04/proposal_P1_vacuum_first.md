# Proposal: vacuum first as an order of runs, not an order of deck-building

**Position.** Three concessions up front:
- **List ranking:** the vacuum's ranking of lists is the 4% no-hand-trap cell (A6). It gets one labelled table and no depth.
- **Knockouts:** stage A½ as specified is impossible (B4) and is deleted.
- **Recount:** the no-engine recount (spec B0, K0) goes before everything, because it costs an hour.

**What the vacuum stage is for:**
- proving the instrument where the right answer is known to the owner and to brute force;
- the tables that hold at full weight in every grid cell (dead hands, the engine answers of D, Deck-copy thresholds);
- supplying, score-free, the boards and hand-trap windows that later stages are built from.

## 1. Sub-problem map

| # | Sub-problem | In | Out | Sensitive to | Provably not sensitive to |
|---|---|---|---|---|---|
| 1 | Instrument | Engine, three hands | One solver with chance nodes, audited key, full prompts | Engine behaviour (D), key soundness | Every opponent and score input |
| 2 | Dead set | Hands, instrument | Exact dead hands; dead rate of all 19,025,093 cores by lookup | Build space, fill class (A4) | All inputs (C1) |
| 3 | Vacuum hand structure | Hands in deal-weight order | Frontier of reachable end positions, routes, what each line takes from the Deck | Deck contents (A5) | Score sizes, opponent |
| 4 | Exposure windows | Frontier lines replayed against a silent opponent holding every kind | Every point where each kind could legally be used | The eleven card texts | Count, odds, timing rule |
| 5 | Score | Boards from 3 and 7, the owner | Fitted score with its range | His consistency, the named opponent | The solver |
| 6 | Opponent rule completion | Owner (Dominus rules, Fuwalos draws) | Config file | His rulings | Our list |
| 7 | Declared-game hand solve | 1 and 6 | Tree with chance branches and end features | Timing (B5) | Count, odds, score (re-priced without the engine) |
| 8 | Paired list difference | 7 on the hands that differ | Difference with an interval | Accuracy on paired contexts (A9) | Shared hands (they cancel exactly) |
| 9 | Candidate set | 2, 3, 8 | The lists to value | Non-concavity (A10) | Section 5 below |
| 10 | Slot price | 8 across counts, per functional class | Price curve and its knee | Kept-card weight (C2) | Shared hands |

## 2. Stages

**S0, day 0, no engine.**
- **Done:** the owner writes predictions (engine count, order of three lists, five hands he calls dead, what Rabbit alone ends on). The 1,138 lists are recounted over the grid.
- **Owner sees:** a "holds / flips at X" table.
- **Fails by:** nothing holds (K0). Inputs are then settled before anything is built.
- **Hands on:** the grid and his predictions.

**S1, days 1 to 3: the instrument, no opponent.**
- **Done:** build the declared-game solver from the start, with nature nodes for draws and for hand-trap revelation (B1). The opponent's hand is set to five blanks, so the vacuum is a setting of the instrument and not a separate build.
- **Depth:** exact on three hands and nothing else. End positions are compared by dominance on features the owner agrees are never worse in greater number; incomparable ones are kept as a frontier, so no score is used.
- **Owner sees:**
  - day 1: the seven engine answers of D as a yes/no table;
  - day 2: positions by depth on three hands under two keys (K2, K3);
  - day 3: whether his Rabbit and Swordknight lines are found unaided.
- **Fails by:** K3 means exactness is dead in every order, learned at the lowest price, and the mission becomes bounds. K2 means that key is dead.
- **Hands on:** the whole instrument, unchanged.

**S2, days 3 to 5: vacuum facts, time-boxed at two days.** The compute runs overnight while S3's rules are written.
- **Done:** hands are solved in order of deal weight (A8), with fill classes kept separate (A4). Outputs:
  - the exact dead set, and so the dead rate of every core;
  - A6 and A7 tested as predictions written beforehand (starter alone against pair against four-engine; six or seven routes; what binds);
  - the frontier boards;
  - the exposure windows;
  - what each frontier line takes from the Deck (A5, A11);
  - one list table, headed "no opponent: 4% of games".
- **Deliberately shallow:** no full hand table and no list search.
- **Owner sees:** the dead-hand list and the route map, both checkable from his own knowledge.
- **Fails by:** A6 false means hand value does not collapse to starter class, and the job size (K1) is revised before S3. Routes he does not recognise send the work back to S1 (prompt set or key).
- **Hands on:** the dead set (full weight in every cell), boards for the judgment session, the windows, and the copy thresholds that say which list dimensions can matter at all.

**S3, days 5 to 8: first contact.**
- **Done:** the same solver with blanks replaced by holdings, on two hands (his Berfomet hand and Rabbit alone). Every negated position is played on in the engine; nothing is read off stored vacuum positions. The tree is stored with chance branches and end features (B5). In parallel: the judgment session on S2 boards plus S3's broken boards (K4), and the Dominus rules.
- **Tests:**
  - the zero-hand-trap cell reproduces S2 exactly;
  - his Rahamu line comes out as he described it;
  - the position count with chance branches stays inside the K3 threshold (call it K3b).
- **Owner sees:** the plan for his own hand against each holding, and the exploit list.
- **Fails by:** K3b. Then values become intervals: lower by replayed plans, upper by the sees-their-hand relaxation.

**S4, days 8 to 10: two lists he is choosing between.**
- **Done:** the paired difference over only the hands that differ (A9), in each grid cell. Count and odds are re-priced without the engine; timing is re-solved.
- **Fails by:** the interval spans zero. The lists are reported as tied.

**S5: widen.** Candidate set (section 5), one-swap neighbours, slot price per functional class, and the report.

## 3. The argument

The best alternative is the declared-game slice first: S3 on day 1, because the vacuum is 4% of the weight and B6 puts the list differences in the interactions. It is right about the weight, and I have adopted its conclusion for list ranking. It is wrong on three points.

- **Attribution.** If the Rahamu line fails to come out there are four suspects: the key, chance handling, the reading of the opponent's rule, and the plan under hidden holdings. The record has this failure: "at the best moment" was built as an opponent who sees our hand and sat inside results for hours (spec section 2, item 3). In the vacuum only the first two suspects exist, and his two lines plus brute force convict or clear them.
- **Kill order.** K3 failing with no opponent kills exactness for every order. Tested inside the larger tree it costs more, and a failure does not say which tree was too big.
- **Insulation.** On day 1 it needs Dominus rules (unruled), Fuwalos draw scoring (open) and a timing reading. Every reversal in four days followed an input (C3). S1 and S2 use none.

The price of my order over the alternative is about two days of laptop time that overlap S3's set-up. S1 is work the alternative does anyway.

## 4. The strongest objection

"S2 is the stall with better branding: its facts are true and nearly useless, since B4 denies reuse and B6 says what matters is absent."

For values, this is mostly conceded. Nothing in S2 is a declared-game number except the dead rate and the 4% cell. It earns two days for three reasons:
- the dead set carries at full weight into every cell;
- S3 needs the board catalogue and the windows regardless;
- A6 has to be tested because the job's size depends on it.

The objection wins outright in one case: S3 shows that a hand's vacuum structure (how many of its sub-hands are live alone) does not predict what it keeps after a hand trap. The record gives reason to fear this: a second starter did not help when both needed the Normal Summon. In that case the vacuum plays no part in choosing lists, and vacuum-first survives only as the instrument's test.

I also concede a second case: if S1 overruns three days, S2 is cut to the dead set alone.

## 5. What nobody asked: where the candidate set comes from

The ruling says "a candidate set before the whole space". A10 says single swaps can miss the best list. Nobody has said who picks the candidates, and "best under declared inputs" silently becomes "best among those we happened to try".

This is the one place the vacuum can serve list choice honestly.
- **Rule:** count over all 19 million cores on input-free features only: dead rate, share of deals with two independently live sub-hands, and copy thresholds crossed. Keep the unbeaten cores at each non-engine count.
- **Check:** at S4, feature differences must predict the sign of solved differences.
- **If the check fails:** candidates are owner-nominated plus neighbours, and the report's claim is worded "best among the lists named".