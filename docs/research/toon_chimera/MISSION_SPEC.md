# Mission spec: deterministic deck optimisation

**Version:** v1.4, 2026-12-04. v0 was reviewed the same day by seven independent
reviewers (section 15). Six judged v0 undeliverable as written and one judged it
buildable only with additions. v1 applied their changes where no ruling of Zach's was
touched and put the rest to him; he accepted items 1 to 6 of section 14. v1.1 staged
the steps on his lean: the vacuum first, hand traps second. v1.2 replaces section 10
with the order designed and judged in [BREAKDOWN_DESIGN.md](BREAKDOWN_DESIGN.md), which
he accepted. Only section 10 and section 13 changed in v1.2; the corrections that
design proposes to sections 5, 7 and 9 (its section 8) are not applied and not ruled.
v1.3, the same day, added section 17 on his requirement that the pipeline account for
unknowns as kinds and not one question at a time, as a first draft. v1.4 replaces that
draft with the section designed and judged in [UNKNOWNS_DESIGN.md](UNKNOWNS_DESIGN.md).
Only section 17 and this header changed in v1.4. Section 17 is proposed, not ruled. It
adds to the tests of section 10's stages and does not change their order; v1.3's
sentence making section 17 "the later word" over stage 1 is withdrawn. The corrections
it implies for sections 4, 5, 8, 14 and 16 (UNKNOWNS_DESIGN.md section 7) are not
applied.

**Supersedes as plan of record:** the bottom-up approach of 2026-12-01 to 2026-12-04 in
[README.md](README.md). The README stays as the record of what was measured and ruled.

Marks:

- **[R]** ruled by Zach on 2026-12-04, his words in section 13.
- **[L]** Zach's lean: said with "probably" or as a passing remark. Not a firm ruling.
- **[C]** carried: ruled by Zach earlier, recorded in the README section named.
- **[P]** proposed by the model or adopted from review. Not ruled.

## 1. Mission

**As Zach stated it [R]:** build the best deck possible; discover it deterministically.

**What the review says can honestly be claimed [P]:** going first, at the end of our
first turn, against a declared set of opponent inputs:

1. the card-count conclusions that hold across every declared input, and those that
   flip, with the input at which each flips;
2. for each number of non-engine cards, the best engine and what that slot costs it;
3. each value with a proven interval, and lists closer than a stated margin reported
   as tied.

The gap between the two statements is the main matter for Zach to rule (section 14).

The tool is built with no deck knowledge in its code. [R: "build it like a tool"; he
also said "I want this for just one deck", so a second deck is not a deliverable.]

## 2. Why the last approach failed (corrected by review)

v0 led with search noise. All seven reviewers rejected that as the main cause.

1. **Every reversal followed a changed input, not noise.** The weight of a kept card
   (below 15 to 20, at 25, at 35 to 50 give different winners); the opponent's
   hand-trap count (17, 11 and 6 give different winners); the opponent's timing
   (worst moment against first chance moved the imported list from about rank 50 to
   about rank 674); a copy the build space never varied (the second Gazelle).
2. **No expectation was written down before a run.** Zach's real acceptance test was
   at the level of the list ("decks tend to have 18-25 engine cards") and arrived
   after the output.
3. **Rulings were short, and the model's interpretation of each was built for hours
   before he saw it** ("at the best moment" was built as an opponent who sees our hand).
4. Search noise, and valuing a three-card hand as its best two, limited precision at
   margins of a point. They are real and secondary.

An exact solver cures item 4 only. Items 1 to 3 are addressed by sections 4, 9 and 10.

## 3. Terms

- **List:** a main-deck decklist inside the build space.
- **Holding:** the hand traps in the opponent's opening five.
- **Unit of solve:** our hand, with the Deck behind it, against the opponent's whole
  range of holdings. Never one hand against one visible holding; that is an upper
  bound and is labelled as one. [P, review]
- **Plan:** our choices as a function of what we have seen, including a hand trap
  *not* being used. A single fixed line is a lower bound on a plan. [P, review]
- **Position:** everything that can affect any later prompt or the score: every card's
  zone, sequence, position, status and counters for both players; Deck and Extra Deck
  as multisets; turn-scoped engine state (count limits, flags, temporary effects,
  activity counters); the open Chain; the holdings still consistent with what we have
  seen. Two positions merge only under a key that has passed the audit in step 3.
  [P, review]
- **Route:** a report-only grouping of best lines. A route never produces a number
  except by being replayed in the engine on the target list. [P, review]
- **End position:** ours at the end of our first turn, plus what the opponent spent,
  kept and drew.

## 4. The declared game

| Item | Setting | Mark |
|---|---|---|
| Turn | We go first. The game stops at the end of our first turn. | [R] |
| Opponent's deck | 40 cards: the format's top non-engine cards, the rest blank. Their engine is not modelled. | [R] |
| Opponent's cards | Eleven kinds: the eight of 2026-12-03 (Ash Blossom, Effect Veiler, Infinite Impermanence, Ghost Ogre, Droll & Lock Bird, Nibiru, Fuwalos, Skull Meister) plus Dominus Purge, Dominus Spark and Dominus Impulse. | [R] |
| Opponent's odds | 18 of the 40 are hand traps, "just to figure out the statistics". Every kind is equally likely to be drawn except Droll, at a third of the others. Model's reading, unconfirmed: the number held follows 18 in 40 over five cards, and each held card's kind is drawn at those weights. | [R]; reading [P] |
| How the opponent plays | Each hand trap at its first good chance, card by card (README "The first-chance opponent, built"). The three Dominus cards have no rule yet. The opponent does not see our hand. | [C] |
| How we play | The plan with the highest expected value over what the opponent may hold. Zach's "safer lines ... without minimal loss in ceiling" is taken to mean this; the Rahamu line is its check. | [C]; reading [P] |
| Build space | 40 to 60 cards, as near 40 as possible. Three Toon World, at least one of every Toon and Chimera card, three Fuwalos, three Ash Blossom, one Droll. No outside card. Extra Deck fixed. (`config/toon_chimera_build_space.json`.) | [C] |
| Score | Fitted to Zach's judgment of end positions (section 6). | [L] |

**Card facts for the Dominus cards** (from `cards.cdb`, 2026-12-04): Purge and Impulse
can be activated from the hand only if we control a card; Purge negates an effect that
adds a card from Deck to hand, Impulse one that Special Summons. Spark can be activated
from the hand only in a turn in which we activated a monster effect in the hand or
Graveyard, and banishes one monster we control. Each restricts its user's monsters for
the rest of the Duel, a cost that falls outside the declared game.

**The input grid [P, review].** Every reported conclusion is computed across a declared
grid and marked "holds everywhere" or "flips at X". Proposed grid: the opponent's
hand-trap count (about 11, 18, 21); the opponent's timing (first chance; holds for the
choke point, knowing our list but not our hand); each unconfirmed habit reading (Ash
alone; Ghost Ogre "sometimes the first thing they see"); the exchange rate between
board and a kept card, over the range Zach's answers allow.

## 5. What the tool reports [P, rebuilt by review]

v0 proposed a five-measure Pareto frontier. Review: the measures overlap (ceiling is
the 4% of games with no hand trap, already inside resilience; kept cards are already in
the score), a five-measure frontier over a thousand lists holds hundreds, and the
README records the same failure on 2026-12-02 ("with five measures, the unbeaten set
only grows"). Zach's point stands that lists trade strengths [L]; it is kept as below.

1. **Robust findings first:** statements about a card's count that hold in every cell
   of the input grid (two candidates already: Bifrost and Terraforming each cost a
   slot; a second Chimera Fusion is level).
2. **Best engine at each non-engine count,** with its value and the price of the next
   non-engine slot. The count itself is Zach's choice (section 14, item 2).
3. **Ties.** A smallest difference that matters is declared; lists inside it are
   reported as tied, with the number of lists not decided.
4. **Readouts of the one plan per hand, not separate objectives:** share of games
   below a board Zach names as "playable"; share at or above one he names as "full";
   expected value by hand traps faced (0, 1, 2, 3 or more); the tenth percentile.
5. **Exploit list:** hands where the plan against the opponent's rule differs from
   the plan with no opponent, for Zach to mark as real play or as gaming the rule.
6. **Three values per list** where they differ: fixed line (lower), plan (the value),
   sees-their-hand (upper).

One objective drives play: expected fitted score over holdings. The solver stores the
features of end positions, not scores, so a refitted score or a re-weighted opponent
is recomputed without the engine.

## 6. The score [L; method rebuilt by review]

Five reviewers independently: "which of two is better" gives an order, and a list's
value is an average over deals, which needs sizes. Any reshaping that keeps the order
keeps every answer Zach gave and can still reorder lists that sit a point apart.

- **Target:** Zach's judged chance of winning from the end position, against an
  opponent he names.
- **Order from pairs; sizes from anchors:** about twenty reference positions rated
  "of ten games from here, how many do I win", and choices between a sure board and a
  gamble (board A every game, or board B half the games and nothing the other half).
- **Protocol:** "equal" and "depends on the matchup" are allowed answers; 15 to 20%
  of pairs repeated blind with sides swapped; pairs chosen to differ in one thing;
  the fitted score never scores more of a good thing lower.
- **Validation:** agreement reported by how far apart the pair is, against the
  placeholder score as baseline and his own repeat agreement as ceiling.
- **Frozen versions.** A score version is fixed before a run and named in its results.
- **Stopping rule:** done when two successive rounds of the solver's top positions are
  accepted and the reported set does not change. Without one, "refit until he likes
  the answer" returns his own prior.
- **Uncertainty carried through:** the report gives what holds under every score
  consistent with his answers, not under one fitted point.

Hazard: an exact solver exploits every flaw in a score. The weak search did so twice.

## 7. What has to be true

| # | Requirement | Have | Missing |
|---|---|---|---|
| R1 | Every list in the declared set has a value with a proven interval, or is proven out by bound | Build space; a counter that values 1,000 lists in minutes from hand values | A table of values over every (hand, class of Deck behind it); Deck classes derived from what each solve took from the Deck, never assumed |
| R2 | A list's value is every hand's value at exact odds | Exact odds of opening hands | Whole five-card hands; draws and shuffles as exact chance, not one seeded order |
| R3 | Each unit of solve has an exact or bounded value | The engine plays the rules | Snapshots; a sound position key; the full prompt set; the plan under hidden holdings |
| R4 | The value is in terms Zach accepts, with sizes | His judgment, to be asked | Section 6 |
| R5 | The result can be trusted | His lines replay exactly in tests | His predictions before a run; brute-force agreement on small cases; key audit |

**Size of the job** (two reviewers computed the first two independently and agree):

- Lists: about 5.5×10^11 at 40 to 60 cards; 3.06×10^9 at exactly 40.
- Distinct opening hands in the space: 214,455; 36,164 with non-engine cards pooled
  (README line 503).
- Holdings: about 810 to 844 with the eight kinds; more with eleven.
- Units to solve over the space: 10^5 to 10^6 (reviewer's estimate).
- At today's inexact speed (5.2 to 5.4 core-minutes a hand): one list about 5 days on
  8 cores; the space 1 to 10 core-years (reviewer's estimate).

So "every list in 40 to 60 valued" is not buildable as v0 wrote it. Proposed: 40 cards
first; a declared candidate set plus one-swap neighbours; larger sizes proven out by
bound; lists compared by exact differences over only the hands that differ.

## 8. Principles

1. **Deterministic** means repeatable. It does not mean certain: the result is
   conditional on the opponent inputs, the score and the limits, and says so. [R for
   deterministic; P for the rest]
2. **Exact over the full prompt set, or bounded.** A lower bound is a line replayed in
   the engine; an upper bound is a relaxation. A solve that met a prompt it could not
   answer reports a bound, not a value. [P]
3. **Lines converge onto few routes.** Zach's claim, to be tested in step 3, not
   assumed. [L]
4. **No deck knowledge in the code;** the deck, opponent and score are inputs. Test:
   no card ID in solver code. [R]
5. **Known lines are checks, not guides.** [R]
6. **Zach's expectations are written before a run** (section 10), and no more than a
   day passes between outputs he sees. [P]
7. **No card fact from memory** (repo `CLAUDE.md`). [C]

## 9. Kill criteria [P, review]

v0 had none; its checks could not fail.

- **K0, stable core:** if no card-count conclusion survives the input grid on the
  existing data (step 0), the question depends on the inputs alone and the inputs are
  settled before anything is built.
- **K1, size on paper:** hands × holdings × Deck classes, before code.
- **K2, key audit:** every pair of positions a candidate key merges must have
  identical subtrees. One counter-example and that key is dead.
- **K3, exhaustion:** three hands with no opponent (a brick, Rabbit alone, Zach's
  three-card Gazelle hand). Thresholds proposed by reviewers, for Zach to set: more
  than 10^7 positions or more than 1 core-hour for Rabbit alone means exhausting a
  hand is dead on this machine, and the mission becomes bounds.
- **K4, his consistency:** 30 pairs with 10 repeated. Below 85% self-agreement, no
  single score; readouts only.
- A decision with Zach after K0 to K4, before the solver is built.

## 10. Steps

**The order below is ruled [R]:** Zach, 2026-12-04, "yes replace section 10 with this
order". It replaces the v1.1 staging (vacuum, knockouts, hand traps). How it was
reached, the scores and the three forks are in
[BREAKDOWN_DESIGN.md](BREAKDOWN_DESIGN.md); every analyst, designer and judge report is
in [breakdown_design_2026-12-04/](breakdown_design_2026-12-04/). The "done when" tests
and the thresholds inside them are proposed [P], not ruled.

**What became of the vacuum-first lean.** It is kept as the order of building and
checking: the solver is proven with no opponent first, on a few hands, and the
no-opponent facts (dead hands, starters, copies that must stay in the Deck, routes) are
produced and shown. It is dropped as an order of conclusions about lists: no
no-opponent table over every hand and no ranking of lists from one. Two parts of the
v1.1 staging are deleted. Stage A½ (knockouts) cannot be computed from stored
positions, because a negated activation leaves a position no opponent-free line
reaches. Step A5's list ranking is the "they hold no hand trap" case, about 4% of
games.

References in other sections: "step 0" is stage 0 here; the key audit of "step 3" is
in stages 1 and 2.

| # | Stage | Done when | Left shallow on purpose | Zach sees |
|---|---|---|---|---|
| 0 | **Day 1, no engine.** His predictions and his margin. The 1,138 saved lists recounted across the input grid. A ledger of exactly which deals differ between two lists he names. | The ledger reproduces the old counter's differences exactly. Fails if no conclusion holds in every cell (K0): then the inputs are the whole question. | No number from the old data is reused. | What holds and what flips, beside his predictions |
| 1 | **Engine truths and the rulings that change the tree.** The open card behaviours as scripted duels (Mind Scan's reveal, Toon World's reset, Rahamu's summon, the End Phase). Timing variants and Dominus rules, each asked as two boards. A full state digest. | Every row of "text says / engine does" agrees or is ruled. Positions with equal digests offer identical prompts. | No solver. No shortcut key. | A table about his own cards |
| 2 | **No-opponent census, four hands:** a brick, a small hand, Rabbit alone, his three-card Gazelle hand. Positions by depth, capped. | Merged result equals the unmerged one on the small hands (K2); same on any worker count; his two lines' end boards are in the reachable set, unaided. | Four hands. No score, no routes, no lists. | End boards; his lines found or not |
| 3 | **Hand-trap census, same hands.** The solver restarted from every negated position. | The no-hand-trap case equals stage 2; fixed line ≤ plan ≤ sees-their-hand; re-pricing to 11 and 21 hand traps equals a fresh solve; his Rahamu line appears unaided; the size against stage 2 is recorded. | The eight kinds with recorded rules, plus whatever stage 1 ruled. | What each hand trap leaves from his own hands. **Then the decision with Zach: exact, bounds, or contests only.** |
| 4 | **Judgment session** on real boards from stage 3, most of them after a hand trap. Wins-of-ten anchors, blind repeats. | He agrees with himself 85% of the time (K4); the open decisions are the same under two scores his answers allow. | No single fitted score. | The stage 0 table again, under his own answers |
| 5 | **Contests, one a day.** His two lists first; the differing hands, heaviest first. | The interval excludes zero, or sits inside his margin, or a machine-day is spent: then it is a tie. | Every hand that cancels. | A verdict or a tie, for each input cell |
| 6 | **Widen.** Candidate cores chosen from all 19 million by input-free features, checked against the signs stage 5 solved. The price of each non-engine slot. | The features predicted the solved signs. If not, the claim is worded "best among the lists named". | 40 cards only. | Best engine at each count; he picks the count |

**Stage 0, 2026-12-06:** the recount and the ledger are built and run; the result is
[STAGE0.md](STAGE0.md). His predictions were asked for before it was shown and are not
in yet. K0 does not fail, by one finding: 2 of 55 decisions hold in every cell, 37 with
his ruled inputs held to his rulings.

**In the background from stage 2,** machine time only: the dead-hand set and every
core's dead rate; the route map as far as the measured size allows. Shown to Zach as
they arrive. They never hold up stage 3. If Rabbit alone exhausts under 10^6 positions,
these are cheap and are finished before stage 3.

**A cap hit in stage 2 does not end the exact mission [P].** The no-opponent case of
that hand becomes an interval (a replayed line below, a ceiling above) at about 4%
weight, and stage 3 still runs. K3 is read as an error budget: branch weight times
interval width, summed, against his margin. On paper Rabbit alone is 10^7 to 10^9
positions (an estimate), so the cap is expected to be tested.

**Two rules for the solver that the order depends on [P].** It never cuts a branch by
score, so that the score, the opponent's count and the odds can be re-priced from a
stored tree without the engine; the opponent's timing, the Dominus rules and the
turn's end cannot, which is why stage 1 rules them first. And it accepts any starting
position, with a key that carries negation flags and the opponent's Graveyard, so that
the same solver serves after a hand trap.

**What to expect [P].** The likeliest honest result is a few slots decided, a set of
lists tied inside his margin, and a map of what flips with which input. If stages 2 and
3 both outgrow the machine under every sound key, the work becomes contests decided on
replayed lines only.

**Found in the existing code by review, to be fixed in stages 1 and 2** (reviewer-reported
with file and line; the first is confirmed by the model, the rest not yet):

- The position signature is sets of card codes per zone, so two copies equal one
  (`engine/state.py` lines 93 to 111; confirmed).
- The enumerator narrows choices silently: first copy only, one zone of each kind,
  Attack Position always, our own Quick Effect windows declined, declaration prompts
  dropped (`enumeration/handlers.py`, `combo_enumeration.py`).
- The opponent built by `duel_factory.py` is 40 fillers with hand traps added on top,
  not the declared deck, so a drawing hand trap always draws blanks.
- The Deck is shuffled by a fixed seed: repeatable, but one arbitrary order.
- Hash keys use Python's per-process string hash and differ between processes.
- The engine's API has no copy or state query; a state digest needs a small patch to
  the engine's source.

## 11. Carried over and retired [P]

- **Carried:** the engine binding; card behaviour tests; exact counting of opening
  hands; the first-chance rules as a config file; Zach's lines as tests; saved end
  positions as material for step 2; the saved hand scores for step 0.
- **Retired as a source of numbers:** the learning search; waypoints as guidance; the
  hand "kinds" file; the first-guess board weights and 25 for a kept card;
  `BoardSignature` and the Zobrist module as a merge key; the `deck_copies` assumption.

## 12. Declared limits

The answer is about going first, to the end of our first turn, against the declared
opponent inputs, by a score fitted to Zach's judgment. [R for the first three]

- The opponent's turn is not played. It enters only through Zach's judgment of end
  positions, which is why that judgment has to name an opponent. [P, review]
- The tool can price a non-engine slot. It cannot say how many to run, or which,
  because their worth is on turns it does not play. [P, review; section 14 item 2]
- Nothing on: going second; matchups; the Side Deck and later games; the Extra Deck;
  an opponent outside the declared set.

## 13. Zach's words, 2026-12-04, verbatim

- "My goal is to build the best deck possible. I think we are still thinking too small
  scale, we have to remember this is a deterministic pipeline, there is no uncertainty
  here, similar to a poker program we can model all possibilities exactly, so I want to
  deterministically discover the best deck."
- "I think we need to start with our end goal and work backwords, what are all of the
  things that need t ocome into place for that end goal to be met, then we can seperate
  our todos into a series of discrete steps"
- "For the stopping point it will be the end of our first turn, for now we are only
  assuming we are going first, I don't want to overcomplicate something that is already
  highly complicated. For the opponents deck I just want it to be nonengine vs engine. I
  just want us to test against an opponents deck that has the top nonengine in the
  format since there are too many decks we could potentially go against"
- "it'd probably make more sense for you to give me numerous end boards we
  deterministically generate and I'll tell you which ones are better than the other and
  pick my brain and then we can apply the math to it the other way around"
- "we have to think in terms of lines, most lines converge onto relaltively few routes,
  so the space is much smaller than it may appear at first. While I wnat this for just
  one deck we should build it like a tool, as that will force us to be more rigorous and
  avoid overfitting"
- "yes my lines should be checks not guides"
- "Each list is going to have pros and cons we'll probably need a pareto frontier to
  determine."
- "yes keep the eight hand traps as is, although we'll also add dominus purge, spark,
  and impulse to the list"
- "18 is just to figure out the statistics, we'll assume all of the hand traps have an
  equal chance of being drawn minus droll which shows up at 33% as often as the rest"

- On the six recommendations of section 14, items 1 to 6: "Yes looks good, although
  should we perhaps change the order? Would it make more sense to first figure out the
  deck building in a vacuum without the opponent, then bring in the hand trap concern
  secondarily? I think trying to tackle everything at once may not be the best way to
  do this, since there are numerous things we will "solve" by only considering a one
  side game what do you think"

Later the same day, in the session that designed the order of section 10:

- Asked when Mind Scan is face-up in his lines and which name he calls: "What do you
  mean when is it live, and I call whatever I don't want to interact with, if they have
  a handtrap that would stop me for example I'd stop it". The second half of the
  question (whether he sequences to have it face-up early) was put again and is not
  answered.
- On whether the designed order replaces section 10: "yes replace section 10 with this
  order"
- On five further questions put to him one at a time (his margin; the two lists for the
  first contest; Mind Scan sequencing; Rahamu's End Phase; engine patching and the
  Dominus rules): "I'm highly concerned on points 2-5, this all still feels far to
  small scale, there will be numerous other types of things like these that show up and
  our pipeline should account for all of those, lets handoff andm ake sure that our
  spec has the appropriate spec to consider items like these and other unknowns"
  (section 17).

Earlier, bearing on this spec: 2026-12-02, "I don't want to run the full investigation
until we sign off since there are way too many variables to do things the full
exhaustive way" (README lines 873 to 875).

## 14. Where review contradicted a ruling or a lean

**Items 1 to 6: accepted by Zach, 2026-12-04** ("Yes looks good", quoted in section
13). The recommendation in each is now [R]. **Items 7 and 8 are still open.** Each
item gives the reviewers' position and the recommendation.

1. **"No uncertainty."** True of the computation, not of the inputs. All seven: the
   answer moved with the inputs every time, and exactness does not touch that.
   Recommended: accept section 1's narrower claim and the input grid.
2. **The number of non-engine cards.** Four reviewers: a going-first, one-turn tool
   returns whatever exchange rate it is given. Recommended: the tool reports the best
   engine at each count and Zach chooses the count.
3. **One habit for the opponent.** Six reviewers: a fixed rule lets an exact solver
   read the opponent's hand from what they did not do, and tune the list to bait a
   strawman. Recommended: at least two timings and two or three counts, run as a grid.
4. **A score from comparisons alone.** Five reviewers: it needs sizes. Recommended:
   section 6, which asks Zach for "wins out of ten" and gamble choices as well.
5. **"Exact", "all possibilities".** Not measured to be possible on this machine; the
   poker programs he cites are bounded approximations. Recommended: intervals and
   ties are acceptable output; K3 decides.
6. **The whole 40 to 60 space.** Recommended: 40 cards and a candidate set first.
7. **Patching the game engine's source** for snapshots and a state digest: allowed?
8. **The three Dominus cards:** a first-good-chance rule for each.

## 15. Review record, 2026-12-04

Seven reviewers, each given the v0 spec and the README, read-only, told to attack.

| Reviewer | Verdict on v0 | Main objection |
|---|---|---|
| Statistician | No | Order is not size; the validation loop is circular; the frontier is too large |
| Computer engineer | Yes, if | Position key unsound; chance uncontrolled; choices silently narrowed; the full list space not buildable |
| Solver builder (with web search) | No | Wrong diagnosis; no sound position identity; engine cannot copy; hidden-information solve undefined |
| Professional poker player | No | A fixed opponent rule is the largest term and destroys the hidden information |
| Pro Yu-Gi-Oh skeptic | No as worded; yes if narrowed | The non-engine count is the owner's input returned as output |
| Operations researcher | No | List value undefined on an ordinal score; job unsized; no indifference threshold |
| Red-team reviewer | No | Section 2 flattered the plan; no kill criteria; rulings over-marked; all value deferred |

Prior art reported by the solver builder (web, not re-verified by the model): the limit
hold'em result is a bounded approximation after about 900 core-years; no exhaustive
combo or deck solver was found for Yu-Gi-Oh or Magic, only simulators with scripted
pilots and odds calculators; the one ygopro-core agent found is a learned policy.

Tests two or more reviewers proposed independently: step 0 (four of seven) and the key
audit of step 3 (three of seven).

What a skeptic said would change their mind: recovering a settled past deck's engine
ratios blind; conclusions that survive every grid cell; 50 logged going-first games
matching the predicted brick and play-through rates.

## 16. Open technical questions [P]

1. How cards the opponent draws (Fuwalos) are scored; the 2026-12-02 ruling of "50% a
   draw" conflicts with exact odds from their 40 cards.
2. Whether a Deck difference between two lists can change a hand's value: the set of
   Deck cards any prompt in the solve referenced.
3. Cycle detection, so that a turn is shown to be finite.
4. Going-second proxies by counting alone (interaction opened; hands with a starter
   and an interaction), as a guard on lists that reach the report only through their
   non-engine count.

## 17. Unknowns: how the pipeline handles them

**The requirement [R].** Zach, 2026-12-04, on being handed five one-off questions (which
two lists to compare first; whether he sequences for Mind Scan; whether Rahamu's End
Phase redraw is inside the turn; patching the engine; a rule for each Dominus card):
"I'm highly concerned on points 2-5, this all still feels far to small scale, there
will be numerous other types of things like these that show up and our pipeline should
account for all of those". So questions of these kinds are not put to him one at a
time. The pipeline has a standing way to absorb each kind, and whatever it has not met
yet.

**Status [P]: designed and judged, not ruled, nothing built.** Reached the same day by
the method of section 10: four independent analysts, six independent designers, three
independent judges on eight criteria fixed before any of them reported. The record is
in [UNKNOWNS_DESIGN.md](UNKNOWNS_DESIGN.md) and
[unknowns_design_2026-12-04/](unknowns_design_2026-12-04/). The v1.3 first draft of
this section scored 41 of 120 against 90 to 99 for the six proposals. No judge adopted
any proposal whole; all three recommended a combination with the same core, and this
is it. The forks, and how the model called each, are in UNKNOWNS_DESIGN.md section 4.

### 17.1 The design in one paragraph

An unknown is anything a reported conclusion rests on that has no **warrant**. There
are three warrants: a test that can fail; a computation over stored results; a ruling
of Zach's that has been shown back to him as a case from his own deck. A default, the
model's choice, the model's reading of his words, and his silence are not warrants. So
an unknown does not have to be noticed to exist: it is found by walking back from a
conclusion to what it rests on. Unknowns are sorted by what has to be done to them,
not by what they are about. Nothing unknown is ever counted in our favour: it widens
the answer. Zach is shown things, not asked things; a question reaches him only when a
verdict turns on something only he can settle, and then as boards or lists from his
own deck.

**What became of the first draft.** Kept: the pipeline never waits on an unknown; a
default is a rule over a kind, never a ruling on one card; test before escalating;
one register. Dropped: the eight subject classes as the way to sort (23 of the 60
unknowns in the record fit none of them, and six of the classes each split across
different handling); "two extremes bound every reading"; closing an unknown because
four hands showed no change; and five of its defaults, each of which the record
contradicts (the engine as sole authority on card behaviour; no bracket for our play;
"the model decides and records why" for the tool; the End Phase settled by a default;
the Dominus default, which is the rule Zach corrected for two cards on 2026-12-03).

### 17.2 Two questions and six paths

Two questions, each with a definite answer for any unknown, decide its handling:

1. Can something the pipeline can run settle it? Yes; yes, but beyond the budget; no.
2. Against what a solve stores, do its readings change the tree, only re-price it, or
   change nothing that can be computed?

| Path | When | What is done | Zach |
|---|---|---|---|
| **Surface** | Nothing has an entry for it yet: a silent choice in the tool, a constant in code, a guess | An entry, with an author and the value in force. Every result resting on it is labelled | — |
| **Settle** | The pipeline can run it | Run once. The test is the warrant | Never |
| **Bound** | It could be settled, but not within budget. Every approximation is here | A proven interval, or it enters no verdict. An error measured on sample hands is not a bound | Never |
| **Sweep** | Nothing inside settles it, and it only re-prices | Every reading priced, jointly with every other sweep. Reported as the points where a verdict flips | Shown. Asked only at a flip that is his to call |
| **Branch** | Nothing inside settles it, and it changes the tree | A closed list of named readings, each solved. The result is "a flip was found" or "no flip on X% of the weight", never "it does not matter" | Each reading shown before it is solved. Asked if the verdicts differ |
| **Declare** | No reading changes anything computable: the opponent's turn, real opponents, whether his judgment tracks real wins | A condition printed on the claim, with the outside evidence that would move it. Never an axis of the grid | The wording, once |

**Whose is it.** Three tests, in order, that need no knowledge of Zach:

1. Card text, the engine, or stored results can tell the readings apart: it is the
   pipeline's. Never asked.
2. It is how we play, or which things are compared and in what order: it is derived,
   by the solver or by a rule. His habit, or a list he names, is a check shown beside
   the result.
3. The declared game, the score, the build space and the wording of the claim are the
   same under every reading: it is the tool's. The model decides, and attaches a test
   or a bound.

Whatever fails all three is his. Subject is kept only as a tag on the entry.

**What a solve stores.** Sweep or Branch is not a property of the unknown alone; it
depends on what was stored (section 10's "two rules for the solver"). So each solve
also keeps: the end position both before and after the End Phase; all eleven opposing
kinds in every holding (removing a kind is then re-pricing); every window in which the
engine offered a held card; why every line ended; for every kind of prompt, the
options offered against the options explored, and which player it was addressed to; a
fingerprint of the engine, scripts, database, config and the entries in force. Whether
to go further and explore "use or hold" at every window, which would turn the
opponent's timing from a Branch into a Sweep so that a ruling selects a result instead
of voiding one, is measured on stage 3's four hands. It is not assumed either way.

### 17.3 Whether an unknown matters

- **The test.** Every conclusion is a set of differences between two lists. Each
  reading gives an interval for the difference and one of four verdicts: first ahead,
  second ahead, tied inside the margin, undecided. An unknown matters when two of its
  readings give different verdicts.
- **Sweeps are tested together, all at once.** The plan is chosen again at every
  reading, so a difference can change sign between two ends that agree, and two
  unknowns can flip a verdict together that neither flips alone (the kept-card weight
  and the opponent's count already did). Flip points are enumerated from the stored
  tree. No engine. The cost is unmeasured; stage 2 measures it.
- **Branches cost a solve per reading** on the hands they touch, heaviest first, and
  are crossed with another Branch wherever both touch the same hand. A sample can show
  a flip. It can never show there is none.
- **An unknown is width, not a guess.** A hand whose solve met a prompt answered by
  default, a line that died, or an effect no check covers, carries an interval. It is
  never scored as our best case, which the present tool does in three places, and
  never as our worst either: a pessimistic point favours whichever list touches the
  unknown less.
- **Closing without a run** is allowed when the weight of the hands an unknown can
  touch, times the score range, is smaller than the gap; and all such closures are
  summed against the gap, not judged one at a time. Expect this to close little
  before stage 3.
- **A bracket says what kind it is:** a bound (by proof or exact search), a sweep
  (every flip point), or a sample (which says nothing between its readings).
- **Two columns, always.** Every conclusion is printed twice: "holds across everything
  open", and "at the readings in force", labelled conditional. When there are more
  open unknowns than the machine can test, nothing is frozen out of the first column:
  the untested ones stay in it as width, and it may read "undecided".
- **Before his margin is known:** for each conclusion, the smallest and largest
  difference across the readings, and whether the sign holds. If it holds, the list
  is ahead for any margin below the smallest, it is a tie for any margin at or above
  the largest, and between the two the verdict depends on the unknown. If the sign
  changes, the verdict depends on the unknown for every margin below the largest. **Before the score is fitted (stage 4):**
  only sign changes and the ratio of swing to gap, labelled as placeholder points.
  **Before stage 5** no tree exists beyond four hands, so an unknown that changes the
  tree is printed "no verdict possible yet".

### 17.4 What reaches Zach

**Shown, with no reply needed.** One generated page, which is the daily output of
principle 6 and not an addition to it:

- The forms that drew his corrections in the record: a list as card counts; one
  card's rate; what each hand trap leaves; his own line beside the tool's number; a
  value followed through to the deck it implies.
- **A reading card, after any ruling.** His words verbatim; the rule built from them;
  one rival reading his words also allow; each played out on one of his own hands.
  Where a reading changes the tree, the solver refuses the solve until the card has
  been rendered (pilot hands excepted). It waits on the rendering, which takes
  minutes, and not on his answer. Unanswered, work proceeds on the reading that adds
  least to his words, the rival is solved on the census hands, and the status is
  "shown, unanswered", which is not a warrant. Where his words give a size ("closer
  to equal", "roughly 18"), the reading is a range and is swept.
- One line per conclusion: its weakest warrant.

**Asked, at most three in a day,** ranked by the weight of what flips:

- A Sweep or Branch that is his, whose readings give different verdicts: as two
  boards or two lists from his deck, with the verdict under each.
- The board judgments of stage 4.
- The decisions section 10 names; a kill criterion firing; two of his rulings in
  conflict; a run longer than a machine-day.

Anything unanswered after three pages becomes a standing split in the report and is
not asked again.

**Never:** what card text, the engine or a computation settles; how we play; which
lists or hands go first (chosen by rule, printed as card counts, and any list he names
is added); engineering that changes no output; his margin in the abstract; any
question without a rendered example.

**The record of a ruling:** one file. His words verbatim; the date; what was on screen;
the reading built and its rival; a status (shown, confirmed in his words, corrected,
overtaken); a "for now" mark, which keeps the entry open; the stage at which its
example is shown to him again. The handoffs' list of decisions owed is generated from
the register and is no longer kept by hand.

### 17.5 Catching what nobody listed

| Detector | Fires when | Cannot see |
|---|---|---|
| Prompt ledger, over all 21 kinds of prompt | Fewer options explored than offered; a prompt meant for the opponent answered by our policy; a kind not in the table | An option the engine never offers |
| End reasons, saved with every result | A line ends other than by the turn ending; a cap; an exception. The hand becomes an interval, never a zero | A line ended early by a wrong script |
| Load refusals | An effect card with no script; a card with no database row; an opposing kind with no rule; the built duel differing from the declared decks; a config value with no source | A choice written into code |
| Fingerprint | A stored result was made under a different engine, script set, database, config or entry | Versions that agree with each other and not with the printed card |
| Checks whose answer is known | Merged differs from unmerged; fixed line above plan, or plan above sees-their-hand; re-priced differs from freshly solved; a dominance readable from card text is broken; one of his lines is not found | A fault both routes share |
| Coverage | An answer used an effect no text-against-engine duel covers; a claim concerns something never varied across the lists compared | Whether what was checked is right |
| His eye | A shown form, or a prediction he wrote first, disagrees with what he knows | A wrong answer that looks right to him |
| A fresh reader each stage | A session with none of the history reads the card texts and the changed code, and writes its own reading of each new ruling before seeing the model's | A reading both share |

Each of the first six ships with a planted fault it must catch. The existing unit
tests that pin a silent choice as intended behaviour are inverted.

**What no internal check can see** is printed in every report, each with the outside
evidence that would catch it: an engine behaviour wrong everywhere it is used, or
scripts and database behind the printed card (published rulings stored with their
date; a few lines replayed in a second client); a constant written in code (the seeding
below, and the fresh reader); a misreading whose example looks right to him (only
him); a fault shared by the solver and its check (a checker written from the spec
alone); what real opponents hold, and whether his judgment of boards tracks real wins
(logged games); anything past the end of our first turn (a declared limit).

### 17.6 What carries it

- **The register,** `config/assumptions.json`: deck data, checked by a schema. Each
  entry: what is unknown; its path; its readings and the one in force; its author
  (Zach; the model's reading of Zach; the model; inherited from the tool; the outside
  world); its warrant; what rests on it. A value marked as Zach's must appear word for
  word in a ruling, or it is the model's reading by test.
- **The rulings file** of 17.4.
- **The result format:** fingerprint, ledgers, end reasons and the entries a result
  rests on. The repo's pre-commit hook refuses a result file without them.
- **The report generator,** which refuses on a missing entry, a stale fingerprint, or
  a conclusion without its two columns.
- **Seeding, at stage 0:** the 60 unknowns of the record and the 22 silent choices
  found in the code, with the 22 never tested entered as open.
- **A new session reads** the front page of the latest report, then the register.
- **What is still a discipline, and is named as one:** the seeding; the fresh reader;
  that a number reaches Zach only through the generated report; whether he reads the
  page.

No card name appears in the tool's code for any of this (principle 4): the register,
the rulings, the opponent's rules and the dominance pairs are data.

### 17.7 What each stage adds

These add to section 10's tests. They do not change its order.

| Stage | Adds |
|---|---|
| 0 | Register and rulings file seeded. The recount is the first joint sweep. His margin reported as bands, not asked. The readings that are sizes (25 a kept card; "roughly 18") shown as the deck each implies. No engine |
| 1 | The prompt table; load refusals; fingerprint; end reasons; planted faults. Reading cards for the readings that change the tree: the first-chance rule card by card, with "wait on the Ash"; a rule for each Dominus card; the End Phase as two end boards of his own line. A text-against-engine row for every effect in the build space |
| 2 | Both end-of-turn snapshots. Done when, in addition: options explored equal options offered on the four hands, or the value is an interval |
| 3 | "Use or hold" measured against the fixed-rule tree, with "filtered equals freshly solved" as its test. Branch results state the weight covered. The decision with Zach gains the number of open Branches |
| 4 | The scores his answers allow enter the joint sweep |
| 5 | Every verdict carries both columns |
| 6 | The table of what was never varied. Closures recomputed on the new pairs. A printed list of statements already shown to him that an unknown has since flipped |

### 17.8 Today's open items under this design

| Item | Path; whose | Done without him | He sees |
|---|---|---|---|
| His margin | Sweep; his | Bands from the stage 0 recount | "A leads B for any margin under X", on real pairs. He may name one |
| The first two lists | Derived | By rule: the pair the record's two methods disagree on most | The pair as card counts. Any list he names is added |
| Mind Scan sequencing | Derived | Withdrawn. The plan is a maximum over everything the engine offers | His line beside the plan |
| The End Phase | His. A Sweep once both snapshots are stored | Both stored, so his ruling voids nothing. The present code already counts it inside, by a choice of 2026-12-01 he never ruled | His Rahamu line's two end boards, at stage 1 |
| Patching the engine | The tool's | The model decides. Test: his lines and the card tests come out the same on both binaries | Nothing |
| Dominus rules | His; Branch | A kind with no rule stops the load (today it is silently never used). A rule drafted per card, and a rival | Where each lands on his own hands, at stage 1: the form that worked on 2026-12-03 |
| "Wait on the Ash"; Ghost Ogre's two habits | His; Branch | Reading card with a rival | The same |
| 25 a kept card; "roughly 18"; Fuwalos's draw | His; Sweep, jointly | Ranges | The deck each value implies |
| Expected value, read from "safer lines" | His; Sweep (the plan re-chosen on the stored tree) | Both objectives priced | The hands where the two plans differ |
| A hand valued as its best two cards; copies assumed left in the Deck | Bound | No proven interval, so no verdict rests on them. Both are already retired (section 11) | Nothing |
| The silent choices in the code (first copy only, Attack Position always, the opponent's deck as fillers, and the rest) | Surface, then Settle | Fixed in stages 1 and 2. Until then every hand they touch is an interval | The counts |
| The engine's three TCG timing flags, never set | Surface, then Declare | The census hands solved both ways can show a difference, never its absence | A printed condition; a note if they differ |
| The opponent's turn; real opponents; his judgment against real wins | Declare | — | The wording of the claim |

### 17.9 Known weak points

- **It catches what binds an input or a prompt, or was seeded.** A confident reading
  that lives in code logic is caught only by the seeding, the fresh reader, or Zach.
  All three judges said so.
- **Width compounds.** With 82 seeded entries and most kinds of prompt not yet fully
  explored, the first column may read "undecided" for weeks. The second column is what
  keeps a daily output worth reading. If, once the handlers are fixed, the width from
  dead and defaulted lines alone still exceeds the gaps in the first contest, the
  choice between width and freezing is reopened.
- **The page may be a review duty under another name.** The record cannot show that he
  read what he was merely shown; it shows only that what he corrected, he corrected
  from these forms. If two weeks of pages draw no correction, the page is cut to the
  three asked items.
- **"Use or hold" is unsized,** and the joint sweep's cost is unmeasured.
- **It adds work before the first output:** hours for stage 0's data files, days for
  stage 1's ledgers and refusals (one judge's estimate: three to five days in all).
