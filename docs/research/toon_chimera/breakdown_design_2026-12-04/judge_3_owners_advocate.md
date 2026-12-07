## 1. Scores

| | C1 first output | C2 kill order | C3 insulation | C4 carry | C5 goal | C6 check | C7 fit | C8 facts | Total |
|---|---|---|---|---|---|---|---|---|---|
| P0 | 2 | 2 | 4 | 1 | 2 | 3 | 2 | 2 | 18 |
| P1 | 5 | 4 | 5 | 5 | 4 | 4 | 3 | 4 | 34 |
| P2 | 3 | 5 | 3 | 4 | 4 | 4 | 4 | 4 | 31 |
| P3 | 4 | 5 | 3 | 4 | 4 | 5 | 3 | 4 | 32 |
| P4 | 3 | 5 | 2 | 4 | 4 | 5 | 4 | 4 | 31 |
| P5 | 3 | 4 | 3 | 4 | 4 | 3 | 3 | 4 | 28 |
| P6 | 4 | 5 | 4 | 4 | 3 | 4 | 3 | 3 | 30 |

- **P0:** its bridge (knockouts "from stored positions") is impossible (B4), and it widens the vacuum into a list ranking its own guard calls wrong.
- **P1:** says exactly what the vacuum is good for and shows him dead hands and routes by day 5; measures declared-game cost latest (days 5-8).
- **P2:** matches how a deck is really finished (slot against slot) but shows him nothing he recognises: no dead hands, no routes, only intervals.
- **P3:** best failure table; opens with 30-40 judgment pairs before he has seen anything new.
- **P4:** proves the layers compose in a week, with known-answer checks; puts the placeholder score and unruled Dominus in week one.
- **P5:** deepest on inputs, but three days of rulings and judging over retired data before new output: the pattern he already called shallow.
- **P6:** lightest on him, sharp kill order; compute sized at the retired search's speed, and it widens by swaps (A10).

## 2. Does "vacuum first, hand traps second" win?

**Yes as the order of building and of trust; no as the order of deck conclusions.**

All six designers kept the vacuum first for the instrument; none kept it for ranking lists. He was right that "everything at once" was wrong. E1 and E5 make him more right than the designers knew: one-sided play is pure reachability, and the declared game is that same solver restarted after each negation. The false parts of the spec's order (stored positions "are what a hand trap later cuts"; the vacuum list table) were the model's additions to his sentence, not his claim.

The "numerous things" the one-sided game settles for good, at full weight in every opponent cell:
1. the exact dead-hand set, hence the brick rate of all 19 million cores;
2. which cards are one-card starters and what each ends on;
3. which copies must stay in the Deck (when opening a one-of hurts);
4. what non-engine cards do inside the combo (A4);
5. text dominance (Terraforming over Bifrost);
6. the engine truths, and whether a hand exhausts at all;
7. where each hand trap can first bite on those routes.

That is the consistency half of deck building. It is blind to the half the record leaves open (second Gazelle, Apprentice, Chimera Fusion with two monsters), which lives in play-through. The vacuum ranking was already run on 2026-12-01 and one Ash voided it. If he meant "pick the list in the vacuum, then check it", he is wrong. P5 ("not a stage") and P2 overcorrect; P1 has it exactly.

## 3. Convergence and forks

**Converge (four to six of six):**
- the one-hour recount moves to day 1;
- knockouts are deleted;
- no vacuum list ranking;
- exhaustion is first tested on about three hands with no opponent;
- the D questions are answered by scripted duel early;
- trees are stored with chance branches and end features;
- lists are compared as paired differences;
- his margin is asked early.

**Forks:**
1. **Vacuum breadth before first contact.** Three hands only (P2 to P6), because the declared cost sizes the mission; or a bounded facts stage (P1), because dead hands and routes are what he can check. Call: P1's, on machine time only, with the declared size ratio measured on one hand before it.
2. **When inputs enter.** First (P5) or last (P1, P6). Call: split on P5's own line. Tree-changing rulings (timing, Dominus, horizon) come before the first declared solve, by example; re-pricing inputs come last; judgment only at flip points (P2).
3. **Unit of the goal.** Contests (P2) or a hand table with cores by lookup (P3, P5). Call: contests first. E3 makes the table doubtful and the record's top twelve sit within 0.8. P1's candidate rule guards against "best among those we tried".

## 4. Best idea unique to each

- **P1:** candidates drawn from all cores on input-free features, checked against solved signs; hand-trap windows.
- **P2:** the ledger closes a contest as a tie by counting, before any compute.
- **P3:** his margin fixes the precision needed; expect a tie set plus a few decided slots.
- **P4:** the declared-to-vacuum size ratio; a hand whose answer the card text already gives.
- **P5:** inputs that change the tree against inputs that re-price it; prune only score-free.
- **P6:** accuracy per branch by weight, so a K3 failure costs one cell, not the mission.

## 5. Unsound or contradicted

- **P0:** stage A-half (B4); the vacuum "best engine per count" is the 4% cell and needs a score (A6).
- **P6:** "1,150 hands a day" is the retired sampler's speed (E3). "Non-dominated boards, no score" fails E4 (P2 also). "25 points of slack" understates: the deep one-sided tail recurs after every absent or played-through hand trap (B2, E5).
- **P1:** two days for hands "in deal-weight order" is unsized against E3. Its "two live sub-hands" feature is already contradicted in the record (both needing the Normal Summon); it does test it.
- **P2:** asks his non-engine count on day 1, before the slot price he is meant to choose from.
- **P3, P4:** Rabbit inside one or four core-hours is unlikely under E3; both define the fallback.

## 6. Recommended order: P1's spine, amended

| Stage | Done | Test | Left shallow | He sees |
|---|---|---|---|---|
| 0, day 1 | Predictions, margin; recount; D probes; contest ledger | K0; engine agrees with text; ledger reproduces old differences | No new hand scored | Seven card facts; holds/flips; heaviest hands per contest |
| 1, days 2-4 | One-sided solver from any start position (E5): brick, small hand, Rabbit, his three-card hand. Then Rabbit against the eight ruled kinds, size only | Merged equals unmerged; Terraforming hand never below Bifrost hand; his lines unaided; K3; the ratio | Four hands, no values | End boards, his lines |
| 2, days 4-5, overnight | Dead set by witness or exhaustion (P6); routes; thresholds; windows; candidate cores | His five dead hands; A6 and A7 as predictions | One labelled list table; time-boxed | Dead-hand list, route map |
| 3, days 5-7 | Tree rulings by example; his two hands, declared | Fixed line ≤ plan ≤ sees-their-hand; Rahamu line; re-price equals re-solve | Two hands | What each hand trap leaves. **Decision** |
| 4, days 7-9 | Second Gazelle contest | Interval excludes zero or sits inside margin | Hands that cancel | Sign, deciding hands |
| 5 | Other contests, one a day; second timing | Same | Judgment at flip points only | A verdict daily |
| 6 | Candidate cores by lookup; slot price | Feature signs predict solved signs | 40 cards only | Best engine per count, ties |

## 7. Strongest objection

Stage 2 is a stall he will enjoy: apart from the dead rate, its facts price 4% of games, and under E3 the routes may be witnesses, not exhaustions. I switch to P4's slice if stage 1 puts Rabbit near 10^9 positions or the ratio is large. I switch to P2 as it stands if he says only two or three slots are open.