# Proposal: decide contests, not hands

Premise. At his chosen non-engine count the owner chooses between lists differing in a few slots. By A9 such a difference is carried only by hands holding the changed slot (1/8 of deals) plus a Deck term at copy thresholds and draws; the rest cancels exactly. So the unit of work is a contest (list against list), and hand values are intervals narrowed only where a contest needs them.

## 1. Sub-problem map

| # | Sub-problem | In | Out | Sensitive to | Not sensitive to |
|---|---|---|---|---|---|
| 1 | Decision register | Build space, owner's count, text dominance (C1) | Contests in contention; a margin | Owner's count and margin | Score, opponent, search |
| 2 | Difference ledger | Two lists | Contexts that do not cancel, exact weights; Deck-term hands | Functional class of non-engine cards (A4) | Score, opponent, solver: pure counting (A9) |
| 3 | One-hand solvability | Three hands | Sound key, position counts, cost per solve | Key, prompt coverage, D | Score, odds |
| 4 | Declared-game solve | Hand, Deck, opponent rule | Stored tree: chance branches, end features (B1, B2) | Timing; Mind Scan in the engine (B3) | Hand-trap count and odds (B5, argued only) |
| 5 | Flip-point judgment | End boards a contest's sign turns on | Yes/no at thresholds | Owner's consistency | Boards no contest turns on |
| 6 | Copy thresholds | What each plan took from the Deck (A11) | Deck term | Draw effects (A3) | Hands whose plan never reached the copy |
| 7 | Grid re-pricing | Stored trees | "Holds everywhere" or "flips at X" | Timing (needs re-solve) | Engine, for count, odds, score |
| 8 | Closure over cores | Accumulated table | Surviving set, slot price | Non-concavity (A10) | None claimed |

## 2. Stages

**Stage 0. Register and ledger (day 1, no engine).**
- **Done:** the owner gives his non-engine count (one or two values), the smallest difference he would act on (full boards per hundred games) and a predicted sign per contest. At most twelve contests: single swaps, plus pair swaps where A10 warns of substitutes and complements. The spec's B0 recount runs here as K0 and as triage: it orders contests and values none.
- **Owner sees:** each contest with the ten hands carrying most of its weight.
- **Done when:** the ledger, fed the old hand scores, reproduces the old counter's list differences exactly.
- **Fails by:** K0 (settle inputs first); or a contest whose non-cancelling weight times the score cap is under the margin, closed as a tie with no compute.
- **Hands on:** ledgers, unchanged.

**Stage 1. Three-hand kill, both games (days 2 to 4).**
- **Done:** K2 and K3 on a brick, Rabbit alone and Zach's three-card Gazelle hand with no opponent; then the same three at once in the declared game with chance nodes.
- **Done when:** values agree across runs, worker counts and brute force on small hands; the key audit passes; his Rabbit and Swordknight end boards are in, or dominated by, the reachable set (no score needed, C1); the declared solve returns his Rahamu line; the D questions are answered.
- **Shallow:** three hands, no route map.
- **Owner sees:** his lines found or not, and measured cost turned into "contests per day at your margin".
- **Fails by:** exhaustion dead with no opponent (the mission becomes replayed lower bounds and dominance verdicts); or alive there and dead in the declared game, the finding that would have voided a vacuum table.
- **Hands on:** harness, key, cost model.

**Stage 2. One contest end to end (days 5 to 6).**
- **Done:** the second Gazelle: his own hand says 115 against 240, the count says -1.5. Contexts are solved in the declared game in order of weight times interval width; rich contexts take a lower bound from a sub-hand's plan replayed in the engine.
- **Owner sees:** what holds under every monotone score, the interval under the placeholder (labelled), and the end-board pairs the sign turns on.
- **Done when:** the interval excludes zero, sits inside the margin, or one machine-day is spent ("tied at margin M").
- **Fails by:** his prediction wrong and the deciding hands not accepted.

**Stage 3. Remaining contests, one a day.**
- Judgment is asked only at flip points ("this turns on whether board A is worth half again board B: is it?"), never as a general session.
- Each verdict is re-priced from stored trees at 11, 18 and 21 hand traps.
- The second timing is re-solved on each closed contest's heaviest contexts; a flip is reported as a flip.

**Stage 4. Closure.**
- **Done:** every core at his count valued by lookup with intervals (A10); lists proven out by bound; hands tightened by surviving lists touched times weight times width, until the surviving set stops shrinking.
- **Owner sees:** best core, tied set, slot price either side of his count.
- **Fails by:** the set stays large; reported as tied, with its size.

**Never built in this order:** a vacuum hand table over the space and its list ranking; the route map as a stage; knockouts; a 30 to 40 pair score session ahead of need; exact values for hands that cancel.

## 3. The argument

Best alternative: the spec's section 10. I keep its first move, the vacuum for the three-hand kill: the cheapest setting for the riskiest unknown. I reject its second, widening the vacuum (spec step A5).

- **A6:** the vacuum is the 4% cell and cannot see redundancy, second starters or insurance, which is what the record leaves open (Apprentice, the second Gazelle; README 2359 to 2373). Step A5 ranks lists by a quantity the spec's own guard calls "not a deck answer", repeating the first build comparison.
- **B4:** its carry-forward claim is false. A negated activation leaves a position the vacuum never reached, so knockouts cannot be "computed from the stored positions". What does carry (harness, key, the 4% cell, a prefix) Stage 1 also produces.
- **Kill order:** whether a hand can be solved against the range of holdings is fatal, and the spec first tests it at B2, after its widest stage. I test it by day 4.
- **C3:** every reversal followed an input. At a fixed count both lists hold the same number of non-engine cards, so the kept-card weight enters a contest only through what lines spend (A4), and stored trees re-price count and odds. A vacuum ranking postpones the inputs; it neutralises none.

Conceded: a route map is nearer the owner's knowledge than an interval on a difference. Stage 1 keeps the line check for that reason.

## 4. Strongest objection

B4 leaves no cheap sound upper bound, so intervals narrow only by solving. By A9 a one-point margin needs the paired contexts known to about 8 points. Against a cap near 300 that leaves under 3% of a contest's weight unsolved, and copy contests add a Deck term over the 7/8 of deals not holding the slot. Contest-first may therefore converge on the whole declared-game table in another order, and single contests certify no global optimum (A10).

Answer: the order still yields a verdict a day, "tied at margin M" is an allowed answer, and cancellation is exact whatever the bounds.

The objection wins if the owner's margin is under about a point, or he wants best-of-19-million certified and not his contests settled. Then the whole table is built and my order is only its schedule.

## 5. Nobody asked

What each build-space bound costs. One recorded reversal came from a copy the space never varied. "At least one of every Toon and Chimera card" is a ruling and stays; but one copy against none is just another contest on the ledger, so each bound the best list rests against can carry a price. The owner should see that price before trusting the list.