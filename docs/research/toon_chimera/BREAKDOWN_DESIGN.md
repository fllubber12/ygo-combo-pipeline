# Breakdown design: the order and depth of the work

**Date:** 2026-12-04. **Status:** the order of section 4 is ruled (Zach, 2026-12-04:
"yes replace section 10 with this order") and is now section 10 of
[MISSION_SPEC.md](MISSION_SPEC.md) v1.2. Everything else here is proposed: the "done"
tests, the forks of section 5, items 2 to 6 of section 7, and the corrections of
section 8. Nothing was built or run.
**Question:** the spec's v1.1 section 10 staged the work as vacuum, knockouts, hand
traps. Is that the right breakdown, in the right order, at the right depth?

**How it was produced.** Three independent analysts worked the one-sided game from
first principles (formal model, structure of value, a resource ledger from the card
texts). Six independent designers each proposed a breakdown, one of them assigned to
defend vacuum-first and one given no stance. Three independent judges scored the six
and the spec's own order on eight criteria fixed before any proposal was written.
Every report is in [breakdown_design_2026-12-04/](breakdown_design_2026-12-04/). Card
facts below were read from `cards.cdb` or the engine's card scripts by the analysts;
the three draw and random effects were re-read by the model.

Marks: **[Z]** Zach's words this session. **[U]** unanimous among those asked.
**[E]** an estimate or prediction, not measured. **[M]** the model's choice at a fork.

## 1. The verdict on vacuum first

**Right as the order of building and checking. Wrong as the order of conclusions about
lists.** All six designers and all three judges split it this way. [U]

- Right: with no opponent the Main Phase is deterministic, so if a known line is
  missing there is one suspect, not four. After a hand trap negates an effect the rest
  of the turn is one-sided again, so the no-opponent solver is the core every later
  stage reuses. And the one-sided game settles a set of facts no later ruling can
  reverse (section 2).
- Wrong: a no-opponent table over every hand, and a ranking of lists from it. That is
  the "they hold no hand trap" case, about 4% of games at 18 in 40, and it cannot see
  what the record leaves open (a second Gazelle, Apprentice, Chimera Fusion beside two
  monsters).

Two parts of section 10 were the model's additions to Zach's sentence and both fail:

1. **Stage A½ (knockouts) cannot be done as written.** A negated activation leaves a
   position (cost paid, limit used, no effect) that no opponent-free line reaches. It
   has to be played on in the engine. Nothing is "computed from stored positions".
2. **The no-opponent list ranking (step A5)** is the first build comparison of
   2026-12-01 again, which one Ash voided.

Scores, three judges, eight criteria, 5 each (maximum 120): spec's order 53; risk-first
101; vacuum-first advocate 94; vertical slice 94; decision-backward 91; no stance 91;
inputs-first 85. No judge adopted a proposal as it stood. Two built on risk-first, one
on the vacuum-first advocate.

## 2. The one-sided game from first principles

1. **It is not a game. It is reachability.** With an opponent who controls nothing,
   every Deck access in the Main Phase is by content, not order. Guardian Chimera's
   draw cannot be activated against an empty field (engine script). Chance appears only
   in the End Phase: Rahamu's redraw, Chimera the King's random discard. So a hand with
   a given Deck behind it has a fixed set of reachable end positions. A solve is that
   set, with one line kept as proof for each; no odds, no policy.
2. **What limits a turn.** Nearly every engine effect is once per turn by card name, so
   further copies add no actions. The exceptions are Funny Dark Rabbit's fetch and Evil
   Box's return (once per copy), Toon World's search (once per copy, three by name) and
   Chimera Fusion's Fusion Summon (no limit). Read against Zach's two lines, the
   ceiling is bound by three things: Toon World's three searches; the moment Big-Winged
   Berfomet's effect locks the Extra Deck to Fusion Monsters; and one bridge between
   the two engines, Berfomet the Mythical King's send from the Deck. Zones and copy
   counts do not bind. Normal Summons top out at three, only the first unrestricted. [E]
3. **The turn is finite.** Every effect that gives back a spent resource is itself
   limited by name, once per Duel, or once per original name. No loop was found. [E:
   argued from text, not yet checked in the engine]
4. **It is large.** Rabbit alone: 10^20 to 10^30 distinct lines, 10^7 to 10^9 distinct
   positions. That is at or above the spec's threshold (K3, 10^7) for "exhausting a
   hand is dead on this machine". From Rabbit the two engines run in series, through
   the one bridge, so less of the order of play is interchangeable than hoped. [E:
   paper estimate; its author names the weakest assumption]
5. **The current position signature cannot be used.** It drops copy counts, the Deck,
   the Extra Deck, zone index, position, per-copy limits and the opponent. Zone index
   matters (Proxy F Magician reads the zone it points to); so do timing windows (Toon
   World offers a temporary banish before every resolution, which Zach's own line uses).
6. **Non-engine cards are not blank.** Any card pays a discard; any monster is One for
   One cost and Link material; three are the pool's only Tuners; some are Fiends.
   Infinite Impermanence, a Trap, does none of it. Four functional classes at least.
   The 36,164 pooled-hand count is too low.
7. **A card in hand is a copy missing from the Deck.** Several effects take "from your
   Deck" only, so opening a one-of can be worse than leaving it there. A list enters a
   hand's value through thresholds on copies left, at most three per name.
8. **Starters sit near the ceiling.** In the recorded numbers a starter alone reaches
   about 238 against 260 for the best pairs. If that holds, a list's no-opponent value
   is close to ceiling × (1 − dead-hand rate). [E: from the retired search]

**What the one-sided game does settle, for every opponent and every score:** the exact
set of dead hands and so the dead rate of every list; which cards start alone and what
each ends on; which copies must stay in the Deck; what non-engine cards do inside the
combo; dominance readable from text (Terraforming's text is Bifrost's without the
cost); whether a hand can be exhausted at all; where on each route a hand trap can
first be used. These are Zach's "numerous things".

## 3. The hand-trap game, from the same analysis

1. **Under a fixed rule the opponent makes no choices.** It is a one-player game with
   chance: at the first event of each kind, we learn whether the matching card is held.
   A hand trap not used at a passed chance is proof it is absent. Our lever is choosing
   which effect is the first of its kind.
2. **Mind Scan ends the hidden part.** Its text reveals the opponent's hand while we
   have a Toon card on field or in the Graveyard, and lets us switch off one name.
   Zach: "I call whatever I don't want to interact with, if they have a handtrap that
   would stop me for example I'd stop it". [Z] So from Mind Scan onward their hand is
   known and one kind is off, by our choice. Engine behaviour not yet checked.
3. **Inputs come in two kinds.** The opponent's count, the odds and the score only
   re-price a stored tree, with no engine. The opponent's timing, the Dominus rules and
   whether the End Phase is inside the turn change the tree itself and force a
   re-solve. Only the second kind can void engine work, so those are ruled first. One
   condition: the solver must never cut a branch by score, or the score joins the
   second kind.
4. **Comparing two lists is mostly cancellation.** Swap one card and seven deals in
   eight are identical. A one-point list difference needs about eight-point accuracy on
   the hands that differ. The 3×10^9 forty-card lists are 19 million engine cores times
   fills; with hand values in a table the list search is lookup. The hand table is the
   bottleneck.
5. **The number of non-engine cards cannot come out of this model.** Its worth is the
   weight of a kept card, which is an input. The tool can report the price of each slot
   and where that price turns.

## 4. The order

| # | Stage | Done when | Left shallow on purpose | Zach sees |
|---|---|---|---|---|
| 0 | **Day 1, no engine.** His predictions and his margin. The 1,138 saved lists recounted across the input grid. A ledger of exactly which deals differ between two lists he names. | The ledger reproduces the old counter's differences exactly. Fails if no conclusion holds in every cell (K0): then the inputs are the whole question. | No number from the old data is reused. | What holds and what flips, beside his predictions |
| 1 | **Engine truths and the rulings that change the tree.** The open card behaviours as scripted duels (Mind Scan's reveal, Toon World's reset, Rahamu's summon, the End Phase). Timing variants and Dominus rules, each asked as two boards. A full state digest. | Every row of "text says / engine does" agrees or is ruled. Positions with equal digests offer identical prompts. | No solver. No shortcut key. | A table about his own cards |
| 2 | **No-opponent census, four hands:** a brick, a small hand, Rabbit alone, his three-card Gazelle hand. Positions by depth, capped. | Merged result equals the unmerged one on the small hands; same on any worker count; his two lines' end boards are in the reachable set, unaided. | Four hands. No score, no routes, no lists. | End boards; his lines found or not |
| 3 | **Hand-trap census, same hands.** The solver restarted from every negated position. | The no-hand-trap case equals stage 2; fixed line ≤ plan ≤ sees-their-hand; re-pricing to 11 and 21 hand traps equals a fresh solve; his Rahamu line appears unaided; the size against stage 2 is recorded. | The eight kinds with recorded rules, plus whatever stage 1 ruled. | What each hand trap leaves from his own hands. **Then the decision: exact, bounds, or contests only.** |
| 4 | **Judgment session** on real boards from stage 3, most of them after a hand trap. Wins-of-ten anchors, blind repeats. | He agrees with himself 85% of the time (K4); the open decisions are the same under two scores his answers allow. | No single fitted score. | The stage 0 table again, under his own answers |
| 5 | **Contests, one a day.** His two lists first; the differing hands, heaviest first. | The interval excludes zero, or sits inside his margin, or a machine-day is spent: then it is a tie. | Every hand that cancels. | A verdict or a tie, for each input cell |
| 6 | **Widen.** Candidate cores chosen from all 19 million by input-free features, checked against the signs stage 5 solved. The price of each non-engine slot. | The features predicted the solved signs. If not, the claim is worded "best among the lists named". | 40 cards only. | Best engine at each count; he picks the count |

**In the background from stage 2,** machine time only: the dead-hand set and every
core's dead rate; the route map as far as the measured size allows. Shown to Zach as
they arrive, because he can check them by eye. They never hold up stage 3.

**A cap hit in stage 2 does not end the exact mission.** The no-opponent case of that
hand becomes an interval (a replayed line below, a ceiling above) at 4% weight, and
stage 3 still runs. Accuracy is budgeted by weight: branch weight times interval width,
summed, against his margin.

## 5. The forks, and how each was called [M]

1. **Vacuum facts across many hands before the opponent, or straight to hand traps on
   the same four hands?** One judge wanted two days of dead hands and routes first,
   because Zach can check them. Two wanted hand traps next, because their size is what
   sizes the whole job. Called: hand traps next, the facts in the background. If Rabbit
   exhausts under 10^6 positions the facts stage is cheap and goes in before stage 3.
2. **What a failed exhaustion means.** Most proposals: the mission becomes bounds. One:
   an interval on one lightly weighted case. Called: the second, on condition that
   stage 3 measures the negated branches, since "they are shallower" rests on one hand.
3. **How Zach's judgment is asked.** Only at the points a contest turns on (cheap, but
   he can see which list each answer favours and nothing is repeated blind), or a
   session on boards sampled by how often they occur. Called: the session, but not
   before stage 3 has produced real boards; questions at turning points afterwards,
   asked blind.

## 6. What to expect

The likeliest honest result is a few slots decided, a set of lists tied inside his
margin, and a map of what flips with which input. In the record no single card moves a
list by more than 1.9 points and the top twelve sit within 0.8. Stage 3 is itself
unsized: negated starts times subtree size may exceed the no-opponent case. If stages 2
and 3 both outgrow the machine under every sound key, the work becomes contests decided
on replayed lines (lower bounds) only.

## 7. For Zach to rule

**Superseded in part, 2026-12-04.** Zach judged items 3 to 6 below (put to him in chat
as points 2 to 5) too small in scale:
such questions will keep arising and the pipeline has to absorb them as kinds. See
[MISSION_SPEC.md](MISSION_SPEC.md) section 17, under which items 3 to 6 no longer wait
on him. The list is kept as written.

1. Does this order replace section 10 of the spec? **Ruled yes, 2026-12-04.**
2. His margin: how small a difference between two lists would make him switch, in
   games out of a hundred. It fixes how precise every stage has to be.
3. The two lists for the first contest. Proposed: the 14-non-engine list with and
   without a second Gazelle, because the record's two methods disagree on it (the count
   says −1.5; his own hand goes from 115 to 240).
4. Whether he sequences to have Mind Scan face-up early at a cost to the line.
5. Whether End Phase effects (Rahamu's redraw) are inside "the end of our first turn".
6. Carried from the spec, still open: patching the engine's source; a first-good-chance
   rule for each Dominus card.

## 8. Corrections this makes to the spec

- Section 10: stage A½ deleted; step A5's list ranking deleted; step B0 moved to day 1;
  the decision with Zach moved to after hand traps are measured.
- Section 7, R2: "draws and shuffles as exact chance" is needed only for End Phase
  effects and for the opponent's draws.
- Section 7, sizes: 36,164 pooled hands is too low (non-engine classes); "units to
  solve" must count negated starting positions.
- Section 9, K3: a threshold on one hand becomes an error budget by weight, measured in
  both games.
- Section 5, item 2 ("best engine at each non-engine count") needs the candidate rule
  of stage 6 or it means "best among those tried".
- "Undominated end position" needs an input: a ranking of zones for each card. No
  effect creates a card, so no end position has more of everything.
