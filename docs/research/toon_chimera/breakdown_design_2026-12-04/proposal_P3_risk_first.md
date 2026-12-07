# Risk-first proposal

**Position.** "Vacuum first, hand traps second" is right as the order inside one hand and wrong as the order of the project.

## 1. Sub-problem map

| # | Sub-problem | In | Out | Sensitive to | Provably not sensitive to |
|---|---|---|---|---|---|
| P1 | Robustness | Any list values; the input grid | "Holds everywhere / flips at X" | Every input, by design | Solver quality |
| P2 | Rules fidelity | Card texts, engine | Text-versus-engine table; the horizon defined | Engine and script version | Score, opponent, list |
| P3 | Position identity | Engine | Fork snapshots, state digest, full prompt set | Engine internals | Deck, score, opponent |
| P4 | One hand, no opponent | Hand, Deck | Reachable end positions; what each line took; chance nodes | Copy thresholds, draws (A5) | Score and all opponent inputs (C1) |
| P5 | One hand, declared game | P4's harness; opponent rule | Tree with chance branches and end features | Timing; Mind Scan behaviour (B3, B5) | Count, odds (B5, argued); score |
| P6 | Dead hands | P4 on low-engine hands | Exact dead rate per list | Owner's "nothing meaningful" line; non-engine class (A4) | Opponent inputs (C1) |
| P7 | Score | Owner's judgments | Score range, or readouts only | His consistency; the opponent he names | The solver (features stored, not scores) |
| P8 | Hands to list value | P5 trees, exact odds | List value with interval; slot price | Deck class; kept-card weight | Search: it is counting (A10) |
| P9 | Resolution | Owner's margin; P8 intervals | Tie sets | Score sizes | Nothing proven |

## 2. Assumptions, then the order they force

| Assumption | Cost to test | Damage if false |
|---|---|---|
| Some conclusion survives the grid | 1-2 hours, no engine | Total: nothing worth building yet |
| The engine plays the cards as written | Half a day | Total and silent |
| The engine can be snapshotted | Largely retired (fork 1.6 ms, "plays on correctly") | Low |
| Two positions can be called the same | 1-2 days | Exhaustion fails beyond small hands |
| A hand exhausts with no opponent | 1 more day | Mission becomes bounds |
| A hand exhausts in the declared game | 2 more days | 96% of the weight becomes intervals |
| Owner's judgment fits one score | 40 minutes of his time | Claim shrinks; no work voided |

Thresholds are proposals.

| Stage | Done when | Owner reacts to | If it fails, the project becomes | Hands on |
|---|---|---|---|---|
| **S0, day 1.** Owner writes predictions and his margin. Recount the saved 1,138 lists across the grid under three order-keeping reshapes. In parallel: 30-40 board pairs, 10 repeated. | Fails if nothing holds in every cell; score fails below 85% self-agreement. | Holds/flips table beside his predictions | Grid: the inputs are the product; deliver the flip map, build nothing until he rules. Score: readouts and partial orders, never one number. | Grid and margin |
| **S1, days 1-2.** The seven facts-sheet D questions as scripted positions; a ruling on whether End Phase effects are inside the horizon. | Every row "text says / engine does" agrees, or the deviation is ruled. | A table in card terms | "Best under the engine's rules, deviations listed", or a stop for an engine update. No Mind Scan reveal: holdings stay hidden all turn. | Rules for every later number |
| **S2, days 2-4.** Fork snapshots, conservative digest, explicit chance, every prompt answered. Ladder with no opponent: a brick, a weak searcher alone, Rabbit alone, his three-card Gazelle hand. | Unmerged brute force equals merged on the two small hands; zero unanswered prompts; same result at any worker count; Rabbit alone under 1 core-hour. | Every end board of the small hands; whether his two lines appear unaided; routes against A7 | Bounds: dead rate still exact, ceilings are lower bounds, only paired two-list comparisons survive. A cheaper key and its audit (K2) are built only on this failure. | Harness; P4 outputs, input-free |
| **S3, days 4-6.** Same four hands, declared game, whole range of holdings. | Plan value lies between the replayed fixed line and the sees-their-hand value; his Rahamu line appears; re-pricing to 11 and 21 hand traps without the engine equals an engine re-solve; median cost near 1 core-minute (10^5 units is then 8.7 days on 8 cores; at 10 it is 87). | Exploit list for four hands; value by hand traps faced | Exact vacuum plus declared intervals [fixed line, sees-their-hand]; ties widen and the report says by how much. | Trees, re-priceable for count, odds, score |
| **Decision with the owner: after S3, not before.** | | | | |
| **S4, days 6-9.** Two lists he is choosing between: only the hands that differ, heaviest first. | Interval excludes zero or sits inside his margin. | One difference with its interval | That pair is a declared tie; continue. | Paired method; solved hands |
| **S5.** Widen by probability mass: dead rate for every core, then the hand table, core search by lookup, the grid, the report. | Daily: share of deal mass exact; a failed prediction traced to one named hand. | Best engine per non-engine count; slot price | Unexplained miss: back to S1 or the score. | The deliverable |

Left shallow on purpose: no vacuum ranking of lists at any stage; no route map beyond four hands until S5; the score is tested in S0 and not fitted before S4.

## 3. Why this order beats the spec's

The best alternative is section 10 as written: the vacuum across all lists, knockouts, then hand traps.

1. **It tests the riskiest question where a pass proves least.** The spec counts testing K3 "in its easiest setting" as a merit. By B4 a negated activation leaves a position the vacuum never reaches, so a vacuum pass does not size the unit of solve, which by A6 carries about 96% of the weight. The spec's decision with the owner comes before that size is known.
2. **Stage A½ cannot be done as written.** B4 refutes "computed from the stored positions of stage A": a false carry-forward in the plan of record.
3. **A5 spends the table's compute on the 4% cell,** for a ranking the spec's own guard predicts is wrong.
4. **The cheapest fatal test (K0, an hour) sits at B0,** behind days of building.

What I keep: inside each hand the vacuum comes first, because its tree is the declared tree up to the first intervention (B4).

Where my lens loses: insulation. S3 rests on first-chance timing, which B5 says cannot be re-priced; if timing is re-ruled I re-solve four hands and a vacuum-first plan loses nothing. And if every assumption holds, I spent about two days proving it.

## 4. Strongest objection

Four hands do not size a table. Cost may grow steeply with playable cards, and B6 says the declared game is where the third card matters (115 to 240), so the gate could pass on Rabbit alone with the table still out of reach. My answer: the ladder includes his three-card hand, so growth from one to three playable cards is measured before the gate, and by A8 hands with three or fewer engine cards carry 58 to 72% of deals at 14 to 17 non-engine cards. The objection wins if growth is steep: low-engine mass is then exact, richer hands are intervals, and any card whose worth lives in three-card hands (the second Gazelle) stays undecided.

## 5. What nobody has asked

**How small a difference between two lists would make the owner switch?** The spec lists a "smallest difference that matters" as a report item. It is a design input. In the record no single-card effect exceeds 1.9 points on lists worth 110 to 127, and the twelve best sit within 0.8. By A9 a 1-point list difference needs about 8-point accuracy on paired hands. His margin therefore fixes the precision the solver must reach, and with it the K3 threshold. If his margin exceeds what the record shows, an exact solver's expected output is a tie set plus the findings that already hold in every reading, and the mission reduces to the few cards the count could not see. Ask it on day 1, in his terms: games in a hundred.