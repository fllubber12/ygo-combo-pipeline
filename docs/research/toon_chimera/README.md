# Toon Chimera: deck-building investigation

Started 2026-12-01. Status: tooling built and tested; one-card hands scored twice with
different settings, neither of which is best on every hand; two-card hands scored once
(2026-12-01), with most pairs scoring below what their better card reaches alone; one
provisional build comparison run from those scores; every one- and two-card hand
scored against one Ash Blossom, which leaves almost all of them with little or nothing.
The Ash result is not yet part of the build comparison.

Since then (2026-12-02): a climb over the whole build space ran one night ("The
climb"), and "best list" has a rule: one number per build ("What best list means").
On it the Chimera package and 40 cards lead; the non-engine count between 7 and 14 is
not decided, and follows from the weight given a non-engine card kept in hand, not
from more scoring ("Why no second climb was run").

Later the same day the question widened to an opponent holding eight different hand
traps ("The opponent's eight hand traps"). A pilot and a 73-hand run are read there.
In short: one Ash Blossom, Veiler or Impermanence takes nearly all of the board from
most hands tested and two hand traps take nearly all of it from every hand tested;
Chimera Fusion held with two monsters is the one lever that clearly helps; a second
starter does not when both need the Normal Summon; and the numbers after a hand trap
are lower bounds whose slack is not yet measured, because the player's answer is
searched far less than the opening. No list is ranked under the eight hand traps yet.

2026-12-03: the lists were ranked by counting, with no engine ("Step 3, run"). Against
the eight hand traps the ranking is the weight of a kept non-engine card: at 25 the
most non-engine cards allowed win and no extender earns its slot; below a point
between 15 and 20 the 14-non-engine core with Nightmare Apprentice and One for One wins.
Zach then set the scale: a full combo is about five hand traps, which is 50 a card
("The weight, answered"). At 50 the same lists win by more, and the rule followed
through says an engine card in hand is worth less than a hand trap in hand. Zach
called that wrong and kept 25 ("25 stays"). At 25 the count holds 18 to 19 engine
cards against all 17 hand traps and 24 to 27 against 11 or 6, where the 14-non-engine
list is best: the ranking turns on what the opponent is taken to hold. Zach then set
the opponent at roughly 18 hand traps ("The opponent, answered"), so the answer as it
stands is the imported core with as many non-engine cards as the build space allows.
Asked whether a larger Chimera package is worth it when Bifrost, Terraforming and a
Rabbit pay for it and not hand traps: yes, by 2 to 6 points at the same non-engine
count ("A larger Chimera package paid for with Toon-side cards").
Zach doubted that Chimera Fusion matters in one hand in sixteen; it was scored beside
one target of each kind he named ("Chimera Fusion beside one target, run"). He was
right: it keeps three times the board after Veiler and Ghost Ogre. With those hands
counted a second copy is about level with the engine card it replaces and a third is
1.6 to 2.5 behind.
Asked whether a known line is calculated correctly, with his Rahamu line as the
example ("Zach's Rahamu line"): the search finds it, and it keeps 90 to 100 where a run
reports 15 to 25 for the same hand, because the run's opponent sees our hand and waits
for the worst moment. Every ranking here rests on that opponent.
Zach then ruled that the opponent uses a hand trap at the first good chance they see,
so every number after a hand trap, and every ranking, is to be redone; and his line
needs a second Gazelle, which no list counted here runs.

That opponent was built and the hands scored again the same evening ("The first-chance
opponent, built", "The first-chance run, read"), against every hand trap alone and
every set of two or three, on decks with one Gazelle and with two. **The answer above
does not stand.** At 25 a kept card the best lists are the 14-non-engine core with 12
to 15 non-engine cards; the imported list as it is sits mid-table or lower; Bifrost and
Terraforming each cost a slot; a second Chimera Fusion is level. The number of
non-engine cards is flat between 12 and 19 at 25. Apprentice and a second Gazelle are
not decided: the second Gazelle paid only in a three-card hand, which the count does
not value.

## The question

Zach's Toon Chimera deck (`config/toon_chimera_deck.json`) runs two engines that lead
into each other, Toon and Chimera, with 17 non-engine cards in 40. It is mainly a Toon
deck that uses one copy of each Chimera card to raise its ceiling. Its weaknesses are
that most of its plays need the Normal Summon, that Chimera cards are bricks on their
own, and that it folds to a hand trap.

The question is whether a larger Chimera engine, possibly with a smaller Toon engine,
is worth running. That means comparing builds on consistency, resistance to
disruption, non-engine count and deck size, and showing the builds nothing else beats
(a Pareto front). It is a deck-building question: finding the best combo is not the
goal, but the pipeline has to work out for itself which hands combo and what they end
on. Hands that combo should end on boards like the two full lines below.

## What Zach ruled (2026-12-01)

| Topic | Ruling |
|---|---|
| End boards | No fixed tiers. A brick is a hand with nothing meaningful on board. A full combo that cannot Link Summon still counts as full. |
| Disruption | One Ash Blossom from the opponent, nothing else for now. |
| Turn | Going first only. |
| Non-engine | Every non-engine card has the same value. A hand trap kept in hand is interaction too, worth nearly as much as a piece on board. |
| Deck size | 40 to 60, as close to 40 as possible; going higher has to show its benefit in the comparison. |
| Copies | Three Toon World, at least one of every Toon and Chimera card, three Fuwalos, three Ash Blossom, one Droll. Up to three of anything not limited. |
| Extra Deck | Fixed as imported. |
| Candidates | Nightmare Apprentice (engine); Skull Meister, Multiplying Kuriboh!, Detonating Kuriboh (Fiend non-engine that can be Chimera Fusion material). |
| Combos | The pipeline determines which one-card and two-card hands combo; Zach does not list them. |

Limited cards were checked against the TCG list effective 2026-10-19: Toon Table of
Contents, Toon Bookmark, Terraforming, One for One and Droll & Lock Bird are limited
to 1; nothing else in the pool is on the list. The copies allowed per card are in
`config/toon_chimera_build_space.json`.

## What exists

| Piece | Where | State |
|---|---|---|
| Candidate cards checked against their text | `tests/integration/test_toon_chimera_candidates.py` | 17 checks pass |
| Learning search for one hand | `src/ygo_combo/search/policy_search.py`, `scripts/find_line.py` | Works; see limits below |
| Opponent's single hand trap | same (`--hand-trap`), and `scripts/evaluate_hands.py --hand-trap` for many hands | Used for the Ash run below |
| Zach's two lines, as waypoints and as stored actions | `config/lines/toon_chimera_{rabbit,swordknight}.{txt,actions.json}` | Replayed exactly in `tests/integration/test_policy_search.py` |
| Scoring: board after the End Phase, kept hand traps, conditions for interaction | `config/toon_chimera_evaluation.json`, `engine/state.py` | Weights are first guesses except the hand-trap weight (Zach: "closer to equal") |
| Many hands at once | `scripts/evaluate_hands.py` | Works; defaults changed after the first run below. `--resume` continues an interrupted run, `--workers N` scores N hands at once with identical results, and each hand records what every one of its searches reached |
| Build comparison | `src/ygo_combo/build_analysis.py`, `scripts/compare_builds.py`, `config/toon_chimera_build_space.json` | Unit-tested; one provisional result (below) |

How to run each is in [Running Enumeration](../../guides/RUNNING_ENUMERATION.md).

## Findings

1. **Exhaustive enumeration cannot reach these lines.** From Funny Dark Rabbit and four
   hand traps, 20,000 lines took 568 seconds, went 59 actions deep and scored 70. The
   full line is about 110 actions.
2. **The learning search finds good boards unaided but not the full lines.** Unaided it
   plateaus around a Chaos Angel board. An early bug made this worse: the policy was
   adapted after every line, which fixed it on the first line played; it now adapts once
   per batch.
3. **Given a line as ordered waypoints, the search plays it.** Zach's Rabbit line (48
   waypoints) is found in about a minute and his Swordknight line (24) in 44 seconds,
   from an empty policy at `--iterations 30,60`. Waypoints have to spell out the prompts
   where the same text could be passed in the wrong place: Comic Cat must Tribute the
   first Rabbit (so it is in the GY for Faceless Mage), and Proxy F Magician is made from
   Comic Cat and a Rabbit.
   - Rabbit alone ends on A Bao A Qu, Chimera, Mirror Swordknight, Mind Scan and Toon
     Terror, with Chimera Fusion and two hand traps in hand. One difference from Zach's
     description: A Bao A Qu is made from three monsters, and the hand trap that Proxy F
     Magician summoned stays on the field.
   - Swordknight alone ends on Berfomet, Swordknight, Rabbit, Evil Box, Mind Scan and
     Toon Terror with all four hand traps in hand: the published board.
4. **Scoring has to check conditions and the hand.** Without them the search fused its
   Toon monsters away while still scoring Toon Terror, and spent hand traps as Fusion
   Material. Toon Terror now needs Toon World and a Toon monster, Swordknight's negate
   needs the Chimera name on the field, and each hand trap kept scores 25.
5. **Toon Table of Contents, Terraforming and Bifrost fetch Toon World, not Rabbit**
   (card texts). Those hands spend one of Toon World's three searches on Rabbit, where
   the Rabbit line spends all three on Comic Cat, Evil Box and Faceless Mage. Their
   ceiling may really be lower. Toon Bookmark can fetch Rabbit directly.
6. **Carrying what one hand taught over to the next hurt Funny Dark Rabbit and helped
   nine other hands.** The first run carried a policy between hands; the rerun did not.
   For the same number of lines per hand, the rerun was better on Rabbit only and worse
   on nine hands. See the two runs below.
7. **The search's result for a hand varies with the seed by 5 to 25 points** on the one
   hand measured (Mirror Swordknight with its own waypoints, four seeds). A search can
   pass every waypoint of a line and still end lower than the line, because it keeps
   playing after the last waypoint.

## The first one-card run of 2026-12-01 (policy carried between hands)

Each engine card with two Ash Blossom and two Ghost Ogre, searched unaided and once per
line at `--iterations 30,30`, two passes, each hand's best line added to a shared
policy. Raw output: [one_card_run_2026-12-01.json](one_card_run_2026-12-01.json). Board
score is without the bonus for hand traps kept (15 each in this run).

| Card | Board | Hand traps kept | End board |
|---|---|---|---|
| One for One | 275 | 1 | A Bao A Qu, Chimera, Swordknight, Comic Cat, Ash Blossom; Toon Terror |
| Nightmare Apprentice | 275 | 3 | Berfomet, Chimera, Swordknight, Comic Cat, Evil Box; Toon Terror |
| Cornfield Coatl | 270 | 4 | Berfomet, Chimera, Swordknight, Comic Cat; Mind Scan, Toon Terror |
| Mirror Swordknight | 260 | 4 | Berfomet, Chimera, Swordknight, Comic Cat; Mind Scan, Toon Terror |
| Toon Table of Contents | 205 | 3 | A Bao A Qu, Chimera, Swordknight; Toon Terror |
| Toon Bookmark | 205 | 3 | A Bao A Qu, Chimera, Swordknight |
| Comic Cat | 200 | 3 | A Bao A Qu, Guardian Chimera; Toon Terror |
| **Funny Dark Rabbit** | **165** | 4 | Chaos Angel, Comic Cat, Evil Box; Toon Terror |
| Toon World the Perfect World | 130 | 4 | Chaos Angel, Comic Cat; Toon Terror |
| Terraforming | 130 | 4 | Chaos Angel, Evil Box; Toon Terror |
| Rainbow Bridge Bifrost | 115 | 4 | Comic Cat, Evil Box, Rabbit; Toon Terror |
| Gazelle the King of Mythical Claws | 95 | 2 | Guardian Chimera; Mind Scan |
| Mind Scan | 30 | 4 | Mind Scan |
| Dark-Eyes Illusionist Faceless Mage | 30 | 4 | Mind Scan |
| Toon Terror, Fleeting Phantom Mask Master, Evil Box, Chimera Fusion, Big-Winged Berfomet | 0 | 4 | brick |

**The Rabbit row is too low.** The stored Rabbit line ends on a board that scores far
higher. (The other rows were suspected too when this was written; the rerun below shows
most of them were the better of the two runs.) Rescoring the same Rabbit hand afterwards at
`--iterations 30,60` with the Rabbit waypoints:

| Policy the search started from | Waypoints passed | Board (with hand traps at 25) |
|---|---|---|
| None | 48 of 48 | 290 |
| The two taught lines only | 48 of 48 | 290 |
| The shared policy after the 19-hand run | 19 of 48 | 220 |

So the shared policy degraded the search for Rabbit. `evaluate_hands.py` was changed to
default to `30,60`, one pass and no carrying over; the rerun below shows that this
trade was good for Rabbit and bad for nine other hands. The table also shows which
cards do something on their own and which are bricks; the bricks agree with Zach's
description of the deck.

Every score is a board the engine reached, so every score is a lower bound.

## The one-card rerun of 2026-12-01 (new defaults)

Same 19 hands, `--iterations 30,60`, one pass, every hand from an empty policy. Raw
output: [one_card_rerun_2026-12-01.json](one_card_rerun_2026-12-01.json). It took 1,795
seconds, 94 a hand. Scores here include 25 for each hand trap kept. The first run's
scores are restated at 25 a hand trap so the two can be compared; nothing else in the
scoring changed between them. Both runs played the same number of lines per hand
(5,400).

| Card | Rerun | First run | Best known | Hand traps kept | Best known board |
|---|---|---|---|---|---|
| Cornfield Coatl | 325 | 370 | 370 | 4 | Berfomet, Chimera, Comic Cat, Swordknight; Mind Scan, Toon Terror |
| Mirror Swordknight | 310 | 360 | 360 | 4 | Berfomet, Chimera, Comic Cat, Swordknight; Mind Scan, Toon Terror |
| Nightmare Apprentice | 295 | 350 | 350 | 3 | Berfomet, Chimera, Comic Cat, Evil Box, Swordknight; Toon Terror |
| One for One | 220 | 300 | 300 | 1 | A Bao A Qu, Chimera, Swordknight, Comic Cat, Ash Blossom; Toon Terror |
| Funny Dark Rabbit | 290 | 265 | 290 | 3 | A Bao A Qu, Chimera, Swordknight; Chimera Fusion (Set), Mind Scan, Toon Terror |
| Toon Table of Contents | 205 | 280 | 280 | 3 | A Bao A Qu, Chimera, Swordknight; Toon Terror |
| Toon Bookmark | 235 | 280 | 280 | 3 | A Bao A Qu, Chimera, Swordknight |
| Comic Cat | 235 | 275 | 275 | 3 | A Bao A Qu, Guardian Chimera; Toon Terror |
| Toon World the Perfect World | 205 | 230 | 230 | 4 | Chaos Angel, Comic Cat; Toon Terror |
| Terraforming | 205 | 230 | 230 | 4 | Chaos Angel, Evil Box; Toon Terror |
| Rainbow Bridge Bifrost | 215 | 215 | 215 | 4 | Comic Cat, Evil Box, Rabbit; Toon Terror |
| Gazelle the King of Mythical Claws | 145 | 145 | 145 | 2 | Guardian Chimera; Mind Scan |
| Mind Scan, Dark-Eyes Illusionist Faceless Mage | 130 | 130 | 130 | 4 | Mind Scan |
| Toon Terror, Fleeting Phantom Mask Master, Evil Box, Chimera Fusion, Big-Winged Berfomet | 100 | 100 | 100 | 4 | brick |

**The acceptance test.** Replayed, the stored Rabbit line scores 270 and the stored
Swordknight line 310.

- Funny Dark Rabbit passes. The rerun reached 290 with the Rabbit waypoints: the stored
  board's A Bao A Qu, Chimera, Swordknight and Mind Scan, with a third hand trap kept
  in hand where the stored line leaves one on the field.
- Mirror Swordknight reaches the stored score, 310, on a different board, and through
  the Rabbit waypoints: Berfomet, Chimera, Comic Cat, Rabbit and Toon Terror, two
  pieces of interaction where the stored board has four. The search given Swordknight's
  own waypoints passed all 24 and ended on 285; with three other seeds it ended on 305
  each time (Chimera, Evil Box, Swordknight, Mind Scan, Toon Terror). It never ended on
  the stored board exactly.
- The first run had already found a Swordknight board that scores 360, above the
  stored line.

**What this changes.** The rerun fixed the Rabbit row and nothing else. Starting every
hand from an empty policy is better on one hand and worse on nine, by 25 to 80 points.
Neither setting can be called the right one from these 19 hands. Because every score is
a board the engine reached, the two runs combine: a hand's best known score is the
higher of the two, which is the "Best known" column. The same holds for any later run.

## The two-card run of 2026-12-01

175 pairs (every two different engine cards, and two copies of the four cards that can
be drawn twice), each with two Ash Blossom and one Ghost Ogre, on the rerun's settings.
The first 51 pairs ran in one process at about 108 seconds a pair. At 16:50 the run was
stopped and resumed with four processes, which brought it to about 30 seconds a pair
with no thermal or memory pressure on the machine (an 8-core M2 with 24 GB). Output is
`results/toon_chimera_two_card.json` (gitignored), rewritten after every pair; the same
command continues it:

```bash
YGOPRO_SCRIPTS_PATH=~/ygopro-scripts nice -n 19 caffeinate -i .venv/bin/python -u scripts/evaluate_hands.py \
    --deck config/toon_chimera_deck.json --evaluation config/toon_chimera_evaluation.json \
    --two-card --extra-cards "Nightmare Apprentice" \
    --guide config/lines/toon_chimera_rabbit.txt --guide config/lines/toon_chimera_swordknight.txt \
    --output results/toon_chimera_two_card.json --resume --workers 4 >> results/toon_chimera_two_card.log 2>&1
```

It finished at 17:52. Raw output: [two_card_run_2026-12-01.json](two_card_run_2026-12-01.json).
Scores include 25 for each hand trap kept, of which a pair can keep at most three.

| | |
|---|---|
| Pairs scored | 175 |
| Scores | 75 to 350, median 235 |
| Bricks | 8 |
| Best line found by | Rabbit waypoints 76, unaided 51, Swordknight waypoints 48 |
| Guided search passed every waypoint | Rabbit line 13 of 175 pairs, Swordknight line 25 of 175 |

**Most pairs fell short of their better card.** A pair holds everything its better card
needs plus three of the four hand traps, so it should reach at least that card's
one-card score less 25. (Nearly always: a one-card line that used both Ghost Ogres has
only one in a pair.) Against the best known one-card scores:

| Pair against its better card alone, less 25 | Pairs |
|---|---|
| Higher | 39 |
| Equal | 28 |
| Lower | 108 |

Against the rerun's own one-card scores, which used the same settings as this run, 30
pairs are lower. The largest gaps are 95 points (One for One with Bifrost or with Toon
World: 180, where One for One alone reached 300). So for 108 pairs this run says nothing
the one-card table does not already say better, and a pair's score here cannot be read
as "these two cards together are weak".

**What the run does show.**

- Pairs that do more than either card alone. The clearest is Gazelle + Fleeting Phantom
  Mask Master: 325, where Gazelle alone reaches 145 and Mask Master alone is a brick.
  Gazelle also gains 50 to 60 with Big-Winged Berfomet, Faceless Mage, Chimera Fusion
  or Evil Box. Toon World, Terraforming, Toon Bookmark and Comic Cat each gain 30 to 45
  with Big-Winged Berfomet, and Bifrost + Toon Bookmark reaches 300 against 280 for
  Bookmark alone.
- The top of the range is Chimera cards together or with a Toon searcher: Swordknight +
  Nightmare Apprentice, Coatl + Mind Scan and Coatl + Toon Bookmark at 350.
- Which pairs of bricks stay bricks. Of the ten pairs made from the five one-card
  bricks, eight are bricks. Evil Box + Chimera Fusion and Big-Winged Berfomet + Chimera
  Fusion avoid it only by fusing two hand traps into Guardian Chimera, for 90 against a
  brick's 75; that is the scoring preferring a boss monster to two hand traps, not a
  play anyone would make.

**Time.** The first 51 pairs took 5,408 seconds in one process (106 a pair); the other
124 took 3,647 seconds with four (29 a pair).

## First build comparison (2026-12-01, provisional)

`compare_builds.py` on all three sets of hand scores (both one-card runs and the
two-card run; it keeps the highest score for each combination), 20,000 opening hands a
build, 3,282 builds tried. Raw output: [builds_2026-12-01.json](builds_2026-12-01.json).
Board is the average board score without the hand-trap bonus; a brick is a hand whose
best one- or two-card combination is a brick.

```bash
python scripts/compare_builds.py --deck config/toon_chimera_deck.json \
    --space config/toon_chimera_build_space.json --evaluation config/toon_chimera_evaluation.json \
    --results docs/research/toon_chimera/one_card_run_2026-12-01.json \
    --results docs/research/toon_chimera/one_card_rerun_2026-12-01.json \
    --results docs/research/toon_chimera/two_card_run_2026-12-01.json \
    --output results/toon_chimera_builds.json
```

| Build (changes from the imported list) | Cards | Bricks | Board | Non-engine |
|---|---|---|---|---|
| The imported list | 40 | 4% | 210 | 17 |
| +3 Nightmare Apprentice, +1 Skull Meister, -2 Bifrost, -1 Terraforming, -1 Infinite Impermanence | 40 | 3% | 230 | 17 |
| +2 Nightmare Apprentice, +1 Cornfield Coatl, +2 Skull Meister, -2 Bifrost, -1 Terraforming, -2 Infinite Impermanence | 40 | 3% | 230 | 17 |
| +3 Nightmare Apprentice, +1 Cornfield Coatl, +1 Mirror Swordknight, -2 Bifrost, -1 Terraforming, -2 Infinite Impermanence | 40 | 2% | 245 | 15 |
| +3 Nightmare Apprentice, +2 Cornfield Coatl, -1 Bifrost, -1 Effect Veiler, -1 Ghost Ogre, -2 Infinite Impermanence | 40 | 1% | 250 | 13 |

55 builds were not beaten: 14 of 40 cards, 39 of 41 and 2 of 42. Among them Nightmare
Apprentice is added in 35, Cornfield Coatl in 27 and a second Mirror Swordknight in 23;
Bifrost is cut in 44 and Terraforming in 24. Nothing above 42 cards survived.

**What it suggests.** A larger Chimera engine scores better here than the imported
list: the first two rows keep all 17 non-engine cards and still brick less and end on a
better board, and each further Chimera card bought with a non-engine card moves the
same way. That is the direction of an answer to the question, not the answer.

**Why it is provisional.**

- The cards it cuts are the ones the search is known to undervalue. Bifrost and
  Terraforming fetch Toon World, and those hands have no line to follow (finding 5,
  open problem 2); their scores are the most likely to be the search falling short.
  "Cut Bifrost" is not established.
- Skull Meister and the two Kuribohs have no hand scores, so here they are worth
  exactly what any other non-engine card is worth. Their place in these builds is
  arbitrary; any non-engine card could stand there. Their use as Chimera Fusion
  material has not been measured.
- Nightmare Apprentice was scored as one copy added to the imported list. Two or
  three copies, and second copies of Coatl and Swordknight, are assumed to be worth in
  hand what the first copy is, and never to be a dead second draw.
- No Ash Blossom. Resistance to disruption is not in the comparison yet.
- Everything in open problems 1 and 5: single-run lower bounds for pairs, fetch targets
  in the Deck, Normal Summon contention.

## Against one Ash Blossom (2026-12-01)

All 194 one- and two-card hands, on the two-card run's settings, with the opponent
holding one Ash Blossom. Each hand's best line is found first; then, for every point
of that line where the engine offers the Ash, the line is replayed to that point, the
Ash is used, and the best recovery is searched for (200 lines); the worst of those is
the hand's result. Raw output: [ash_run_2026-12-01.json](ash_run_2026-12-01.json). Four
processes, 7,366 seconds, 38 a hand.

```bash
YGOPRO_SCRIPTS_PATH=~/ygopro-scripts nice -n 19 caffeinate -i .venv/bin/python -u scripts/evaluate_hands.py \
    --deck config/toon_chimera_deck.json --evaluation config/toon_chimera_evaluation.json \
    --one-card --two-card --extra-cards "Nightmare Apprentice" \
    --guide config/lines/toon_chimera_rabbit.txt --guide config/lines/toon_chimera_swordknight.txt \
    --hand-trap "Ash Blossom & Joyous Spring" \
    --output results/toon_chimera_ash.json --resume --workers 4 >> results/toon_chimera_ash.log 2>&1
```

Scores in this section are the board alone, without the 25 for each hand trap kept, so
that a hand is not credited for the hand traps it was dealt.

**One card.** Every starter the Ash can be used against ends with next to nothing.

| Card | Board | After the Ash | Ash used against | Left on the field |
|---|---|---|---|---|
| Cornfield Coatl | 240 | 15 | Cornfield Coatl | a Ghost Ogre |
| Toon Bookmark | 225 | 10 | Toon Bookmark | |
| Mirror Swordknight | 205 | 10 | Mirror Swordknight | |
| Nightmare Apprentice | 205 | 35 | Nightmare Apprentice | I:P Masquerena |
| Comic Cat | 160 | 5 | Comic Cat | Comic Cat |
| One for One | 150 | 0 | One for One | |
| Funny Dark Rabbit | 140 | 5 | Funny Dark Rabbit | Rabbit |
| Toon World the Perfect World | 130 | 0 | Toon World | |
| Terraforming | 120 | 0 | Terraforming | |
| Toon Table of Contents | 105 | 0 | Toon Table of Contents | |
| Gazelle the King of Mythical Claws | 95 | 5 | Gazelle | Gazelle |
| Rainbow Bridge Bifrost | 80 | 0 | Bifrost | |
| Mind Scan, Dark-Eyes Illusionist Faceless Mage | 30 | 30 | never offered | |

**Two cards.** Of the 175 pairs, 167 are not bricks to begin with. Their average board
falls from 169 to 28.

| Board after the Ash | Pairs |
|---|---|
| Nothing (0 to 10) | 61 |
| One piece (15 to 45), most often Mind Scan alone | 81 |
| A boss monster or more (50 to 95) | 24 |
| 100 | 1 |

The pairs left with the most: Rabbit + Toon Bookmark (165 to 100: Chaos Angel, Rabbit,
Toon Terror), One for One + Swordknight (265 to 95: Chaos Angel, Mind Scan, Toon
Terror), and Gazelle with Toon World, Bifrost or Chimera Fusion (95: Guardian Chimera
and Mind Scan).

**By card.** Averages over the 18 or 19 pairs each card is in.

| Card | Board | After the Ash | Pairs left with 50 or more |
|---|---|---|---|
| Nightmare Apprentice | 237 | 43 | 5 of 19 |
| Gazelle the King of Mythical Claws | 137 | 36 | 6 of 18 |
| Cornfield Coatl | 232 | 33 | 5 of 18 |
| Toon World the Perfect World | 151 | 32 | 4 of 19 |
| Toon Bookmark | 195 | 31 | 3 of 18 |
| Mirror Swordknight | 246 | 31 | 4 of 18 |
| Toon Table of Contents | 165 | 31 | 4 of 18 |
| Funny Dark Rabbit | 183 | 28 | 3 of 19 |
| Terraforming | 157 | 27 | 2 of 18 |
| Chimera Fusion | 122 | 27 | 5 of 18 |
| Comic Cat | 173 | 26 | 1 of 18 |
| Rainbow Bridge Bifrost | 156 | 25 | 2 of 19 |
| One for One | 182 | 24 | 1 of 18 |
| Evil Box | 113 | 15 | 2 of 18 |
| Big-Winged Berfomet | 136 | 12 | 1 of 18 |
| Fleeting Phantom Mask Master | 119 | 10 | 0 of 18 |
| Toon Terror | 105 | 8 | 0 of 18 |

(Mind Scan and Faceless Mage average 36 and 34 after the Ash only because Mind Scan is
left on the field and scores 30 without its conditions.)

**What it shows.**

- The deck folds to one Ash, as Zach described, and a second engine card does not fix
  it: two-card hands keep an average of 28 points of board.
- Neither engine resists the Ash better than the other. The Chimera cards lose more
  because they start higher; after the Ash every starter's pairs average between 24
  and 43. Nightmare Apprentice is highest on both counts.
- The Ash lands most often on Toon World (25 hands), Mirror Swordknight (20),
  Nightmare Apprentice (14) and Comic Cat (13).

**How far to trust it.**

- The recovery search is not the weak point. Eight pairs were scored again with 900
  lines per recovery, not 200: seven gave the same result and one improved by 30
  (Rabbit + Comic Cat, 120 to 150 with hand traps counted).
- The player is assumed to play their best line as if there were no Ash, and to
  recover from wherever it lands. A player who expects an Ash would lead with the
  less important card to draw it out. Most of these lines use the Normal Summon on the
  first starter, so the second starter in hand cannot be summoned after the Ash; that
  is the deck's Normal Summon weakness showing, and it is also what playing around the
  Ash would avoid. These numbers are for a player who does not play around it.
- The lines being interrupted are the same single-run lines as in the two-card run,
  so where that run fell short, this starts from a weaker line.
- The uninterrupted scores differ from the two-card run's (47 pairs higher, 56 lower,
  72 the same): with a card in the opponent's hand the same seed samples different
  lines. For any use of the plain scores, take the higher of the two runs.
- A search answer that the engine refused to play to the end used to be scored as a
  brick at -1; `worst_interruption` now scores such an offer as ending the turn there.

## The climb (built 2026-12-01)

Zach, 2026-12-01, on a plan to deal a few hundred hands from four hand-picked builds:
"WE need the run to be much more thorough the whole point is to matehamatically
determine the best list, not test just a few different builds", and "we don't need to
run everything, we can for example run those 3 builds then adjust them to slowly move
things in the right direction". Asked whether the run should choose its own next
builds: "unattended, with the log".

**How it works** (`scripts/climb_builds.py`, `src/ygo_combo/build_search.py`):

1. Hands are scored, not builds. Each distinct hand is scored once in the engine. A
   build's brick rate and boards are then computed exactly: every hand it can open,
   weighted by its exact chance. Nothing is sampled, and a hand scored for one build
   counts for every build that can open it with the same cards left in the Deck.
2. Each round, every build one change away from the leading builds is computed from
   the hands scored so far, and the builds no other beats are kept (brick rate, board,
   board after one Ash, non-engine count, deck size). The run then scores the unscored
   hands those builds, and the best builds one change from them, are most likely to
   open, and starts the next round.
3. `climb.log` records every round: the leaders, how much of each one's deals has been
   measured in its own deck, and which builds entered and dropped.

Every non-engine card is the same card here (Zach's ruling above), played as Ash
Blossom or Ghost Ogre in a hand as in the one- and two-card runs.

**What a number in the log means.** A hand not yet scored for a build is valued from
the same hand scored with another deck behind it, or from the best scored hand inside
it. So a build's numbers are estimates until "measured" is high, and an early leader
can be a guess: at the start, cutting Funny Dark Rabbit looks free because no hand has
been scored with fewer Rabbits in the Deck.

**Measured before the first run** (2026-12-01, four workers):

| | |
|---|---|
| Twenty real five-card hands, Chimera-heavy build | 254 s (12.7 s a hand) |
| Twenty real five-card hands, imported list | 205 s (10.3 s a hand) |
| The Chimera-heavy twenty against one Ash | 288 s (14.4 s a hand) |
| Distinct hands in the whole build space | 36,164 (1 with no engine card, 19, 186, 1,254, 6,546 and 28,158 with one to five) |
| Distinct hands covering 80% / 90% of one 40-card build's deals | 1,200 to 1,700 / 2,400 to 3,200 |
| Six pairs of the two-card run rescored with the changed `evaluate_hands.py` | identical in every field |

So a night of 8.75 hours scores roughly 2,200 to 2,600 hands: about what it takes to
measure 90% of one build's deals, with neighbouring builds sharing most of them.

**Scope of the first run.** The whole build space: every deck size from 40 to 60 and
every non-engine count, with one Ash Blossom against every hand. A narrower first
night (40 cards, 14 to 17 non-engine) was proposed and refused; Zach, 2026-12-01: "the
number of cards is something we need to investigate, as is the number of engine
everything is on the table". When there are more unbeaten builds than a round can
follow (`--leaders`), the deck sizes and non-engine counts followed are drawn at
random each round, so none is favoured.

### The first climb (2026-12-01 22:48 to 2026-12-02 07:33)

Eleven rounds, 1,650 hands scored, none given up on; with the 194 one- and two-card
hands that makes 1,844 in the table. Raw results:
[climb_rounds_2026-12-02.tar.gz](climb_rounds_2026-12-02.tar.gz) (every hand's record
and the deck it was scored on), [climb_log_2026-12-02.txt](climb_log_2026-12-02.txt)
(every round), [climb_leaders_2026-12-02.json](climb_leaders_2026-12-02.json) (the 471
unbeaten builds at the end, in full). Code at `287dd06` for rounds 1 to 8 and `0867a3f`
for rounds 9 to 11.

**These are estimates, not a result.** The unbeaten builds are 23 to 75% measured
(median 56%); the rest of each build's deals is valued from hands scored with another
deck behind them or from the hands inside them. The imported list is 47% measured.
Boards are without the points for cards kept in hand.

The best board found at each non-engine count, 40 cards:

| Non-engine | Bricks | Board | After one Ash | Measured | Changes from the imported list |
|---|---|---|---|---|---|
| 17 (imported list) | 3.7% | 212 | 50 | 47% | none |
| 19 | 6.0% | 211 | 44 | 55% | +1 Swordknight, -1 Terraforming, -2 Bifrost |
| 18 | 4.7% | 220 | 47 | 50% | +2 Swordknight, -1 Terraforming, -2 Bifrost |
| 17 | 3.7% | 226 | 49 | 50% | +2 Swordknight, +1 Coatl, -1 Terraforming, -2 Bifrost |
| 16 | 2.8% | 232 | 55 | 59% | +2 Swordknight, +2 Coatl, +2 Nightmare Apprentice, -1 Rabbit, -1 Terraforming, -1 One for One, -2 Bifrost |
| 15 | 2.1% | 239 | 58 | 57% | as 16, with the third Nightmare Apprentice |
| 14 | 1.6% | 243 | 66 | 64% | +2 Swordknight, +2 Coatl, +3 Nightmare Apprentice, -1 Terraforming, -1 One for One, -2 Bifrost |
| 13 | 1.5% | 249 | 65 | 58% | as 14, +1 Big-Winged Berfomet |
| 12 | 1.1% | 253 | 64 | 54% | as 13, +1 Comic Cat |
| 10 | 0.5% | 258 | 72 | 48% | +2 Swordknight, +2 Coatl, +3 Nightmare Apprentice, +1 Berfomet, +1 Comic Cat, -1 Terraforming, -1 One for One |
| 7 | 0.2% | 265 | 78 | 32% | the same direction, +2 Comic Cat, +2 Berfomet, +1 Bifrost |

What the 471 unbeaten builds have in common, against the imported list:

| Card | In the unbeaten builds |
|---|---|
| Cornfield Coatl | three copies in 444, two in 14 |
| Mirror Swordknight | three copies in 419, two in 37 |
| Nightmare Apprentice | three copies in 452, none in 10 |
| One for One | cut in 370 |
| Terraforming | cut in 263 |
| Funny Dark Rabbit | all three kept in 446 |
| Comic Cat | a second or third copy in 270 |
| Big-Winged Berfomet | a second or third copy in 207 |
| Faceless Mage | a second or third copy in 155 |
| Rainbow Bridge Bifrost | cut to none in 76, raised to three in 300 (the larger decks) |
| Evil Box, Toon Terror, Fleeting Phantom Mask Master | never more than one |
| Chimera Fusion, Gazelle, Mind Scan | a second copy in 1, 25 and 41 |

**What it suggests.** The direction of the first, provisional comparison holds up
under direct scoring: more Chimera cards (Swordknight and Coatl to three, Nightmare
Apprentice at three) end on a better board than the imported list at every non-engine
count from 18 down, and brick less from 16 down. At the imported list's own 17
non-engine cards the gain is 14 points of
board with the same bricks and the same board after an Ash, and that build runs no
Nightmare Apprentice: with 17 non-engine cards kept, there is no room for it. Most of
the gain comes with giving up non-engine cards: from 17 down to 12, each one given up
is worth 4 to 7 points of board and 0.1 to 0.9 points of brick rate. Against one Ash
everything is still low (44 to 78 of board).

**Deck size is not settled, and the measure is why.** At the same non-engine count a
larger deck scores better here (17 non-engine: board 226 at 40 cards, 236 at 43, 241
at 47, with fewer bricks), so 420 of the 471 unbeaten builds are above 40 cards. But
"non-engine cards in the deck" does not fall when the deck grows, while the chance of
opening them does: 17 in 40 is 2.1 a hand, 17 in 47 is 1.8. A larger deck is being
credited for engine cards it added without being charged for the non-engine cards it
dilutes. Comparing deck sizes needs non-engine cards per opening hand as the measure.

**What the run was like.** Four workers at low priority for 8.75 hours. Memory
pressure stayed normal, swap at zero, no heat throttling, the engine processes
together never above 1.3 GB ([climb_monitor_2026-12-02.txt](climb_monitor_2026-12-02.txt));
the monitor never had to slow it down. A hand took 13 seconds at the start and about
22 by round 8, as the hands left to score held more engine cards: 1,650 hands, not the
2,200 to 2,600 estimated. The run was stopped once at a round boundary (05:07) to
give 40 of each round's 150 hands to the imported list, which had stayed at 34%
measured because none of its own hands were a leader's.

**Problems the run showed.**

- The unbeaten set grows (126 before the first round, 471 at the end). With five
  measures and every deck size allowed, builds that trade a point of one measure for a
  point of another are all unbeaten. The run gives a direction and a frontier, not one
  list; one list needs a rule for weighing the measures.
- Which builds are followed is drawn at random from the unbeaten set each round, so
  measurement is spread over many builds and no build is finished. A later round's
  hands were each in about 0.01% of the followed builds' deals.

**Not checked, not covered.**

- How many copies left in the Deck matter to a hand is an assumption from the card
  texts (`deck_copies` in `config/toon_chimera_build_space.json`): one for most cards,
  two for Funny Dark Rabbit, none for Terraforming, One for One and Bifrost. It has
  not been checked by scoring the same hands with more copies behind them.
- Skull Meister and the two Kuribohs are not in the search; they are non-engine cards
  that are not interchangeable with the rest. A first test of Skull Meister on 60 hands
  found no gain ("Skull Meister as Chimera Fusion material").
- Real non-engine cards in hand (Fuwalos, Purulia, Droll, Veiler, Impermanence) are
  not played; `scripts/deal_build_hands.py` and `scripts/run_build_test.py` deal real
  hands from chosen builds and compare them deal by deal, for checking the builds the
  climb ends on.
- Everything under "Open problems" still applies to each hand's score.

### What "best list" means (ruled 2026-12-02)

The first climb could not name one list: with five measures, the unbeaten set only
grows. The rule now used ranks every build on one number, its **value**:

> the average score of its opening hand, where a hand's score is the board it ends on
> plus 25 points for each non-engine card still in hand, and the opponent holds the
> Ash 33.8% of the time.

- The 25 is the weight already in `config/toon_chimera_evaluation.json` (Zach,
  2026-12-01: a hand trap in hand is "closer to equal" to a piece on board). Every
  hand's score now counts a kept card at 25; one earlier result file had been scored
  at 15 (`scored_hand` in `src/ygo_combo/build_test.py`).
- The 33.8% is Zach's, 2026-12-02, asked how often the comparison should assume the
  Ash: "Assume they are on 3 ash in their deck and 40 cards, you do the match on how
  often that occurs". Three copies in 40 cards, five cards in hand:
  1 - C(37,5)/C(40,5) = 0.3376.
- The one-number rule itself was proposed in the same question and Zach answered its
  number without objecting; he has not ruled on it separately.
- Deck size and non-engine count have no weight of their own. A larger deck, or a
  larger engine, opens fewer non-engine cards, and the score counts them. This is the
  "non-engine cards per opening hand" measure the first climb lacked. Bricks are
  counted as the low scores they are.

In the climb this is `--trap-chance 0.3376` (`build_value` and `best_by_value` in
`src/ygo_combo/build_search.py`). It follows the best build of each deck size and
non-engine count and writes them to `best.json`.

**What the rule says on the first climb's hands** (1,844 hands; estimates, with the
same limits as above). Best 40-card build at each non-engine count:

| Non-engine | Value | Bricks | Board | After one Ash | Measured | Changes from the imported list |
|---|---|---|---|---|---|---|
| 17 (imported list) | 200.0 | 3.7% | 212 | 50 | 47% | none |
| 19 | 205.9 | 6.0% | 207 | 47 | 56% | -1 Rabbit, +2 Coatl, -1 Terraforming, -1 One for One, -2 Bifrost, +1 Nightmare Apprentice |
| 18 | 210.3 | 4.7% | 217 | 49 | 59% | as 19, +1 Swordknight |
| 17 | 214.2 | 3.7% | 225 | 51 | 57% | as 19, +2 Swordknight |
| 16 | 216.2 | 2.8% | 232 | 55 | 59% | as 17, with the second Nightmare Apprentice |
| 15 | 218.5 | 2.1% | 239 | 58 | 57% | as 17, with the third |
| 14 | 220.5 | 1.6% | 243 | 66 | 64% | +2 Swordknight, +2 Coatl, +3 Nightmare Apprentice, -1 Terraforming, -1 One for One, -2 Bifrost |
| 13 | 220.9 | 1.5% | 249 | 65 | 58% | as 14, +1 Big-Winged Berfomet |
| 12 | 221.4 | 1.1% | 252 | 69 | 55% | as 13, with one Bifrost kept |
| 11 | 221.5 | 0.8% | 254 | 72 | 51% | as 13, with both Bifrost kept |
| 10 | 221.3 | 0.5% | 257 | 75 | 47% | as 13, with a third Bifrost |
| 9 | 221.0 | 0.5% | 260 | 77 | 41% | as 10, +1 Berfomet |
| 8 | 220.4 | 0.3% | 263 | 77 | 37% | as 9, +1 Comic Cat |
| 7 | 219.9 | 0.2% | 265 | 78 | 32% | as 9, +2 Comic Cat |

Best build of each deck size (any non-engine count):

| Cards | 40 | 41 | 42 | 43 | 44 | 45 | 46 | 47 | 48 | 49 |
|---|---|---|---|---|---|---|---|---|---|---|
| Value | 221.5 | 221.1 | 220.7 | 220.3 | 219.8 | 219.3 | 218.8 | 218.3 | 217.8 | 217.2 |
| Non-engine | 11 | 12 | 13 | 14 | 14 | 15 | 16 | 17 | 18 | 19 |
| Measured | 51% | 54% | 57% | 60% | 59% | 61% | 64% | 66% | 68% | 70% |

**What it suggests, and how far to trust it.**

- **The Chimera package is the gain**: Swordknight and Coatl at three, Nightmare
  Apprentice at three, Terraforming and One for One cut. 20 to 21 points over the
  imported list (200.0), at any non-engine count from 7 to 14.
- **40 cards.** Every card above 40 costs 0.4 to 0.6 points. Zach's ruling was that a
  larger deck "has to show its benefit"; counted per opening hand, none does. The
  margin is small, and the larger decks are the better measured ones.
- **The non-engine count is not decided.** From 7 to 14 the value moves by 1.6 points
  in 220, with builds a third to two thirds measured and a single hand's score moving
  5 to 25 points with the seed (finding 7). Above 14 it falls: 17 non-engine in 40
  cards is 7 points below the best. Keeping 17 costs least at 43 to 46 cards (218.7
  to 218.9).
- **The lower counts are likely undervalued.** A hand not yet scored is valued from
  the hands inside it, which is a floor, and the builds with fewer non-engine cards
  are the least measured (32 to 47%).
- **The 25 decides the non-engine count.** A full board scores about 250 and an Ash
  against it takes about 180 away, while an Ash kept in hand scores 25. At that rate
  the rule will always prefer engine. This is the weight Zach set, applied as ruled;
  it is the number to revisit if the lists it picks look wrong at the table.
- **Going first only** (ruled 2026-12-01), which is where non-engine cards are worth
  least.

### Why no second climb was run (2026-12-02)

A second climb on a short list (40 cards, the best build at each non-engine count from
7 to 16) was prepared and offered as a 21-hour run. Zach, 2026-12-02: "I don't think
we need 21 hours of analysis here, we should run a deeper investigation on how to
spend less compute based on all of hte informatio nwe know, I don't want to waste
compute on things we know are not going to be informative". What follows is that
investigation. It scored nothing: `scripts/climb_information.py` reads the 1,844 hands
already scored, and its output is
[climb_information_2026-12-02.txt](climb_information_2026-12-02.txt). The fourteen
lists it compares are in [climb_best_2026-12-02.json](climb_best_2026-12-02.json).

**1. Scoring the hands that are left would add about one point.** If every unscored
hand gained what scored hands with as many engine cards gained on average:

| List | Deals not yet scored | Hands not yet scored | Value added by scoring all of them | By the 1,500 likeliest (one night) |
|---|---|---|---|---|
| Imported | 53% | 15,186 | 2.7 | 2.3 |
| 17 non-engine | 43% | 9,259 | 2.0 | 1.8 |
| 14 non-engine | 36% | 9,802 | 0.9 | 0.8 |
| 11 non-engine | 49% | 14,350 | 1.1 | 0.8 |
| 7 non-engine | 68% | 15,510 | 1.0 | 0.4 |

"Measured 50%" read as if half the answer were missing. It is not: an unscored hand is
already valued from the hands inside it, and scoring it rarely adds much.

**2. Hands with four or five engine cards told us almost nothing.** A scored hand
against the best of the hands inside it:

| Engine cards in hand | Hands scored | Beat the hands inside it | Mean gain | Scored below them |
|---|---|---|---|---|
| 2 | 445 | 51% | 11.0 | 34% |
| 3 | 974 | 46% | 8.1 | 50% |
| 4 | 352 | 24% | 2.9 | 70% |
| 5 | 6 | 0% | 0.0 | 100% |

The 358 hands with four or five were 22% of the first climb and its slowest. Leaving
them all out changes no list's lead over the imported list by more than 1.6 points.
Leaving out the three-card hands as well does change it (the lead at 14 non-engine
falls from 20.6 to 13.7, at 7 from 19.9 to 6.2), so hands of up to three engine cards
are the ones worth scoring.

**3. The search is the limit, not the number of hands.** The same hand scored twice,
with two different decks behind it, lands a median of 15 points apart with three
engine cards (7 with two, 19 with four); some of that is the deck, the rest the
search. Half of the three-card hands scored below what their own two-card hands had
already reached. A three-card hand that gained 26 points over the hands inside it
gained 7 the second time. A list's deals are valued at few hands: 164 scored hands
decide half of every list's deals and 536 decide 80%, and a 15-point error in each of
them shows as 1 to 2 points in a list's value. Differences of a point or two between
lists are therefore below what this search can tell apart, however many hands it
scores.

**4. The non-engine count is set by the weight, not by measurement.** The best 40-card
list at each value of a non-engine card kept in hand:

| Points for a kept card | Best non-engine count | Within 1 point of it | Lead over the imported list |
|---|---|---|---|
| 15 | 7 (the fewest allowed) | 7 to 9 | 30.0 |
| 25 (as ruled) | 11 | 9 to 14 | 21.6 |
| 35 | 14 | 13 to 15 | 18.1 |
| 50 (a boss monster) | 17 | 17 | 18.0 |
| 75 | 19 (the most searched) | 19 | 22.0 |

The imported list's 17 is what the rule picks when a hand trap in hand is worth as
much as a boss monster on board.

**What is decided, on the hands already scored:** the Chimera package (Swordknight
and Coatl at three, Nightmare Apprentice in, Terraforming and One for One cut) leads
the imported list by 18 to 30 points at every weight tried; 40 cards.
**What is not, and is not a question for more scoring:** the non-engine count, which
follows from the weight Zach gives a card kept in hand.

**If more is scored, what would be worth it.** Not new hands. Scoring the 164 hands
that decide half of every list's deals a second time with another seed (about 50
minutes at the first climb's 19 seconds a hand) would measure the search's scatter
directly on the hands that matter. Hands with four or more engine cards should not
be scored at all.

**A limit found on the way.** A hand's score and its score after the Ash are each the
best known for that hand, and may come from two different lines (`HandTable.value`).
A player picks one line without knowing whether the Ash is coming, so every list's
value is somewhat optimistic. Not measured how much; it has been so since the first
climb.

### Skull Meister as Chimera Fusion material (2026-12-02)

Zach, 2026-12-02: "DId we also consider the impact of non engine like skull meister
which is a fiend and increases odds of chimera fusion resolving". It had not been:
every non-engine card in every scored hand was Ash Blossom (Zombie) or Ghost Ogre
(Psychic), and Chimera Fusion needs "a Beast or Fiend monster" among its materials
(card texts in `cards.cdb`).

**The test.** The 60 likeliest hands of the 11-non-engine list that hold a non-engine
card and were scored in the first climb (10.5% of that list's deals), scored again on
the same decks with the same settings and one Ash Blossom swapped for Skull Meister.
24 minutes on four workers. Every hand:
[skull_meister_swap_2026-12-02.txt](skull_meister_swap_2026-12-02.txt); raw results
and the two scripts that chose and compared the hands:
[skull_meister_swap_2026-12-02.tar.gz](skull_meister_swap_2026-12-02.tar.gz).

| | Ash Blossom | Skull Meister |
|---|---|---|
| A Chimera Fusion Monster on the final board | 54 of 60 | 55 of 60 |
| Score, mean change | | -3.0 (higher in 25, same in 10, lower in 25) |
| Score after one Ash, mean change | | -4.8 (higher in 16, same in 21, lower in 23) |
| Value, weighted by deal share | | -4.1, standard error 3.3 |

Skull Meister left the hand in 31 of the 60 and was in the Graveyard or banished at
the end in 30 of those. Where it left the hand, the score after the Ash was 8.2 lower
on average.

**What it says.** No gain on these hands, and a gain of more than about 3 points is
unlikely. In this list the fusion already resolves in nine hands out of ten; its own
Beast and Fiend monsters (Funny Dark Rabbit, Comic Cat, Gazelle, Evil Box, Big-Winged
Berfomet) are enough. Of the five hands that ended without one with Skull Meister,
four were Toon World hands holding no Chimera card (Toon World alone, with Bifrost,
with Rabbit, with both).

**What it does not say.**

- Nothing about the imported list, which runs one copy of each Chimera card and
  resolves the fusion less often. Not tested.
- The likeliest hands hold two or three engine cards. Hands of one Illusion and four
  non-engine cards are in the sample (Swordknight, Coatl, Nightmare Apprentice alone:
  +25, -5, +10), but rarer hands are not.
- One search a hand: single hands moved by up to 115 points either way on the swap,
  which is the search's scatter, not the card.
- Skull Meister's own effect on the opponent's turn is not played; it scores 25 in
  hand like any other non-engine card. The two Kuribohs were not tested.

### A second Chimera Fusion (2026-12-02, stopped early)

Zach, 2026-12-02, on the one copy in every list above: "I find the 1 chimera fusion
suspicious, isn't it one of the best cards?" Two things were found.

**From the hands already scored.** Opening Chimera Fusion instead of a hand trap is
worse on average: -23.9 over 155 scored pairs of hands, worse in 85% of them (Mirror
Swordknight +37.8, Cornfield Coatl +32.1, Nightmare Apprentice +28.0, Funny Dark
Rabbit +9.9). The deck fetches it: Gazelle and Big-Winged Berfomet each add it from the
Deck when summoned, Swordknight summons either from the Deck, and it returns itself
from the Graveyard once a turn.

**What had never been measured.** No hand had been scored with a second copy left in
the Deck, and the comparison assumed such a copy is worth nothing (`deck_copies`). The
"-2 to -5 for a second copy" behind the one-copy lists was inferred.

**The test** (the 14-non-engine list's hands on their own decks, one non-engine card in
the Deck swapped for a second Chimera Fusion; against Ash only; stopped at 58 of 96
hands to save the laptop's battery).
[second_chimera_fusion_2026-12-02.txt](second_chimera_fusion_2026-12-02.txt), raw
results and scripts in
[second_chimera_fusion_2026-12-02.tar.gz](second_chimera_fusion_2026-12-02.tar.gz).

| Hands | Scored | Change in value | Standard error |
|---|---|---|---|
| Not holding Chimera Fusion: one copy in the Deck, then two | 47 | -0.4 | 1.6 |
| Holding one: none left in the Deck, then one | 11 | +9.0 | 6.7 |

A second copy in the Deck changes nothing for a hand that does not hold one, so that
part of the assumption holds. Opening one with a spare behind it looks better than
assumed, on 11 hands. Put together, a second copy in place of a non-engine card moves
from -2.1 to about -0.4: even, before any credit for going around Effect Veiler and
Infinite Impermanence, which is tested in the hand-trap run below.

## The opponent's eight hand traps (opened 2026-12-02)

Zach, 2026-12-02, widened the question from one Ash Blossom to "all of the major
handtraps people are using": "3x mulcharmy fuwalos, 1x droll, 3x ghost ogre, 2x each
of skull meister, veiler, and infinite impermanence", Ash Blossom still in, Nibiru
added, tested as "opponent hands of 0-4 handtraps of different combinations", with the
opponent interacting "at the best moment". On Fuwalos: "our goal will be as few draws
as possible, and with each charmy draw we should assume there's a 50% chance to draw
another hand trap". The lists go "back to the drawing board": the 14-non-engine list
above was chosen against one Ash and is one candidate, not the answer. He signed off
two stages only: build, and a pilot. "I don't want to run the full investigation until
we sign off since there are way too many variables to do things the full exhaustive
way".

**Checked in the engine** (`tests/integration/test_hand_trap_interactions.py`, 23
checks against the card texts): our Ash Blossom negates their Fuwalos; Fuwalos draws
for a summon from the Deck or the Extra Deck and not for a Normal Summon; Ghost Ogre on
Toon World's search destroys it and the search is lost, unless Toon Bookmark is
banished from the Graveyard in its place; Ghost Ogre is not offered when Toon World is
activated from the hand; Ghost Ogre on Gazelle destroys it and the search still
resolves; Veiler and Impermanence negate a monster, are not offered against Chimera
Fusion fused from the hand, and are dodged through Toon World's banish; Droll, Skull
Meister and Nibiru (after the fifth summon) as written; Mind Scan naming Ash Blossom
lets a search through it.

**Built** (`src/ygo_combo/search/policy_search.py`, `scripts/score_hand_traps.py`,
`tests/integration/test_hand_trap_search.py`):

- The opponent can hold several hand traps. Each one offered at each of their chances
  to respond is an offer; a line can take several, one per chance to respond.
- The opponent's own choices are theirs: the search tries every target a card could
  pick and keeps the one that leaves us worst off.
- While an opponent's card is on the Chain, our chances to respond are decisions of
  the line (our Ash Blossom against their Fuwalos, Coatl against a targeting card).
- A card name the engine asks us to declare (Mind Scan) is chosen from the hand traps
  the opponent still holds; before, such a line was dropped.
- Cards the opponent draws are counted, and the search can be charged for each.
- Scores against one hand trap can differ from earlier runs for these reasons.

**The pilot** (12 hands on the 14-non-engine list's deck, every card alone, three
seeds per search; 18 minutes on four workers). Results:
[hand_trap_pilot_2026-12-02.txt](hand_trap_pilot_2026-12-02.txt), raw
[hand_trap_pilot_2026-12-02.json](hand_trap_pilot_2026-12-02.json). Scores are board
plus kept cards. "Blind": the hand's best line, hit by the card at its worst point.
"Aware": the best of the hand's three lines after each is hit, as if the player knew
the card and picked the line that stands up to it.

| Card | Mean score lost, blind | Aware | Chances to use it per line |
|---|---|---|---|
| Ash Blossom | 199 | 195 | 9 |
| Effect Veiler | 189 | 181 | 29 |
| Infinite Impermanence | 188 | 180 | 30 |
| Nibiru | 186 | 129 | 16 |
| Ghost Ogre | 169 | 152 | 8 |
| Droll & Lock Bird | 165 | 138 | 5 |
| Skull Meister | 82 | 47 | 1 |

(Mean over the 12 hands, from a mean of 298 with no hand trap.)

- **Every card but Skull Meister takes most of the board from a one- or two-card
  hand.** Ash, Veiler and Impermanence land on the starter and there is no second line
  to choose; Nibiru, Droll and Ghost Ogre leave more when the player picks another
  line.
- **Veiler and Impermanence did the same thing**: the same result on 10 of the 12
  hands and within 10 points on the other two.
- **Chimera Fusion in hand did not dodge anything here.** With Swordknight and Chimera
  Fusion the opponent negates Gazelle when it arrives and there is no second monster
  to fuse with. The dodge needs two monsters as well as the Spell, which is a
  three-card hand; none was in the pilot.
- **Fuwalos.** A full line gives 3 to 6 draws. Holding an Ash Blossom, the player
  spends it and keeps the line (0 draws in 9 of the 10 hands that held one). Without
  one, Rabbit alone stopped at 175 with no draws, against 290 and 6 draws when draws
  were free.
- **One search of a hand cannot be trusted.** The same search from three seeds, same
  hand and deck, differed by a median of 33 points and up to 135 (Rabbit with its own
  line: 205, 290, 225). Taking the best of three raised the hand's score by 20 points
  on average over the first seed alone.

**Not captured.** Playing around is only the choice among three lines found without
knowing the card. Mind Scan naming a hand trap on purpose, or sequencing a line to bait
a card, is not searched for. Combinations of cards were not run. The Fuwalos price per
draw (25 here) is a placeholder, not yet derived from the damage of an extra hand trap.

**Cost.** 318 seconds of one process per hand as run: the lines from three seeds 104,
Veiler and Impermanence 110, Fuwalos 68, the other five cards 36. The 205 one- and
two-card hands would take about 4.5 hours on four workers as run, and about 2.8 hours
with Veiler and Impermanence scored once and Fuwalos at one price.

**What the pilot changes about the deck question** (2026-12-02). The lists above were
ranked on the board they reach when nothing, or one Ash a third of the time, stops
them. With eight hand traps in the opponent's deck (three Ash, three Fuwalos, three
Ghost Ogre, two each of Skull Meister, Veiler and Impermanence, one Droll, one Nibiru:
17 in 40) they hold none in 5% of games and two or more in 72%. What decides games is
what is left after one or two hits, and the levers are different: a second line in
hand; cards that blunt one hand trap (Bookmark against Ghost Ogre, Chimera Fusion
against Veiler and Impermanence, our Ash against Fuwalos, Mind Scan); and the hand
traps kept in hand, which may point back to more non-engine cards. Counting the cards
that scored a board alone (Swordknight, Coatl, Nightmare Apprentice, Bookmark, Rabbit,
One for One, Table of Contents, Comic Cat, Terraforming, Toon World, Bifrost), the
imported list opens two or more in 63% of hands and the 14-non-engine list in 76%.
Zach: "we should test a few different hypotheses and not assume the previous list you
just gave me is hte optimal based on these new conditions".

**The run started 2026-12-02 12:11** (unattended, eight workers; Zach: "I want max
throughput in my absence"). 73 hands in five groups, three seeds each; every card but
Impermanence and Fuwalos alone on every hand unless noted. Inputs:
[hand_trap_run_2026-12-02_inputs.tar.gz](hand_trap_run_2026-12-02_inputs.tar.gz);
results go to `results/toon_chimera_hand_traps/` (`g*.json`, a `.done` file per
finished group, `run_2026-12-02.log`). The same launcher run again skips finished
groups. It finished at 13:22; "The run, read" below.

| Group | Hands | Deck | Question |
|---|---|---|---|
| `g3_second_line` | 14 | 14-non-engine list | One starter against two and three, hit by one card and then a second (Ash+Veiler, Ash+Ghost Ogre, Veiler+Ghost Ogre, Ash+Nibiru) |
| `g1_fusion` | 24 | 14-non-engine list with a second Chimera Fusion | Twelve pairs of monsters with Chimera Fusion, and with a hand trap in its place |
| `g3_second_line_imported` | 10 | imported list | The second-line hands that list can open, same cards and pairs |
| `g2_fetchers` | 20 | imported list | Rabbit, Toon World, Swordknight and Coatl alone and with Terraforming, Bifrost, Bookmark or Table of Contents |
| `g4_fuwalos` | 5 | 14-non-engine list | Hands with no Ash to answer Fuwalos, at 0, 25 and 50 a draw; and Nibiru |

Two cards are used one after the other, each at its worst point, in the worse of the
two orders (`--pairs`): not a search over every way of timing the two together.

### The run, read (2026-12-02)

All 73 hands finished in 71 minutes on eight workers; none failed. Every hand's
numbers: [hand_trap_run_2026-12-02.txt](hand_trap_run_2026-12-02.txt), printed by
`scripts/read_hand_trap_run.py`. Raw results and the log:
[hand_trap_run_2026-12-02_results.tar.gz](hand_trap_run_2026-12-02_results.tar.gz).

**How to read the tables.** Every score in the result files includes 25 for each
non-engine card still in hand, so one starter and four hand traps score 100 before a
card is played. The groups compare hands holding different numbers of hand traps, so
the tables here give the **board alone**: the score with the kept cards taken out.
Unless a row says "aware", a number is "blind" as in the pilot: the hand's best line,
hit at its worst point. Each is a mean over the hands of its row.

**`g3_second_line`: does a second or third starter keep the board?** 14-non-engine
list.

| Hands | No hand trap | Ash | Veiler | Ghost Ogre | Droll | Skull Meister | Nibiru | Two cards, the four pairs |
|---|---|---|---|---|---|---|---|---|
| One starter (4) | 241 | 16 | 20 | 68 | 44 | 180 | 28 | 16 |
| Two starters (8) | 251 | 41 | 44 | 140 | 91 | 176 | 78 | 23 to 37 |
| Three starters (2) | 275 | 65 | 90 | 152 | 95 | 218 | 70 | 15 to 55 |

- As measured, a second starter does not keep the board against Ash or Veiler, and
  roughly doubles what is left after Ghost Ogre, Droll and Nibiru. Two hand traps one
  after the other leave 55 or less on 13 of the 14 hands.
- **Rabbit, Swordknight and Coatl are not second lines for each other.** Each goes
  through the one Normal Summon: Rabbit and Swordknight are Normal Summoned, and Coatl
  adds a monster that then needs it (card texts in `cards.cdb`). The end boards show
  it: after Ash on Swordknight, Rabbit is still in hand and the field is empty. Three
  of the eight two-starter hands are pairs of these.
- Where the second card does not need the Normal Summon (Apprentice, Toon World, Table
  of Contents: five two-starter hands and both three-starter hands) the numbers are
  not to be trusted as the hand's real answer. See "What the run cannot say" below.

**`g1_fusion`: does Chimera Fusion, held with two monsters, blunt hand traps?** Twelve
pairs of monsters, each with Chimera Fusion as the third card and with a Ghost Ogre in
its place; 14-non-engine list with a second Chimera Fusion.

| | No hand trap | Ash | Veiler | Ghost Ogre | Droll | Skull Meister | Nibiru |
|---|---|---|---|---|---|---|---|
| With Chimera Fusion | 241 | 60 | 91 | 110 | 98 | 156 | 46 |
| Hand trap in its place | 245 | 15 | 19 | 46 | 66 | 172 | 48 |
| With Chimera Fusion, aware | | 98 | 155 | 158 | 122 | 198 | 98 |
| Hand trap in its place, aware | | 21 | 25 | 49 | 78 | 180 | 83 |
| Pairs where Chimera Fusion is higher / lower | 5 / 5 | 7 / 1 | 10 / 2 | 9 / 2 | 7 / 3 | 5 / 6 | 6 / 5 |

- Yes against Ash, Veiler and Ghost Ogre; nothing measurable against Droll, Skull
  Meister or Nibiru; nothing lost with no hand trap. The pilot saw no dodge because its
  hands held one monster.
- The hand trap it replaces counts 25 as a kept card, so under the value rule the gain
  is about 45 against Veiler and the cost about 25 when the opponent holds nothing.
- Holding it is not enough: on the three Swordknight hands the best line loses
  everything to Ash (board 10, Chimera Fusion left in hand) while another line of the
  same hand keeps 75 to 95.
- These hands were chosen so the card is live. By counting, five cards hold Chimera
  Fusion and two of the seven monsters tested (15 cards in 40) in 6.3% of hands with
  one copy and 12.1% with two. The second copy changes about one hand in 17 and takes
  a non-engine slot.

**`g3_second_line_imported`: do the same hands behave differently on the imported
list?** The ten hands of `g3_second_line` that list can open. Mean difference in
board left, imported list less 14-non-engine list:

| No hand trap | Ash | Veiler | Ghost Ogre | Droll | Skull Meister | Nibiru | The four pairs |
|---|---|---|---|---|---|---|---|
| +2 | −1 | +5 | −12 | −20 | −17 | −16 | 0 to +10 |

- No. Every difference is inside the scatter between seeds, and the hands split evenly
  on which list is higher. The lists differ in which hands they open, not in what a
  hand does once opened. If that holds more widely, a hand needs scoring once and
  lists can be compared by counting how often each opens it.
- Single numbers after a hand trap are not repeatable: Swordknight with Coatl kept 230
  after Ghost Ogre on one list and 20 on the other, Table of Contents with Coatl 205
  and 85 after Nibiru. The decks differ, so this is not a clean repeat, but nothing in
  them explains gaps that size.

**`g2_fetchers`: is a card that fetches Toon World a second line?** Rabbit, Toon
World, Swordknight and Coatl, each alone and with one fetcher; imported list.

| Held with | No hand trap | Ash | Veiler | Ghost Ogre | Droll | Skull Meister | Nibiru |
|---|---|---|---|---|---|---|---|
| Nothing | 206 | 8 | 12 | 12 | 36 | 132 | 50 |
| Terraforming | 219 | 40 | 66 | 105 | 34 | 174 | 69 |
| Rainbow Bridge Bifrost | 215 | 34 | 52 | 98 | 34 | 170 | 65 |
| Toon Bookmark | 241 | 40 | 54 | 64 | 15 | 134 | 58 |
| Toon Table of Contents | 234 | 49 | 65 | 89 | 34 | 168 | 52 |

- Yes, a small one: higher than the starter alone on all four starters against Veiler,
  and on three or four against Ash and against Ghost Ogre.
- Nothing against Droll. All four add a card from the Deck, which Droll stops.
- The four cannot be told apart on four starters each. Bookmark saving Toon World from
  Ghost Ogre does not show as an edge over Terraforming.
- Toon World by itself made a board of 105 here (130 is the best known), so the second
  line a fetcher gives is worth that at most. The answers found reached a third to a
  half of it after Ash.

**`g4_fuwalos`: what does Fuwalos cost a hand with no Ash to answer it?** Board alone
and the cards the opponent drew, at each price charged for a draw; 14-non-engine list.

| Hand | No Fuwalos | Draws free | 25 a draw | 50 a draw |
|---|---|---|---|---|
| Coatl | 215 | 215, 3 draws | 210, 2 | 210, 2 |
| Nightmare Apprentice | 260 | 260, 3 | 250, 3 | 205, 2 |
| Rabbit, Swordknight | 285 | 285, 4 | 220, 3 | 110, 0 |
| Swordknight, Nightmare Apprentice | 275 | 250, 3 | 270, 3 | 200, 2 |
| Rabbit, Toon World | 160 | 160, 3 | 135, 0 | 75, 0 |

- A full line gives the opponent 3 or 4 cards. Boards of 200 to 210 exist for 2. With
  no card drawn the boards are 75 to 135.
- The price decides which the search takes, and neither price was derived. From this
  run, one hand trap drawn at random from the opponent's 14 that are not Fuwalos
  (Veiler and Impermanence as one card) costs 130 to 185 of the board when it lands at
  the start of a line. At Zach's 50% a draw that is 65 to 90 a draw, and an upper
  bound, since a card drawn late has less left to stop. So 50 is nearer than 25, and
  at 50 two of the five hands already stop at no draws.
- Nibiru on these hands: 25 to 55 left on four of them; never offered on Rabbit with
  Toon World, whose line makes fewer than five summons.

**What the run cannot say: the player's answer is searched far less than the opening.**
A hand's opening is nine searches of 1,800 lines (three known lines, three seeds).
After a hand trap the player's answer gets 24 lines at each point tried and 200 at the
three worst, steered only by the line that was hit (`--trap-iterations 20,10`,
`--screen 6,4`). The opponent then takes the point where the answer found is worst, so
a short search biases every number after a hand trap downward, and most where the
answer is a long new line: the second starter and the fetcher.

- Rabbit with Nightmare Apprentice: Ash lands on Apprentice's search and the answer
  found is a board of 35, Rabbit sent to the Graveyard for a Link Monster with its own
  effect unused. Rabbit alone makes 215 in the same group, and that Ash does nothing
  to it. This is an inference from the result file, not a measurement. (Measured that
  evening and wrong: the line discards Rabbit to Special Summon Apprentice. See "Steps
  1 and 2, run".)
- The two lists' unrepeatable single numbers and the fetchers reaching a third of the
  Toon World line, above.
- The opening falls short too: Rabbit with Toon World scored 130 and 145 with no hand
  trap on the two lists, Rabbit alone 215. Seeds of one search differed by a median of
  28 to 55 points and up to 225 across the five groups.

So the numbers after a hand trap are lower bounds, and how low is not measured.
(Measured that evening: the blind numbers do not rise under six times the answer
search, and they are not strictly lower bounds, since the opponent's choice of point
is searched short as well. See "Steps 1 and 2, run".) The
Chimera Fusion result is the least exposed, since fusing from the hand is a short
answer, but its comparison hands with Nightmare Apprentice are exposed.

**What it adds up to.**

1. As measured, one Ash, Veiler or Impermanence takes nearly all of the board from
   most hands tested, and two hand traps take nearly all of it from every hand tested.
   The opponent holds two or more in 72% of games. If the lower bounds are near the
   truth, the differences in board between lists apply to a minority of games, and
   what a list keeps in hand counts for more than was assumed: the weight of a kept
   card, which is still a choice and not a measurement.
2. Levers, by measured effect: Chimera Fusion with two monsters (large, rare); a way
   to Toon World beside a starter (small, capped by what Toon World alone is worth,
   nothing against Droll); a second starter among Rabbit, Swordknight and Coatl
   (nothing). A second card that does not need the Normal Summon is not measured.
3. A hand behaves the same whichever list it came from, so lists can be compared by
   counting once hands are scored.
4. Nothing here ranks the lists. The 14-non-engine list is still one candidate.

**Cost.** Seconds of one process a hand, by group: 443 and 383 with the four pairs,
386 and 335 without, 214 for the Fuwalos hands (three prices, two cards). 73 hands in
71 minutes on eight workers.

**Extenders (Zach, 2026-12-02, on reading the run).** "it looks like we need more
extenders, cards like multiple copies of chimera fusion, one for one, terraforming,
apprentice, etc., have we been considering all of these options? Thats the poitn of
this analysis is to look at ideal deck building". And, on the point that a fetcher
stopped by the same hand trap is worth less than a card another hand trap has to
answer: "not all extenders are equal, thats part of what this is looking ofr".

Where each stands:

| Card | Copies the build space allows | Imported list | 14-non-engine list | Against the eight hand traps |
|---|---|---|---|---|
| Chimera Fusion | 1 to 3 | 1 | 1 | Two copies tested (`g1_fusion`): helps, held with two monsters. Three not tested |
| Nightmare Apprentice | 0 to 3 | 0 | 3 | In `g3_second_line`, where the answer search fell short on it. Not measured |
| Rainbow Bridge Bifrost | 0 to 3 | 2 | 0 | Tested (`g2_fetchers`): a small second line |
| Terraforming | 0 or 1 (Limited) | 1 | 0 | Tested (`g2_fetchers`): a small second line |
| One for One | 0 or 1 (Limited) | 1 | 0 | Not tested |
| Toon Bookmark, Toon Table of Contents | 1 each (Limited) | 1 each | 1 each | Tested (`g2_fetchers`): a small second line |

All of them were in the build space the climb searched, but the climb ranked builds
against one Ash Blossom a third of the time, where a card that is only a second play
looks like a wasted slot. It cut Terraforming, One for One and Bifrost from its leading
lists on that basis. Under the eight hand traps that basis is gone, so those cuts are
not findings. No card from outside the build space has been considered; any would have
to be named by Zach and looked up, not recalled.

**Droll & Lock Bird (Zach, 2026-12-02).** "I wouldn't dwell too much on droll it's at
1x in decks and kind of a silver bullet for this deck, I think we should probably just
acknoweldge we can't play around it in a lot of scenarios which is fine." So Droll
stays in the opponent's deck at one copy and what it does is counted, but no card and
no list is judged on how it fares against Droll.

**Built for the next step, nothing scored with it** (2026-12-02).
`PolicySearch.worst_interruption` takes `helpers`: the hand's other searches also look
for the player's answer at every point, and the player takes the best answer found.
`scripts/score_hand_traps.py --answer-with all` uses it, and every hand's result now
records how its answers were searched. The default is unchanged, so earlier results
are reproduced by the same commands.

**Next (2026-12-02).** Zach signed off steps 1 and 2: "go ahead with steps 1 and 2
after we handoff and do in a fresh session and save all of our work and analysis".
Steps 3 and 4 are proposed and not ruled. Steps 1 and 2 were run that evening: see
"Steps 1 and 2, run" below. Decks, hands and
the launcher for both are in
[hand_trap_next_inputs_2026-12-02.tar.gz](hand_trap_next_inputs_2026-12-02.tar.gz)
and unpacked in `results/toon_chimera_hand_traps/` (`run_2026-12-02b.sh 1`, then
`run_2026-12-02b.sh 2 "<answer options>"` once step 1 says which answer search to
use).

1. Test the answer search: the seven hands of `g3_second_line` whose second card does
   not need the Normal Summon and one that does, against Ash, Veiler and Ghost Ogre,
   with the answer given the opening's 1,800 lines and searched under every known line
   (`--trap-iterations 30,60 --answer-with all`). About 20 minutes; to be timed on one
   hand first. If the boards after a hit rise, the second-line and fetcher results
   above are replaced; if not, they stand. Extenders are exactly what a short answer
   search undervalues, so this comes first.
2. The extenders not yet measured, with whichever answer search step 1 supports, 21
   hands: One for One alone and beside Rabbit, Swordknight, Coatl, Apprentice and Toon
   World (14-non-engine list with One for One in place of Effect Veiler); those five
   alone, and Apprentice beside Coatl and Toon World (step 1 covers it beside Rabbit
   and Swordknight); four pairs of monsters with two Chimera Fusion and with one
   (14-non-engine list with three Chimera Fusion). About 20 to 30 minutes at the
   default answer search. If step 1 says the answer needs the full search, the time is
   not known and is to be measured and put to Zach before step 2 starts.
3. With no engine: count, for each candidate list, how often it opens each kind of
   hand (one starter; two that share the Normal Summon; a starter with each kind of
   extender; Chimera Fusion with two monsters) against how many hand traps the
   opponent holds, across one to three Chimera Fusion, none to three Apprentice and
   Bifrost, and Terraforming and One for One at none or one. With the hand scores in
   hand that is a first ranking of lists under the eight hand traps.
4. Fuwalos again at a derived price, on the same five hands. About five minutes.

Not proposed: the 205 one- and two-card hands. The run answered its questions on 73.

### Steps 1 and 2, run (2026-12-02, evening)

Zach, before leaving the computer: "start everything when its ready I'll trust you to
direct I'll be away from computer for about an hour to 90 minutes". Run on that
sentence: step 1; two controls for it that the plan did not have; step 2 at the
default answer search; step 2 again with the answer searched under every known line.
The controls and the second pass of step 2 are my choices under it, not rulings.

Every table: [hand_trap_steps_2026-12-02.txt](hand_trap_steps_2026-12-02.txt). Raw
results, logs, hands, decks and launchers:
[hand_trap_steps_2026-12-02_results.tar.gz](hand_trap_steps_2026-12-02_results.tar.gz).
Numbers are the board alone, blind / aware, as in the section above.

**Step 1: does a fuller answer search raise the boards after a hand trap?** The eight
hands against Ash, Veiler and Ghost Ogre on the 14-non-engine list, scored three
times. Only the answer search differs: the openings are identical in the three files
(checked line by line). Means over the eight hands:

| Answer search | Ash | Veiler | Ghost Ogre | Seconds a hand |
|---|---|---|---|---|
| The default: the search that found the line, 200 lines (`s1_control_default`) | 75 / 82 | 74 / 81 | 126 / 154 | 306 |
| Every known line, 200 lines (`s1_all_default`) | 63 / 82 | 62 / 88 | 121 / 153 | 732 |
| Every known line, 1,800 lines: step 1 as planned (`s1_answer_test`) | 65 / 102 | 66 / 116 | 122 / 164 | 1,818 |

- **Blind does not rise.** The plan's test was "if the boards after a hit rise, the
  second-line and fetcher results above are replaced; if not, they stand". On the
  blind numbers, which are the ones those results were stated in, they stand. Hand by
  hand, step 1 against the default: higher on four and lower on one against Ash, two
  and two against Veiler, two and two against Ghost Ogre; no rise above 35.
- **Rabbit with Swordknight, the hand whose two starters share the Normal Summon,
  keeps 5 / 10 after Ash under all three.** That finding holds at six times the search.
- **Aware rises with the 1,800 lines, on the hands of three starters.** Between the
  two searches under every known line, Rabbit, Swordknight and Apprentice goes from
  100 to 250 after Ash and from 130 to 230 after Veiler, and Rabbit, Coatl and Toon
  World from 105 to 180 after Veiler. (The default has the first of these hands at 270
  and 190; see the number that fell, below.) On the six hands of two engine cards
  the 200-line search under every known line is within 20 of the 1,800-line one after
  Ash on every hand and within 30 after Veiler, and it is where the gain over the
  default comes from: Rabbit with Apprentice 35 to 105 after Ash, Table of Contents
  with Coatl 30 to 65.
- **One number fell, and it shows the numbers are not lower bounds.** Rabbit,
  Swordknight and Apprentice kept 270 after Ash at the default and 95 under both
  fuller searches, on the same opening line. The default's opponent used Ash on Toon
  World after 37 actions; the fuller searches found Mirror Swordknight after 58. The
  opponent gives the full search only to the three points whose 24-line first pass
  came out worst (`--screen 6,4`, `--keep 3`), so points where a short answer is
  falsely poor can crowd out the point that is really worst. A number after a hand
  trap is short on the player's side and on the opponent's, and either can be the
  larger. This corrects "lower bounds" in the section above.
- **The hand that prompted step 1 was misread.** Rabbit with Nightmare Apprentice,
  35 after Ash: the earlier section inferred that Rabbit sat unused and the answer
  search missed its line. Replayed, the best line Special Summons Apprentice by
  discarding Rabbit ("You can Special Summon this card (from your hand) by discarding
  1 card", `cards.cdb`). Ash on Apprentice's search then leaves a hand of hand traps,
  and five searches of 1,800 lines from that point all end with one monster from the
  Extra Deck and nothing else (`diag_answer_2026-12-02.py` in the results archive). The
  35 is that line's real board. The search discards Rabbit because the score counts 25
  for every hand trap kept and nothing for a starter the line does not need, so the
  kept-card weight, still a choice, decides which card pays a cost.
- A line made to pay with Ghost Ogre and then play the Rabbit line makes 265 with no
  hand trap. The opponent then holds Ash for Rabbit and it keeps 55 (200-line answers
  under every known line; one hand, one diagnostic, `diag_sequenced_2026-12-02.py` in
  the results archive). The best
  measured for this hand after Ash is 105, aware, on the line that Normal Summons
  Rabbit first.
- **Why single numbers did not repeat between runs.** With the same hand, deck and
  seeds, the opening found depends on the list of cards the opponent holds: this
  hand's unaided search reached 360, 235 and 180 in `g3_second_line` (six cards and
  four pairs) and 325, 315 and 220 here (three cards). Why is not established. With
  the options the same a hand repeats exactly: this hand was scored twice at the step 1
  settings and every number matched. So hands are comparable only inside files scored
  with the same options, and the plan's comparison of step 1 with `g3_second_line`
  was not clean. The controls exist for that reason.

**Cost of step 1.** Eight hands in 60 minutes on eight workers, 711 to 3,572 seconds a
hand, against an estimate of 20 minutes. Per hand, against three cards, the 1,800-line
search under every known line is six times the default and the 200-line one 2.4 times.

**What step 1 supports for step 2.** The default for blind numbers. Every known line
at 200 lines for aware numbers on hands of one or two engine cards, which all of step
2's are. The 1,800 lines only for hands of three starters, of which step 2 has none.
Step 2 was run both ways.

**Step 2 at the default answer search** (21 hands in 32 minutes). Droll is in the
files and left out here, as ruled. Where aware is below blind, the line taken was
chosen on the total and keeps more hand traps.

One for One beside each starter (`s2_one_for_one`; 14-non-engine list with One for One
in place of Effect Veiler). The starters alone are from `s2_apprentice` on the
14-non-engine list, so the two decks differ by that card.

| Hand | No hand trap | Ash | Veiler | Ghost Ogre | Skull Meister | Nibiru |
|---|---|---|---|---|---|---|
| One for One alone | 160 | 0 / 0 | 5 / 35 | 10 / 0 | 160 / 160 | 15 / 105 |
| Rabbit | 215 | 5 / 5 | 5 / 5 | 20 / 100 | 60 / 140 | 5 / 140 |
| Rabbit, One for One | 215 | 35 / 100 | 35 / 125 | 20 / 20 | 160 / 190 | 35 / 35 |
| Swordknight | 240 | 10 / 10 | 15 / 15 | 10 / 10 | 240 / 240 | 35 / 35 |
| Swordknight, One for One | 285 | 55 / 90 | 135 / 95 | 215 / 215 | 215 / 210 | 110 / 110 |
| Coatl | 250 | 15 / 10 | 25 / 25 | 20 / 20 | 230 / 230 | 35 / 45 |
| Coatl, One for One | 280 | 105 / 105 | 95 / 105 | 135 / 230 | 250 / 250 | 45 / 75 |
| Nightmare Apprentice | 260 | 35 / 35 | 35 / 35 | 220 / 220 | 190 / 190 | 35 / 75 |
| Nightmare Apprentice, One for One | 265 | 35 / 35 | 35 / 45 | 220 / 220 | 190 / 190 | 35 / 55 |
| Toon World | 120 | 0 / 0 | 5 / 70 | 0 / 0 | 120 / 120 | 5 / 100 |
| Toon World, One for One | 120 | 70 / 70 | 35 / 105 | 35 / 55 | 120 / 120 | 35 / 135 |
| Mean of the five alone | 217 | 13 / 12 | 17 / 30 | 54 / 70 | 168 / 184 | 23 / 79 |
| Mean of the five with One for One | 233 | 60 / 80 | 67 / 95 | 125 / 148 | 187 / 192 | 52 / 82 |

- **One for One is a starter by itself when the hand holds a monster to send**, and
  Ash Blossom and Ghost Ogre are monsters: 160 with nothing else. It Special Summons
  Comic Cat (Level 1) from the Deck, which Tributes a monster to bring out one that
  mentions Toon World (card texts in `cards.cdb`).
- **As a second card it is a second line of the fetchers' size.** Blind, the five
  starters go from 13 to 60 after Ash, 17 to 67 after Veiler and 54 to 125 after Ghost
  Ogre; higher on four of five against Ash and Veiler and on three against Ghost Ogre.
  On the four starters `g2_fetchers` used it takes them from 8 to 66 after Ash, 12 to
  75 after Veiler and 12 to 101 after Ghost Ogre, where Terraforming took them from 8
  to 40, 12 to 66 and 12 to 105 on the imported list. Different lists, so not a clean
  comparison, and One for One is Limited to one copy.
- It adds nothing beside Nightmare Apprentice.

Nightmare Apprentice beside a starter (`s2_apprentice`, and the default control of
step 1 for the two hands it covers, which faced three cards and not six):

| Hand | No hand trap | Ash | Veiler | Ghost Ogre |
|---|---|---|---|---|
| Nightmare Apprentice alone | 260 | 35 / 35 | 35 / 35 | 220 / 220 |
| Coatl, Apprentice | 260 | 55 / 55 | 55 / 85 | 230 / 230 |
| Toon World, Apprentice | 295 | 75 / 55 | 55 / 70 | 230 / 230 |
| Rabbit, Apprentice | 260 | 35 / 35 | 35 / 55 | 230 / 205 |
| Swordknight, Apprentice | 250 | 25 / 45 | 45 / 75 | 230 / 230 |

- **Apprentice is a starter of its own that Ghost Ogre does not stop** (260, and 220
  after Ghost Ogre, where Rabbit, Swordknight, Coatl and Toon World alone keep 0 to
  20), and it takes no Normal Summon.
- **As a second card against Ash or Veiler it adds little at the default**: the pair
  keeps 25 to 75 where Apprentice alone keeps 35. With the answer searched under every
  known line Rabbit with Apprentice reaches 105, aware (step 1). Its Special Summon
  costs a card from the hand, and the opponent can hold the hand trap for the other
  starter.

A second Chimera Fusion in the hand (`s2_third_fusion`; 14-non-engine list with three
copies). Four pairs of monsters, each with two copies and with one copy and an Ash
Blossom in the second's place. Means over the four pairs:

| | No hand trap | Ash | Veiler | Ghost Ogre | Skull Meister | Nibiru |
|---|---|---|---|---|---|---|
| Two copies in hand | 262 | 59 / 96 | 120 / 188 | 184 / 186 | 158 / 202 | 62 / 88 |
| One copy, Ash Blossom in the second's place | 244 | 50 / 102 | 85 / 136 | 142 / 208 | 175 / 201 | 45 / 95 |
| Pairs where two copies are higher / lower, blind | 3 / 1 | 2 / 1 | 3 / 1 | 3 / 1 | 1 / 3 | 3 / 1 |

- **Holding a second copy shows nothing clear.** Blind leans its way and aware does
  not; single pairs differ by more than the means do (Swordknight with Rabbit after
  Veiler: 10 with two copies, 175 with one), and the Ash Blossom it replaces is 25 in
  hand.
- So the case for a second and third copy is opening the first one more often. By
  counting, five cards hold Chimera Fusion and two of the 15 monsters in 6.3% of hands
  with one copy, 12.1% with two and 17.5% with three; two copies and two monsters in
  0.4% of hands with two copies and 1.3% with three. Each copy adds about one hand in
  18 where `g1_fusion` measured the card's effect, for a non-engine slot.

**Step 2 again, the answer searched under every known line** (`s2_*_all`; the same
hands, decks, cards and seeds, 200 lines). The openings are the same as in the first
pass, so the two passes differ only in the answer.

One for One, blind, the default and then every known line:

| Hand | Ash | Veiler | Ghost Ogre |
|---|---|---|---|
| Rabbit alone | 5, 5 | 5, 5 | 20, 20 |
| Rabbit, One for One | 35, 130 | 35, 105 | 20, 20 |
| Swordknight alone | 10, 10 | 15, 15 | 10, 10 |
| Swordknight, One for One | 55, 170 | 135, 200 | 215, 135 |
| Coatl alone | 15, 10 | 25, 25 | 20, 20 |
| Coatl, One for One | 105, 120 | 95, 180 | 135, 175 |
| Nightmare Apprentice alone | 35, 35 | 35, 35 | 220, 190 |
| Nightmare Apprentice, One for One | 35, 35 | 35, 35 | 220, 190 |
| Toon World alone | 0, 0 | 5, 70 | 0, 0 |
| Toon World, One for One | 70, 40 | 35, 105 | 35, 35 |
| Mean of the five alone | 13, 12 | 17, 30 | 54, 48 |
| Mean of the five with One for One | 60, 99 | 67, 125 | 125, 111 |

- **One for One is the largest second line measured, and the default answer search
  understated it.** Beside Rabbit, Swordknight or Coatl it keeps 120 to 170 after Ash
  and 105 to 200 after Veiler, where the starter alone keeps 5 to 25. Aware and blind
  agree on these hands (130 / 130, 170 / 170, 120 / 120 after Ash).
- **So step 1's "blind does not rise" does not carry to every hand.** It held on step
  1's eight hands. It fails here, where the second card opens a line that another
  known line's search already knows: One for One reaches Comic Cat and through it the
  Rabbit line, and the search that found a Swordknight or Coatl line does not find
  that in 200 lines by itself. Rabbit, Swordknight and Coatl alone have no second line,
  and their numbers do not move.
- **This puts the morning's fetcher results in doubt.** `g2_fetchers` was scored at
  the default, and a fetcher beside a starter is the same kind of hand. Those hands
  had not been scored under every known line. (Scored later that evening: "The
  fetchers again", below.)
- Against Ghost Ogre the two passes disagree in both directions (Swordknight with One
  for One 215 and 135, Coatl with One for One 135 and 175), which is the opponent's
  short list of points again.

Nightmare Apprentice as the second card stays small under every known line: Coatl with
Apprentice keeps 55 after Ash and 85 after Veiler (55 and 55 at the default), Toon
World with Apprentice 55 and 90 (75 and 55). One for One beside Apprentice adds nothing
under either search.

A second Chimera Fusion in the hand, under every known line, means over the four
pairs:

| | No hand trap | Ash | Veiler | Ghost Ogre | Skull Meister | Nibiru |
|---|---|---|---|---|---|---|
| Two copies in hand | 262 | 50 / 92 | 168 / 192 | 186 / 186 | 158 / 216 | 62 / 98 |
| One copy, Ash Blossom in the second's place | 244 | 56 / 85 | 98 / 184 | 138 / 196 | 168 / 222 | 48 / 98 |
| Pairs where two copies are higher / lower, blind | 3 / 1 | 1 / 2 | 3 / 0 | 3 / 1 | 1 / 3 | 3 / 1 |

Still nothing clear. Blind leans to two copies against Veiler and Ghost Ogre in both
passes; aware is level in both; four pairs.

**The fetchers again, under every known line** (`g2_fetchers_all`). Put to Zach as
the next run; his answer: "Go ahead per your recommendation I won't be available for
another hour". The 20 hands of `g2_fetchers` on the imported list with the same cards
and seeds; the openings are identical to the morning's, so only the answer differs.
20 hands in 42 minutes, 2.2 times the default per hand. Blind, mean over Rabbit, Toon
World, Swordknight and Coatl, the default and then every known line:

| Held with | Ash | Veiler | Ghost Ogre |
|---|---|---|---|
| Nothing | 8, 6 | 12, 32 | 12, 12 |
| Terraforming | 40, 64 | 66, 78 | 105, 104 |
| Rainbow Bridge Bifrost | 34, 59 | 52, 64 | 98, 96 |
| Toon Bookmark | 40, 51 | 54, 60 | 64, 46 |
| Toon Table of Contents | 49, 74 | 65, 81 | 89, 95 |
| One for One (14-non-engine list, `s2_one_for_one_all`) | 115 | 148 | 91 |

- **The fetchers were understated, by less than One for One was**: 11 to 25 more
  after Ash and 6 to 16 after Veiler; nothing gained against Ghost Ogre. Over the 20 hands
  blind is higher on 12 and lower on 1 after Ash, and higher on 9 and lower on none
  after Veiler.
- **A fetcher is still a small second line and One for One a large one.** Beside the
  same four starters One for One keeps about twice what a fetcher does after Ash and
  after Veiler, and the same after Ghost Ogre. The lists differ (imported and
  14-non-engine), so the comparison is not clean; the starters alone keep the same on
  both (6 and 6 after Ash, 12 and 12 after Ghost Ogre).
- The four fetchers still cannot be told apart on four starters each. Table of
  Contents is highest after Ash and Veiler and Bookmark lowest, by 21 to 23.
- The nothing-row's rise after Veiler is one hand: Toon World alone, 5 to 85.

**Cost of step 2.** The default pass 32 minutes; the pass under every known line 92
minutes (28, 25 and 39 for the three groups), 2.1 times the default per hand against
six cards for the first two groups and 3.0 times for the Chimera Fusion hands.

**Where each extender stands now.** After Ash and after Veiler, blind, beside a
starter; the starter alone keeps 5 to 35.

| Card | Measured | Under which answer search | Notes |
|---|---|---|---|
| One for One | 120 to 170 after Ash, 105 to 200 after Veiler beside Rabbit, Swordknight or Coatl; 40 and 105 beside Toon World; nothing beside Apprentice. 160 by itself with no hand trap | Every known line | Limited to one copy. Needs a monster in hand to send |
| Chimera Fusion with two monsters | 60 after Ash, 91 after Veiler against 15 and 19 with a hand trap in its place (`g1_fusion`) | Default; the four one-copy hands here keep 56 and 98 under every known line | 6.3%, 12.1%, 17.5% of hands with one, two, three copies. A second copy in the same hand: nothing clear |
| Terraforming, Bifrost, Bookmark, Table of Contents | 51 to 74 after Ash, 60 to 81 after Veiler against 6 and 32 (`g2_fetchers_all`) | Every known line | About half of One for One. Not told apart from each other. Nothing against Droll |
| Nightmare Apprentice | 35 to 55 after Ash, 35 to 90 after Veiler beside Rabbit, Swordknight, Coatl or Toon World (Rabbit with Apprentice 105 aware) | Every known line | A starter of its own that Ghost Ogre does not stop. Its Special Summon costs a card from the hand |
| A second starter among Rabbit, Swordknight, Coatl | 5 after Ash and Veiler (Rabbit with Swordknight) | All three, to 1,800 lines | They share the Normal Summon |

**What it adds up to.**

1. The morning's main reading stands: one Ash or Veiler takes most of the board from
   a hand of one starter, and a second starter that shares the Normal Summon does not
   help. That held at six times the answer search.
2. Extenders are not equal, and the order is now measured: One for One (115 after
   Ash beside the four starters), then the fetchers and Chimera Fusion with two
   monsters (51 to 74, and 56 to 60), then Nightmare Apprentice (35 to 55). One for
   One is Limited to one copy; the fetchers come to as many as six cards across four
   names; Chimera Fusion is live in 6.3% to 17.5% of hands.
3. The answer search matters where the hand has a second line that a different known
   line's search already knows. Hands of that kind need `--answer-with all`; the
   default is enough for a starter alone. The 1,800-line budget matters only for hands
   of three starters.
4. The numbers after a hand trap are not lower bounds. The opponent's short list of
   three points can miss the worst one, and single hands moved by 80 to 175 on it.
   Means over hands are still what to lean on.
5. The kept-card weight decides which card a line discards, so it shapes the blind
   numbers and not only the ranking. It is still a choice.

**Proposed next, not ruled.** In order: step 3 as written above, the count of how
often each candidate list opens each kind of hand, now that every kind has a score
under one answer search (no engine needed); give the opponent's full search more than
three points (`--keep`) and measure what that moves; then step 4. The kept-card weight and any
extender from outside the build space are still Zach's to answer. (Answered 2026-12-03:
"Step 3, run" below.)

### Step 3, run (2026-12-03)

Put to Zach as three questions with options; he chose, in each, the option
recommended. These are selections, not typed sentences. What runs next: "Step 3: the
count". The weight of a non-engine card kept in hand: "25, shown at 15/35/50 too".
Extenders from outside the build space: "None for now". The count was also run at 10
and 20, to find where the order of lists turns over; that and everything under "How it
counts" are my choices, not rulings.

No engine was run. Every table:
[hand_kinds_2026-12-03.txt](hand_kinds_2026-12-03.txt), printed by
`scripts/count_hand_kinds.py` (`src/ygo_combo/hand_kinds.py`, inputs in
`config/toon_chimera_hand_kinds.json`) from eight result files of the runs above:
`s1_all_default`, `s2_apprentice_all`, `s2_one_for_one_all`, `s2_third_fusion_all`,
`g2_fetchers_all`, `g3_second_line`, `g1_fusion` and `pilot`, with `g3_second_line` for
two hand traps and `g4_fuwalos` for Fuwalos. 3.5 minutes on one core.

**How it counts.**

- **Lists.** The imported list and the 14-non-engine list, each with one to three
  Chimera Fusion, none to three Nightmare Apprentice, none to three Bifrost, and
  Terraforming and One for One at none or one. 40 cards: a card added takes a
  non-engine slot. 378 lists (six would hold more than the 19 non-engine cards the
  build space allows). The two cores differ by two Swordknight and two Coatl.
- **Kinds of hand.** 19: a starter (Rabbit, Swordknight or Coatl); Apprentice; Toon
  World; a fetcher; One for One; each of those beside a starter or beside Toon World;
  Chimera Fusion with two monsters. A kind's numbers are the mean of the scored hands
  that were exactly that kind, 80 of the 99 hands in those files, at the answer search
  under every known line where it exists. The three starters are one kind, and so are
  Terraforming and Bifrost, which the runs could not tell apart.
- **A hand is worth the best kind it holds**, judged over everything the opponent may
  hold, since the player picks a line without seeing their hand. A hand with three
  playable cards is valued as its best two.
- **The opponent** holds five cards of the 40 with the 17 hand traps, counted exactly:
  none 5.1%, one 22.9%, two 36.6%, three 26.1%, four or five 9.2%.
- **Several hand traps.** A hand keeps what it keeps against the worst single card
  held, times 0.68 for each further card. The 0.68 is `g3_second_line`: 14 hands
  against four pairs of cards, at the default answer search, and none of them a One
  for One, fetcher or Chimera Fusion hand. This is the count's weakest part and it
  covers 72% of games, so everything was also counted with that share at 0 (a second
  hand trap takes everything) and at 1 (it takes nothing more).
- **Fuwalos.** With an Ash Blossom in our hand it is negated and that Ash is not kept.
  Without one the hand keeps 0.42 of its board: the five `g4_fuwalos` hands at 50 a
  draw, the price taken off. The price is still not derived (step 4).
- **Kept cards.** A hand keeps its non-engine cards less those its line used, as
  recorded in the scored hands. The hands were searched at 25 a card, so other weights
  count them again and do not redo which card a line discards.

**What each kind is worth** against everything the opponent may hold. The board, then
the board given how many hand traps they hold; the other cards of the hand are
non-engine cards.

| Kind | Board | They hold none | One | Two | Three or more | Scored hands |
|---|---|---|---|---|---|---|
| Starter, One for One | 97 | 260 | 150 | 88 | 48 | 3 |
| Toon World, Apprentice | 85 | 295 | 143 | 70 | 32 | 1 |
| Starter, Toon World | 74 | 210 | 114 | 65 | 36 | 2 |
| Chimera Fusion, two monsters, one a starter | 71 | 244 | 113 | 59 | 30 | 4 |
| Starter, Apprentice | 70 | 257 | 118 | 57 | 26 | 3 |
| Starter, Bookmark or Table of Contents | 68 | 259 | 107 | 54 | 29 | 7 |
| Starter, Terraforming or Bifrost | 66 | 248 | 107 | 53 | 27 | 6 |
| Apprentice | 65 | 260 | 113 | 50 | 22 | 1 |
| Starter | 37 | 238 | 66 | 19 | 7 | 6 |
| Two starters | 31 | 225 | 56 | 15 | 4 | 1 to 6 |
| Toon World, or Terraforming or Bifrost | 27 | 113 | 51 | 20 | 6 | 2 |

A full board is seen in one game in twenty. Over all games a starter alone ends on 37
and the best two-card kind on 97.

**How often each list opens each kind**, as the kind the hand is valued at:

| Hand valued as | Imported list | 14-non-engine list |
|---|---|---|
| Nothing playable | 11.9% | 5.0% |
| One playable card and nothing beside it | 41.3% | 37.3% |
| Starter with Toon World | 13.8% | 21.1% |
| Starter with a fetcher | 15.1% | 10.6% |
| Starter with One for One | 5.3% | none in the list |
| Starter with Apprentice | none in the list | 13.1% |
| Toon World with a fetcher, One for One or Apprentice | 10.7% | 7.7% |
| Chimera Fusion with two monsters | 1.8% | 5.1% |

Two starters that share the Normal Summon are in the second row: the second adds
nothing. "Nothing playable" is higher than the bricks counted earlier because Comic
Cat, Gazelle and the other cards never scored against the eight hand traps count as
nothing here.

**The lists.**

| List | Non-engine | Board | They hold none / one / two / three or more | Non-engine cards kept | Value at 25 | Rank of 378 |
|---|---|---|---|---|---|---|
| Imported core, Apprentice and One for One out, two field fetchers | 19 | 37 | 166 / 62 / 27 / 13 | 2.22 | 92.6 | 1 |
| Imported list as it is | 17 | 41 | 170 / 69 / 32 / 15 | 1.94 | 89.7 | 50 |
| 14-non-engine list as it is | 14 | 53 | 221 / 87 / 40 / 19 | 1.41 | 87.7 | 114 |
| 14-non-engine core with every extender at its most | 7 | 61 | 228 / 100 / 50 / 25 | 0.63 | 77.1 | 378 |

- **Engine raises the board and loses the count at 25.** From the first row to the
  last the board rises from 37 to 61 and the cards kept fall from 2.2 to 0.6, which at
  25 a card is 40 points. The whole range is 77 to 93, and the twelve best lists all
  hold 18 or 19 non-engine cards.
- **The best list is at the edge of the build space**: 19 non-engine cards is the most
  it allows. That is the rule asking for more hand traps than it was offered, not a
  list to play.
- **This reverses the climb.** Against one Ash a third of the time the 14-non-engine
  list led the imported list by 20 points. Against the eight hand traps, at the same
  25, the imported list leads it by 2.

**One more copy of a card in place of a non-engine card**: the mean change in a list's
value, at each number of points for a kept card. Both cores.

| Card | 10 | 15 | 20 | 25 | 35 | 50 | Earns its slot below |
|---|---|---|---|---|---|---|---|
| Nightmare Apprentice, each copy | +1.0 to +2.2 | +0.2 to +1.1 | 0.0 to -0.6 | -1.0 to -1.4 | -2.9 to -3.0 | -5.1 to -5.4 | 16 to 20 |
| One for One | +1.0, +1.8 | +0.2, +0.9 | -0.6, +0.1 | -1.3, -0.6 | -2.8, -2.2 | -5.0, -4.4 | 16 on the imported core, 21 on the other |
| Two more Swordknight and two more Coatl (the other core) | +4.0 | +1.8 | -0.5 | -2.7 | -7.3 | -15.0 | 19 |
| Bifrost, each copy; Terraforming | 0.0 to +0.5 | -0.1 to -0.5 | -0.6 to -1.1 | -1.2 to -1.6 | -2.2 to -2.8 | -4.0 to -4.5 | 10 to 14 |
| Chimera Fusion, second and third copy | -0.3 to -0.7 | -0.9 to -1.3 | -1.5 to -1.9 | -2.1 to -2.5 | -3.3 to -3.6 | -5.1 to -5.5 | nowhere from 10 up |

- **The order of the extenders holds here too**: Apprentice and One for One, then the
  fetchers, then a second Chimera Fusion, which adds half a point to a point of board a
  copy because the hand that holds it with two monsters is usually worth nearly as much
  without it.
- **Apprentice does better in the count than beside a starter in step 2**, because it
  is also a starter of its own that Ghost Ogre does not stop, and it is that in 6% of
  the 14-non-engine list's hands.
- **Nothing here earns a slot at 25. Apprentice, One for One and the extra starters
  all turn over between 16 and 21.**

**With the share for a second hand trap at 0 and at 1.** The best list:

| Points for a kept card | Share 0 | Share 0.68, as measured | Share 1 |
|---|---|---|---|
| 10 | 14-non-engine core, 13 non-engine | 14-non-engine core, 11 | 14-non-engine core, 9 |
| 15 | imported core, 19 | 14-non-engine core, 13 | 14-non-engine core, 12 |
| 20 | imported core, 19 | imported core, 19 | 14-non-engine core, 13 |
| 25 | imported core, 19 | imported core, 19 | imported core, 19 |
| 35, 50 | imported core, 19 | imported core, 19 | imported core, 19 |

At 25 and above the most non-engine cards win whatever a second hand trap does. The
turn-over lies between 10 and 15 if it takes everything and between 20 and 25 if it
takes nothing more. Below it the 14-non-engine core with all three Apprentice and One
for One is best each time.

**What it adds up to.**

1. Zach's answer on the weight was to see whether it changes the order of lists. It
   does, and 25 is next to the point where it turns over: the best list changes
   between 15 and 20 as measured, and between 10 and 25 over the two extremes for a
   second hand trap. The weight can no longer be left open: it is the ranking.
2. At 25 a hand of five hand traps scores 125 and a starter with four scores 130. If
   that is wrong at the table, the weight is too high. If it is right, the deck wants
   every non-engine slot it can have, and the extenders are not worth theirs. (Zach's
   answer moved the weight up, not down: "The weight, answered" below.)
3. Under either reading: a second and third Chimera Fusion do not earn a slot, the
   fetchers do only below 14, and Apprentice, One for One and the third copies of
   Swordknight and Coatl stand or fall together, between 16 and 21.
4. Differences are small. The whole range is 16 points of about 90, the imported list
   is 3 behind the best at 25, and a point or two is below what the search can tell
   apart ("Why no second climb was run").

**Limits.**

- The share for a second hand trap, above. No One for One, fetcher or Chimera Fusion
  hand has been scored against two hand traps.
- The blind numbers are not lower bounds ("Steps 1 and 2, run"), and seven of the 19
  kinds rest on one scored hand.
- Fuwalos rests on five hands and a price that is not derived.
- Rabbit is counted as the average starter. Alone it makes 215 against Swordknight's
  240 and Coatl's 250 and keeps 60 after Skull Meister against their 240 and 230; the
  imported core's starters are three Rabbit in five.
- A hand's value does not depend on what is left in the Deck behind it.
- Cards with no kind count as nothing (Comic Cat alone reached a board in the one-card
  runs). That costs the lists with the fewest playable cards most.
- Going first only, where a non-engine card is worth least.

**Proposed next, not ruled.** Zach's number for the weight, now that the count shows
what it decides. Then, if the ranking is to be trusted nearer than a few points: the
One for One, fetcher, Apprentice and Chimera Fusion hands against the four pairs of
hand traps, under every known line (about 16 hands; the time to be measured on one
first), which replaces the 0.68 where it matters; more than three points for the
opponent's full search (`--keep`); step 4.

### The weight, answered: a full combo is five hand traps (2026-12-03)

Shown the count, Zach: "THat looks wrong uninterrupted full combo should be roughly as
strong as 5 handtraps". A board with no hand trap against it scores 238 to 260 here
(about 250), so on a straight line that is **50 a kept card, twice the 25 used so
far**. The 50 is my arithmetic from his sentence; he has not named the number.
`config/toon_chimera_evaluation.json` still says 25 and every scored hand was searched
at 25; neither was changed.

The count at 50, and at one other shape:
[hand_kinds_2026-12-03_at_50.txt](hand_kinds_2026-12-03_at_50.txt)
(`--headline 50 --curve curved=0,156,211,234,245,250`).

| List | Non-engine | Board | Non-engine cards kept | Value at 50 | Rank of 378 |
|---|---|---|---|---|---|
| Imported core, Apprentice and One for One out, two field fetchers | 19 | 35 | 2.28 | 148.8 | 1 |
| Imported list as it is | 17 | 39 | 2.01 | 139.1 | 40 |
| 14-non-engine list as it is | 14 | 48 | 1.53 | 124.6 | 186 |
| 14-non-engine core with every extender at its most | 7 | 59 | 0.69 | 93.5 | 378 |

- **At 50 the answer is the same as at 25 and wider.** The twelve best lists all hold
  19 non-engine cards. The imported list leads the 14-non-engine list by 14.5, and the
  best list leads the imported list by 9.7. Most of that is cards counted exactly, not
  boards searched: 2.01 against 1.53 kept cards is 24 points.
- **One more copy of anything costs 4 to 5.5**: a field fetcher 4.0 to 4.5, One for One
  4.4 to 5.0, Apprentice 5.1 to 5.4, a second or third Chimera Fusion 5.1 to 5.5. The
  two extra Swordknight and two extra Coatl cost 15 together.
- **It does not depend on a second hand trap**: the same list is best with that share
  at 0 and at 1.
- **It does not depend on the line being straight.** A straight line counts the fifth
  hand trap like the first. Counted so that the first is worth most (156, 211, 234,
  245, 250 for one to five, the shape of what hand traps did to our own boards, set to
  250 at five), the same list is best and the 14-non-engine list is 25 behind it. A
  list with few non-engine cards often opens none or one, which is where that shape is
  steepest.
- The boards differ a little from the table at 25 because at 50 some hands keep their
  cards and play nothing: One for One alone, or a Toon fetcher alone, spends cards
  worth more than the board it makes.

**What the rule says when followed through.** At 50 a hand of five hand traps scores
250 and the best hand with an engine card in it, a starter and four hand traps, scores
223. Every kind of hand is below five hand traps. A starter adds 37 of board on average
because the board with nothing against it, which is what the sentence compares, is
seen in one game in twenty, and after a hand trap or two there is little left. So
under this rule, against this opponent, an engine card in hand is worth less than a
hand trap in hand, every time, and the count would go on cutting engine below what
the build space allows. The best list is not a list to play; it is the floor.

**Where the rule may be wrong, not ruled.** The two sides are not scored alike. Our
board is scored after the opponent has used their hand traps on it at the worst
moment. Our kept hand traps are scored as if each were worth its full points whatever
the opponent's deck does about them, going first. Nothing in the pipeline plays the
opponent's turn, so what a kept hand trap is worth after their answer is not measured
and cannot be with what exists.

**What stands either way.** Against the eight hand traps the Chimera package and the
extenders do not earn their slots at 25, at 50, or on the curved count. The imported
list is ahead of the 14-non-engine list, and the first cuts from it are One for One and
one of Terraforming or Bifrost. (Not so against fewer hand traps: next section.)

### 25 stays, and what was going wrong (2026-12-03)

Zach, on the section above: "Ok sure keep it at 25 yes taht is incorrect, on average
decks tend to have 18-25 engine cards so clearly something is going wrong here". So
the weight is 25, as before, and the reading at 50 is withdrawn. His check is the
number of engine cards. Three counts at 25 to see where the count puts it; inputs and
tables: [hand_kinds_what_if_2026-12-03.tar.gz](hand_kinds_what_if_2026-12-03.tar.gz).
Everything in them is my choice, not a ruling.

**1. Does the count at 25 cut engine without end? No.** The build space stops at 19
non-engine cards, so it was opened to 25 (the imported core without its extenders,
with none and with three Apprentice; Rabbit, Swordknight and Coatl at one to three
each; Bifrost at none to two; 162 lists of 17 to 28 engine cards). Against the 17 hand
traps the best lists hold 18 and 19 engine cards, and 17 to 20 are within 0.3 of each
other. The imported list holds 23 and the 14-non-engine list 26. So at 25 the count is
inside 18 to 25, at its low end. "The count would go on cutting engine" was true at
50 and was wrong to carry over.

**2. What puts it at the low end is how many hand traps the opponent holds.** The same
counts with the opponent on fewer (two each of Ash, Fuwalos and Ghost Ogre and one
each of the other five; then two Ash and one each of Fuwalos, Ghost Ogre, Veiler and
Impermanence):

| Opponent's hand traps in 40 | They hold none | Two or more | Engine cards in the best list, floor opened | One more starter | Three Apprentice | Best of the 378 lists | Imported list | 14-non-engine list |
|---|---|---|---|---|---|---|---|---|
| 17, as ruled | 5% | 72% | 18 to 19 | -0.3 to -0.8 | -3.6 | imported core, 21 engine | rank 50 | rank 114 |
| 11 | 18% | 42% | 24 | +0.2 to +1.5 | +3.2 | the 14-non-engine list, 26 engine | rank 271 | rank 1 |
| 6 | 42% | 15% | 26 | +1.3 to +3.5 | +9.5 | the 14-non-engine list with One for One, 27 engine | rank 328 | rank 4 |

- **Against 11 or 6 hand traps the count builds a normal deck and picks the Chimera
  package**: 24 to 27 engine cards, every extra starter worth a slot, Apprentice worth
  the most. Against all 17 it picks the fewest engine cards it can and a fourth starter
  is worth nothing.
- **The reason is the board, not the weight.** Against the 17 a hand with one starter
  ends on 36 of a possible 238 on average: two or more hand traps in 72% of games, each
  used at the worst moment by an opponent who sees our hand, against a line chosen
  without knowing they are there. When a starter is worth 36, a kept card at 25 is
  worth nearly as much, and nothing an engine card does shows.
- **The same at every opponent**: a second and third Chimera Fusion cost 2.0 to 2.5 a
  copy, and Bifrost and Terraforming cost 0.1 to 1.6. Those two findings do not turn on
  the opponent. Apprentice, the extra Swordknight and Coatl, and the choice between the
  two lists do.

**What it adds up to.** The lists were ranked against the hardest opponent the ruling
allows: every one of 17 hand traps live, in 40 cards, timed perfectly. That is what
made the count look wrong, at 25 as well as at 50. Which list is best depends on what
the opponent is taken to hold: the imported core with more hand traps against all 17,
the 14-non-engine list against 11 or fewer.

**Limits of these three counts.** The lighter opponents are made up, not taken from
any list. The count does not see what is left in the Deck, so one Rabbit counts like
three. The opened build space fills its extra non-engine slots with Skull Meister and
Nibiru as plain non-engine cards.

**Proposed next, not ruled.** Zach's answer on the opponent: all 17 as ruled, a
lighter list, or a mix of opponents with a share for each. The count takes any of
them in a minute. (Answered: next section.)

### The opponent, answered: roughly 18 hand traps (2026-12-03)

Zach: "WE'll assume our oppnent is on roughly 18 hand traps". So the opponent stays
the heavy one: his 17 cards, give or take one. The count was run once more at 25 with
an eighteenth (a third Infinite Impermanence, my choice of card), in the same archive
(`std_18.txt`, `open_18.txt`). At 18 they hold none in 4.0% of games and two or more in
76%.

| | Against 17 | Against 18 |
|---|---|---|
| Best of the 378 lists | imported core, Apprentice and One for One out, two field fetchers, 19 non-engine: 92.6 | the same list: 89.3 |
| Imported list as it is | 89.7, rank 50 | 86.4, rank 30 |
| 14-non-engine list as it is | 87.7, rank 114 | 82.4, rank 157 |
| One more Apprentice | -1.0 to -1.4 | -1.5 to -1.6 |
| One for One | -0.6, -1.3 | -0.6, -1.3 |
| One more Bifrost; Terraforming | -1.2 to -1.6 | -1.2 to -1.7 |
| A second or third Chimera Fusion | -2.1 to -2.5 | -2.1 to -2.5 |
| The two extra Swordknight and two extra Coatl | -2.7 | -3.5 |
| Best list with a second hand trap taking everything / nothing more | the same list / imported core at 19 non-engine with two Apprentice | the same list / imported core at 19 non-engine with one Apprentice and One for One |

**The answer under the rulings as they stand** (going first; 25 a kept card; the
opponent on 17 to 18 hand traps used at the best moment; the build space as ruled):

- **The imported core with as many non-engine cards as the build space allows.** From
  the imported list that is One for One and one of Terraforming or Bifrost out, and
  two more non-engine cards in (it runs two Veiler and two Impermanence; the build
  space has room for a third of each). Worth about 3 points in 90: 7 from cards kept,
  counted exactly, less 4 of board, which is measured.
- **The Chimera package does not earn its slots against this opponent**: the
  14-non-engine list is 2 to 4 behind the imported list and 5 to 7 behind the best.
  Against 11 hand traps or fewer it is the best list (section above). (That is the
  package paid for with hand traps. Paid for with Bifrost, Terraforming and a Rabbit
  it does earn them: "A larger Chimera package paid for with Toon-side cards" below.)
- **A second and third Chimera Fusion, and more fetchers, lose a slot at every
  opponent and every weight tried.**
- The best list sits at the edge of the build space, 19 non-engine cards. With that
  edge opened the count at 18 is within half a point from 17 to 19 engine cards and
  does not tell three starters from nine. That part is not to be trusted: the count
  does not see what is left in the Deck, and counts Comic Cat and the other cards
  never scored against these hand traps as nothing.

**How far to trust it.** The order at the top does not turn on the share for a second
hand trap (same core and non-engine count from 0 to 1). The sizes are small: the
whole range is 16 to 18 points and the lists near the top are within a point of each
other. The limits listed under "Step 3, run" stand.

**Proposed next, not ruled.** Nothing more is needed for this answer. To look past
the edge of the build space Zach would name more non-engine cards to allow. To size
the differences better than a few points: the extender hands against pairs of hand
traps, the wider opponent search (`--keep`), and step 4.

### A larger Chimera package paid for with Toon-side cards (2026-12-03)

Zach: "We're certain running a larger chimera package isn't worth it even if we cut
down the chimera cards?", corrected at once to "I meant cut down on toon cards", and
then: "I mean the toon cards are fixed that I gave you, i just mean cards like extra
copies of bifrost and 1 less rabbit".

It was not certain, because it had not been counted. Every one of the 378 lists kept
three Rabbit and paid for a Chimera card with a non-engine card. Counted now, at 25
against the 17 hand traps: every list with one to three each of Rabbit, Swordknight
and Coatl, none to three Apprentice, none to two Bifrost, and Terraforming and One for
One at none or one, at 17 non-engine cards (232 lists) and at 19 (126). The Toon cards
Zach fixed are fixed. Inputs and tables:
[hand_kinds_swap_2026-12-03.tar.gz](hand_kinds_swap_2026-12-03.tar.gz);
`scripts/count_hand_kinds.py --non-engine 17`.

It was counted twice. Once as before, the three starters as one kind. Once with each
starter on its own scores, which the earlier counts did not do; those kinds rest on
one or two scored hands each, so that column is the less steady one.

| List | Non-engine | Starters as one kind | Each starter on its own scores |
|---|---|---|---|
| Imported list as it is: 3 Rabbit, 1 Swordknight, 1 Coatl, 2 Bifrost, Terraforming, One for One | 17 | 89.7 | 87.7 |
| 2 Rabbit, 3 Swordknight, 3 Coatl, One for One; no Bifrost, no Terraforming | 17 | 91.8 | 93.2 |
| 2 Rabbit, 3 Swordknight, 3 Coatl, 1 Apprentice (the first climb's best list at 17 non-engine) | 17 | 91.4 | 92.4 |
| 3 Rabbit, 3 Swordknight, 3 Coatl and nothing else | 17 | 91.3 | 91.9 |
| 3 Rabbit, 1 Swordknight, 1 Coatl, two field fetchers (the best of the 378) | 19 | 92.6 | 90.7 |
| 2 Rabbit, 2 Swordknight, 3 Coatl and nothing else | 19 | 93.4 | 94.1 |

- **Yes: at the same number of hand traps the larger Chimera package is better.** At
  17 non-engine cards, one Rabbit, both Bifrost and Terraforming out and two
  Swordknight and two Coatl in is worth 2 points on the cautious count and 5 to 6 with
  each starter on its own scores. The imported list ranks 204th of the 232 lists that
  hold 17 non-engine cards, and 227th on the second count.
- **It holds whatever a second hand trap does**: the best list at 17 non-engine cards
  leads the imported list by 2.0 to 2.7 with that share at 0 and at 1, and by 5.3 to
  7.2 on the second count.
- **Why.** Terraforming or Bifrost with nothing beside it is Toon World alone, 27 of
  board on average where a starter makes 37, and eight starters open one in 69% of
  hands where five do in 51%. On their own scores Swordknight and Coatl also keep more
  than Rabbit after Ghost Ogre when they hold Terraforming or Bifrost beside them (160
  and 170 against 20) and, alone, after Skull Meister (175 and 242 against 60).
- **The first climb said the same** with hands scored in the engine against one Ash
  Blossom: its best list at 17 non-engine cards is the third row, 14 points over the
  imported list there.
- **This corrects "the Chimera package does not earn its slots"** in the sections
  above. Swordknight, Coatl and Apprentice lose a slot taken from a hand trap and win
  one taken from a fetcher or the third Rabbit. A second and third Chimera Fusion were
  not part of this count and still lose theirs.
- **More non-engine cards still count for a little more at 25**: the last row is 1 to 2
  above the best list at 17.

**Limits.** The count does not see the Deck, so it cannot tell whether the Rabbit
lines miss the third Rabbit; the climb's hands, which were scored with the Deck behind
them, did not. One Rabbit comes out best on the second count and is not offered here
for that reason. The second column's kinds rest on one or two hands each, and
Coatl with Toon World, never scored, uses Swordknight with Toon World.

### Chimera Fusion: how often it is live (2026-12-03)

Told that a second and third Chimera Fusion do not earn a slot because the card
matters in about one hand in 17, Zach: "I find it highl y suspicious that one hand in
17 works with chimera fusion, there's no way that's true, according to analysis I've
run previously with 3 chimera fusions and roughly 22ish targets it has a greater than
90% chance of resolving".

**Both numbers are right and they are not the same number.** Five cards of 40, counted
exactly:

| Chimera Fusion copies | A copy is in the opening hand | With at least one of 22 targets | With at least two of 22 | With at least two of the 15 monsters scored |
|---|---|---|---|---|
| 1 | 12.5% | 12.1% | 9.9% | 6.3% |
| 2 | 23.7% | 23.1% | 18.9% | 12.1% |
| 3 | 33.8% | 32.9% | 27.2% | 17.5% |

Of the hands that hold a copy, 97% hold a target and 80% hold two: that is his "more
than 90%", the card is almost never dead. It is in the opening hand a third of the
time at most. The "one in 17" was the last column at one copy, the narrowest reading
there is. What his 22 targets are has not been asked.

**The narrow reading was wrong for the count.** Only hands with Chimera Fusion and two
of 15 engine monsters were credited. One scored hand has it with a single monster:
Swordknight, Chimera Fusion and three hand traps (`pilot`). Beside Swordknight alone
it keeps 105 after Ghost Ogre against 10 and 75 after Veiler against 15, and nothing
more after Ash. It does it by fusing with hand traps from the hand: one is kept where
three were. The card's text allows any monsters "including a Beast or Fiend monster".

**Counted again with that hand as a kind** (a starter with Chimera Fusion; inputs and
tables in [hand_kinds_fusion_2026-12-03.tar.gz](hand_kinds_fusion_2026-12-03.tar.gz)):
a second and a third copy still cost 2.0 to 2.4 each in place of a non-engine card,
and at 17 non-engine cards every one of the best lists holds one copy. Three things
make that so. A copy is in the opening hand in one hand in eight, one in four or one in
three. When it is there beside a starter the board is 57 on average where the starter
alone makes 37. And the line that makes those 20 points pays two hand traps for them,
50 points at 25 a card.

**This is the least settled finding here, not a settled one.** It rests on one hand,
with one starter, at the default answer search, which showed half of what One for One
does. Chimera Fusion beside each starter has never been scored under every known line,
and a hand of three playable cards is valued as its best two, so Chimera Fusion beside
a starter and an extender adds nothing in the count.

**Proposed next, not ruled.** Score it: Chimera Fusion beside Rabbit, Swordknight,
Coatl and Apprentice, each with three hand traps, and the same four with a hand trap
in its place, under every known line against the six cards. Eight hands; the three
groups of six to eight hands in step 2 took 25 to 39 minutes each on eight workers.
(Widened to Zach's targets, below.)

**Zach's targets.** Asked what his 22 are: "Anything that is a beast or a fiend or
searches a beast or a fiend or searches for something that seareches for a beast or a
fiend". Read from the card texts and Types in `cards.cdb`, for the cards of the build
space:

| | Cards |
|---|---|
| A Beast or a Fiend | Funny Dark Rabbit, Comic Cat, Gazelle (Beast); Evil Box, Big-Winged Berfomet (Fiend) |
| Brings one from the Deck | Toon World (a card that mentions a Toon card's name: Rabbit, Comic Cat, Evil Box), Toon Bookmark (a card that lists "Toon World"), Mirror Swordknight and Cornfield Coatl (a monster that mentions "Chimera Fusion": Gazelle, Berfomet), One for One (a Level 1 monster: Comic Cat) |
| Brings one of those | Toon Table of Contents (a "Toon" card: Toon World, Bookmark), Terraforming and Bifrost (a Field Spell: Toon World), Nightmare Apprentice (an Illusion monster: Swordknight, Coatl) |
| Not counted | Faceless Mage, Mind Scan, Toon Terror; Mask Master, which sends a Fiend from the Deck to the Graveyard and not to the hand or field |

That is 18 targets in the imported list, 18 in the list with two Rabbit, three
Swordknight, three Coatl and One for One, and 21 in the 14-non-engine list, so his 22
is a list of that last kind. A copy in the opening hand with at least one target:

| Chimera Fusion copies | 18 targets | 21 | 22 |
|---|---|---|---|
| 1 | 11.6% | 12.0% | 12.1% |
| 2 | 22.1% | 22.9% | 23.1% |
| 3 | 31.5% | 32.7% | 32.9% |

So by his definition the card has a target in 93% to 97% of the hands that hold it,
and a third copy puts it in a third of opening hands. What is not known is what it is
worth there: a target that has to be searched can be stopped by the hand trap before
the Beast or Fiend arrives (Ash on Swordknight left 10 in the one hand scored), and one
held in the hand cannot.

**Prepared for that, not run** (the laptop was on battery; engine runs wait for Zach's
word and for power). `results/toon_chimera_hand_traps/run_2026-12-03.sh`: twelve
targets, four of each row above (Rabbit, Comic Cat, Gazelle, Berfomet; Toon World,
Bookmark, Swordknight, Coatl, One for One; Table of Contents, Terraforming,
Apprentice), each with Chimera Fusion and two Ash Blossom and a Ghost Ogre, and each
with a second Ghost Ogre in Chimera Fusion's place: 24 hands, six cards, the answer
searched under every known line, on the 14-non-engine list with One for One, a second
Chimera Fusion and Terraforming. Step 2's 21 hands took 92 minutes at those settings
on eight workers.

### Chimera Fusion beside one target, run (2026-12-03)

Zach: "yes go ahead, laptop is plugged in". The run above, as prepared: 24 hands in 26
minutes on eight workers (12:46 to 13:12), 422 seconds a hand, none failed. The Mac
reported no charger at the start, so it ran under a guard that would have stopped it
on battery below 40%; it was on power from about 13:00. Every hand's numbers:
[hand_trap_fusion_targets_2026-12-03.txt](hand_trap_fusion_targets_2026-12-03.txt);
raw results, hands, deck, launcher and log:
[hand_trap_fusion_targets_2026-12-03_results.tar.gz](hand_trap_fusion_targets_2026-12-03_results.tar.gz).

The board alone, blind: with Chimera Fusion, then with a Ghost Ogre in its place.

| Target held with it | No hand trap | Ash | Veiler | Ghost Ogre |
|---|---|---|---|---|
| Rabbit (a Beast) | 225, 215 | 65, 5 | 65, 5 | 30, 20 |
| Comic Cat (a Beast) | 190, 160 | 65, 5 | 65, 5 | 40, 10 |
| Gazelle (a Beast) | 185, 95 | 95, 5 | 100, 5 | 95, 0 |
| Berfomet (a Fiend) | 65, 0 | 65, 0 | 65, 0 | 65, 0 |
| Toon World | 140, 120 | 0, 0 | 135, 70 | 0, 0 |
| Toon Bookmark | 235, 225 | 10, 10 | 75, 15 | 40, 30 |
| Swordknight | 240, 260 | 10, 10 | 130, 15 | 135, 10 |
| Coatl | 215, 255 | 10, 10 | 200, 25 | 165, 20 |
| One for One | 190, 160 | 0, 0 | 35, 35 | 0, 10 |
| Table of Contents | 235, 120 | 0, 0 | 75, 55 | 30, 0 |
| Terraforming | 150, 105 | 0, 0 | 165, 105 | 0, 0 |
| Nightmare Apprentice | 260, 260 | 45, 35 | 45, 35 | 190, 180 |
| Mean of the twelve | 194, 165 | 30, 7 | 96, 31 | 66, 23 |
| Targets where it is higher / lower | 9 / 2 | 5 / 0 | 11 / 0 | 9 / 1 |

After Droll the means are 57 and 28 (higher on 10, lower on none), after Skull Meister
141 and 107, after Nibiru 40 and 35.

- **Zach was right, and the earlier count was wrong about this card.** Beside one
  target it keeps three times the board after Veiler and after Ghost Ogre, and it never
  did worse against Veiler or Droll.
- **Against Ash it helps only when the Beast or Fiend is already in the hand**: Rabbit,
  Comic Cat, Gazelle and Berfomet keep 65 to 95 where they kept 0 to 5. A target that
  has to be searched keeps what it kept without it, because the Ash stops the search.
  That is the line between the first row of his targets and the other two.
- **It pays in hand traps.** It fuses with monsters among the non-engine cards: after
  Ash, Rabbit with it ends on 65 with one hand trap kept of three, where Rabbit alone
  ends on 5 with four kept of four. At 25 a card that is 90 against 105.

**The count with these hands.** The twelve hands and their twelve controls were added
as kinds (`config/toon_chimera_hand_kinds.json`: Chimera Fusion beside a starter,
Apprentice, Toon World, each kind of fetcher, One for One, Comic Cat, Gazelle and
Berfomet; Comic Cat and Gazelle alone, which had counted as nothing; Terraforming
alone on its own numbers). At 25 against the 17 hand traps:
[hand_kinds_2026-12-03_with_fusion.txt](hand_kinds_2026-12-03_with_fusion.txt).

| | Before this run | With it |
|---|---|---|
| A starter with Chimera Fusion, board over everything the opponent may hold | not counted (a starter alone: 37) | 67 |
| The same starter with a fetcher / Apprentice / One for One | 66 to 68 / 70 / 97 | the same |
| One more Chimera Fusion in place of a non-engine card | -2.0 to -2.5 | -1.6 to -1.9 |
| One more Bifrost or Terraforming / Apprentice / One for One, the same way | -1.2 to -1.6 / -1.0 to -1.4 / -0.6, -1.3 | within 0.2 of that |
| Imported list as it is | 89.7 | 91.3 |
| Best list of the 378 | imported core at 19 non-engine, 92.6 | the same list, 94.1 |

The same number of hand traps, engine cards traded for each other (two or three
Rabbit; one to three each of Swordknight and Coatl; none to two Apprentice and
Bifrost; Terraforming and One for One; one to three Chimera Fusion):

| Chimera Fusion copies in the list | Best list at 17 non-engine | Best list at 19 non-engine |
|---|---|---|
| 1 | 92.7 | 94.5 |
| 2 | 92.0 | 93.5 |
| 3 | 91.1 | 92.0 |

- **A second copy is now about level**: 0.7 to 1.0 behind in place of another engine
  card, inside what the search can tell apart. A third is 1.6 to 2.5 behind. Before the
  run it was the worst use of a slot; now it is level with Bifrost and Terraforming.
- **Why it is not ahead, when it keeps so much more board than a hand trap in its
  place.** Beside a starter it adds what a fetcher or Apprentice adds, 67 of board
  against 66 to 70, and less than One for One. With nothing beside it, it is nothing,
  where a fetcher is Toon World and Apprentice is a starter. And it spends half a hand
  trap more than they do.
- **The larger Chimera package still leads**: at 17 non-engine cards two Rabbit, three
  Swordknight, three Coatl and One for One is 92.7 against the imported list's 91.3,
  and 1.5 to 2.1 ahead with a second hand trap taking everything or nothing more. The
  lead was 2.0 before Comic Cat and Gazelle counted for the imported list.

**The limit that now matters most for this card.** A hand with three playable cards is
valued as its best two. Chimera Fusion is most often drawn beside a starter and
something else, and there it adds nothing in the count, whatever it would do in play.
No hand of that shape has been scored with and without it. So "level" is a floor for
the second copy, and how far above it the card really sits is not measured.

**Corrections to the sections above.** "A second and third Chimera Fusion lose a slot
at every opponent and every weight tried" rested on crediting the card in one hand in
sixteen. It is live, by Zach's targets, in 93% to 97% of the hands that hold it. The
weights and opponents of those sections were not counted again with these hands.

### Zach's Rahamu line: is a known line calculated correctly? (2026-12-03)

Zach: "I want to make sure that we are calculaitng correctly our combo lines. LEt me
give you an example of a common combo line, lets say we go apprentice and it gets ashed
and we normal summon gazell and it gets impermed. If we also have coatl or a berfomet
in hand, we can link the two off into rahamu and normal the berfomet and still go combo
that way". Rahamu, Envoy of the Sacred Tome is in the Extra Deck: two Effect Monsters,
and it lets one Level 5 or higher monster be Normal Summoned without Tributing
(`cards.cdb`). Diagnostics, hands and results:
[rahamu_line_2026-12-03.tar.gz](rahamu_line_2026-12-03.tar.gz). 14-non-engine list; the
two hands are Nightmare Apprentice and Gazelle with Big-Winged Berfomet or with
Cornfield Coatl, and an Ash Blossom and a Ghost Ogre.

**His scenario, pinned** (`diag_rahamu_2026-12-03.py`): Apprentice Special Summoned,
Ash Blossom on its search; Gazelle Normal Summoned, Infinite Impermanence on Gazelle.
The continuation was then searched three ways: unaided at the 200 lines a run gives an
answer; nine searches of 1,800 lines; and three of 1,800 pointed at his line.

- **All of them play his line.** Rahamu is Link Summoned from Apprentice and Gazelle,
  its effect Normal Summons Big-Winged Berfomet, Berfomet adds Chimera Fusion and Funny
  Dark Rabbit, Chimera Fusion makes Berfomet the Mythical King of Phantom Beasts, comes
  back from the Graveyard and makes Nightmare-Eyes Restrict. With Coatl, Coatl is
  discarded for Big-Winged Berfomet first.
- **It ends on Nightmare-Eyes Restrict and Rahamu with one hand trap kept**: a board of
  90 with Berfomet and 100 with Coatl, where the hands make 265 and 285 with no hand
  trap. No search found more from that position. Whether the line goes further at the
  table is Zach's to say.

**The same two hands as a run scores them** (`z1_rahamu_all`: Ash, Impermanence and
the two together, the answer under every known line):

| | With Berfomet | With Coatl |
|---|---|---|
| No hand trap | 265 | 285 |
| His scenario: Ash on Apprentice, Impermanence on Gazelle | 90 | 100 |
| Ash and Impermanence where the run's opponent puts them, blind | 15 | 25 |
| The same, aware | 65 | 45 |
| What the count gives the hand against those two cards | 24 | 31 |

- **The line is calculated correctly. The number a run reports for the hand is not the
  number of his scenario, and is four to six times lower.** The run's opponent sees our
  hand and the line we will take, and holds each card for the point that hurts most:
  here Ash waits for Mirror Swordknight, nine actions in, after the Normal Summon is
  spent, on the line the hand prefers with no hand trap. In his scenario the Ash goes
  on the first search it meets, which is what an opponent who cannot see our hand
  tends to do, and the hand plays on.
- **Every ranking above was built on the run's opponent.** That is where "a starter
  ends on 37 of 238" comes from, and so the pull towards non-engine cards.
- **Counting with the aware numbers does not close the gap** (`--read aware`, added for
  this): the same list is best, and the 14-non-engine list is 3.9 behind it where it
  was 5.8. Aware lets the player pick among the lines found; it does not make the
  opponent any less exact.
- The count itself is close to the run on these hands (24 and 31 against 15 and 25).

**Also seen.** One search of this hand with no hand trap reached 105 to 265 from seed
to seed; a run takes the best of nine. And the 200-line answer found 90 where 1,800
lines found 250, at a target the opponent would not pick, which is the short list of
points again ("Steps 1 and 2, run").

**Proposed next, not ruled.** Zach's "at the best moment" has been run as "at the worst
point for us, by an opponent who sees everything". The other reading is an opponent
who uses a hand trap at the first good chance it sees. Scoring the hands that way is a
change to the search and a run of the size of step 2; it would say how much of the
ranking is the opponent's foresight.

**Zach's answers (2026-12-03), and what they change.** "That is just the normal line
that you would go with starting with mirror sword knight I don't understand the
question. In this case it would search a second copy of gazelle, and just go the
standard line that still ends on full toon combo. And yes hands are supposed to be at
first good chance they see".

- **The line stopped short because every list here runs one Gazelle.** Gazelle had gone
  to Rahamu, so Big-Winged Berfomet had no second copy to add and took Rabbit. With a
  second Gazelle in the Deck (`chimera14_two_gazelle.deck.json`, in the archive), the
  same pinned scenario with Berfomet in hand reaches a board of 195 to 205 under the
  1,800-line searches: Berfomet the Mythical King, Comic Cat, Rabbit, Nightmare-Eyes
  Restrict, Rahamu, Toon Terror and Toon World, where one Gazelle gave 90. The Coatl
  hand was started and stopped unfinished for the handoff.
- **Copies of Gazelle have never been varied.** Both cores and every one of the lists
  counted run one. The build space allows one to three. Nothing above says what a
  second copy is worth; this hand says it can be worth a hundred points.
- **The 200-line answer still found 90 with the second Gazelle in the Deck.** The line
  is there and the short unaided answer search does not reach it. What the answer under
  every known line finds there was not run.
- **RULED: the opponent uses a hand trap at the first good chance they see**, not at
  the point that turns out worst for us. Every number after a hand trap in this
  document, and every ranking, was produced under the other reading and is to be
  redone. Not built yet. Proposed, not ruled: the first point at which the engine
  offers the card against an effect of ours that it stops, on the monster whose effect
  it answers; several cards each at their own first chance, which also lets hands be
  scored against two and three hand traps directly in place of the 0.68.

### The first-chance opponent, built (2026-12-03, evening)

Built: `src/ygo_combo/search/first_chance.py`, `config/hand_trap_first_chance.json`,
`PolicySearch.first_chances`, `scripts/score_hand_traps.py --opponent first --sets`,
and the count's reading of the result (`hand_kinds.py`, `count_hand_kinds.py`). Commit
e9ac174. The opponent of every section above is still there as `--opponent worst`.

**What a good chance is, card by card.** Put to Zach as first proposed (every card at
the first activation the engine lets it answer, Ash before Veiler). His answer:
"Typically people imperm or veiler the first monster effect and wait on the ash, and
they typically wait to ghost ogre until there is a field spell, although sometimes
they'll also ghost ogre teh first thing they see but ther rest of that looks good".
As built from that:

| Card | Used at |
|---|---|
| Effect Veiler, Infinite Impermanence | the first effect of a monster of ours that activates on the field, on that monster |
| Ash Blossom | the first effect it can negate; if a Veiler or Impermanence held fits the same activation, that is used and the Ash waits for the next |
| Ghost Ogre | the first effect of a Field Spell of ours (Toon World); never, in a hand that plays none |
| Skull Meister | the first effect of ours that activates in the Graveyard |
| Droll & Lock Bird | as soon as it can be: after the first card added from the Deck |
| Nibiru | as soon as it can be: at the fifth summon |
| Fuwalos | as before, at its first chance (`g4_fuwalos`) |

One card answers one activation. A second copy is used at its own next chance; the
engine never offers a second Ash, Ghost Ogre or Nibiru in the turn, which the card
texts say (`cards.cdb`: "once per turn").

My readings, not ruled: Ash held with no Veiler or Impermanence goes on the first
effect it can negate ("wait on the ash" read as waiting behind those two cards, not as
waiting for a particular search). Ghost Ogre is built as the typical use only; "the
first thing they see" is one word in the file (`"when": "effect"`) and was what the
trial below ran. The order among the other cards.

**The player.** Asked whether the player knows what else the opponent holds once a
hand trap has landed. Zach: "Ideally we want the turn player to make the best plays
based on information they don't have, so if there are lines that are safer against
certain handtraps without minimal loss in ceiling they should take those".

- Built: neither side sees the other's hand. Each hand has up to three lines (unaided
  and under each known line). All three are played against every set of hand traps,
  and `count_hand_kinds.py --read expected` gives the hand the one line that is worth
  most on average over everything the opponent may hold, each set at its chance. That
  line is taken before any hand trap is seen, so with no hand trap the hand scores
  that line and not its ceiling.
- Not built: after a hand trap lands the player takes the best continuation found
  without weighing a further hand trap. In his Rahamu hand that is the difference
  between Normal Summoning Gazelle, which takes the Impermanence, and making Rahamu at
  once, which loses everything to it. Doing it means keeping each search's
  continuation as a candidate and playing the further hand traps on all of them:
  about two and a half times the run below if done after the first hand trap only.
  Proposed, not started.
- Three lines is a small choice of lines. A hand whose three searches all found the
  same fragile line has no safer one to take.

**Trial** (the two Rahamu hands, the rule as first proposed, the opponent holding
Ash, Ghost Ogre, two Veiler, two Skull Meister, Droll and Nibiru; every card alone
and all 47 sets of two or three): 7 to 8 minutes a hand on one core, about what one
hand cost against six cards alone under the other opponent. Ash and Veiler together
were used exactly as in Zach's scenario, Ash on Apprentice and Veiler on Gazelle, and
the Berfomet hand ended on 115 (a board of 90 and one hand trap kept), the number of
the pinned check above. With answers searched four and a half times longer (900 lines
for 200) the mean over the 53 cards and sets moved from 120 to 127 on one hand and
from 141 to 138 on the other, for twice the time, so the run uses 200. Single numbers
still moved by up to 140 between the two.

**Counting sets directly.** A kind against several hand traps is now the mean of the
hands scored against exactly those cards. A set larger than three is the worst of the
three-card sets inside it times the share for each further card; that share is
measured again from the sets. Further copies of Ash, Ghost Ogre and Nibiru count for
nothing; before, each took the 0.68.

**Gazelle.** Copies are now varied in the lists, one to three. A second Gazelle
changes what a hand can do, which no kind shows, so every hand is scored twice: on its
deck, and on the same deck with a second Gazelle in place of one non-engine card.
Lists with two or three Gazelle are valued from the second set
(`--scores-more`). A third copy is taken to add nothing in the Deck beyond the second.

**The run** (`run_2026-12-04.sh`, named for the day it was expected to end; 2026-12-03
19:34 to 23:38): the 123 hands behind the count, the two Rahamu hands and, added when
the first pass showed the need, seven hands of Gazelle beside one other card. Each on
both decks, eight cards, every set of two or three, the answer under every known line
at 200 lines. 264 hand scorings, none failed, 5.2 to 5.4 minutes a hand on one core.
The laptop was on battery for part of it (90% at 21:25, 51% at 22:06, charging again
by 23:28); nothing stopped.

### The first-chance run, read (2026-12-03, night)

Tables: [first_chance_run_2026-12-03.txt](first_chance_run_2026-12-03.txt) (the same
hands under the two opponents, and with one or two Gazelle); the count three ways,
[expected](hand_kinds_first_chance_2026-12-03_expected.txt),
[blind](hand_kinds_first_chance_2026-12-03_blind.txt) and
[aware](hand_kinds_first_chance_2026-12-03_aware.txt). Raw results, hands, decks,
launchers and logs:
[first_chance_run_2026-12-03_results.tar.gz](first_chance_run_2026-12-03_results.tar.gz).

**The same 123 hands under the two opponents** (board alone, the hand's best line hit,
mean):

| | No hand trap | Ash | Veiler | Ghost Ogre | Droll | Skull Meister | Nibiru |
|---|---|---|---|---|---|---|---|
| Uses it at the worst point for us | 225 | 39 | 62 | 83 | 62 | 155 | 48 |
| Uses it at the first good chance | 224 | 63 | 91 | 180 | 67 | 163 | 95 |

- Every card takes less. Ghost Ogre and Nibiru change most: one now waits for Toon
  World, the other comes at the fifth summon and not at the worst one.
- **One Ash or Veiler still ends a hand that has one card to play.** A starter alone
  keeps 8 of 223 after Ash and 14 after Veiler (the expected reading, below), because
  the first effect it activates is the one that matters. The hands that changed are those with a second card: a starter
  with a Toon fetcher keeps 148 of 237 after Ash, with One for One 193 of 245, with
  Apprentice 136 of 255.
- Over everything the opponent may hold, a list keeps 0.61 of its board against one hand
  trap, 0.36 against two, 0.23 against three.
- A further hand trap beyond the three scored leaves 0.90 of what was left. The 0.68 of
  the sections above is gone, and so is its hold on the result: with that share at 0 or
  at 1 the best list of the main table is still first or second.

**Zach's two hands** (total, kept cards at 25; the best line hit, then the best of the
three lines once hit):

| | Berfomet hand, one Gazelle | two Gazelle | Coatl hand, one Gazelle | two Gazelle |
|---|---|---|---|---|
| No hand trap | 230 | 305 | 335 | 335 |
| Ash | 135, 220 | 220, 230 | 225, 225 | 310, 310 |
| Veiler | 135, 145 | 235, 240 | 135, 135 | 135, 280 |
| Ash and Veiler | 115, 115 | 240, 240 | 100, 100 | 70, 230 |
| Droll | 135, 140 | 135, 135 | 105, 145 | 105, 115 |

With Ash and Veiler both held, the Veiler goes on Gazelle and the Ash on Apprentice:
his scenario with the two cards the other way round, as his answer has it. The
Berfomet hand ends on 115 with one Gazelle, the number of the pinned check, and on 240
with two. Under the other opponent a run gave this hand 15 to 25.

**The count** (1,138 lists: both cores, the copies varied before and one to three
Gazelle; 35 kinds, 116 of the 130 hands exactly one of them). The reading that follows
Zach's player is "expected": each hand takes the one line worth most over everything
the opponent may hold. In 44 of the 130 hands that is not the hand's highest line, and
it gives up 27 points with no hand trap there (90 at most). At 25 a kept card:

| | Expected | Blind (highest line, hit) | Aware (best line once hit) |
|---|---|---|---|
| Best list | 14-non-engine core, 2 Chimera Fusion, 3 Apprentice, 13 non-engine: 117.5 | 14-non-engine core, no Apprentice, One for One, 2 Gazelle, 15 non-engine: 113.4 | 14-non-engine core, 3 Chimera Fusion, 3 Apprentice, 12 non-engine: 127.5 |
| 14-non-engine list as it is | 117.4 (2nd of 1,138) | 109.6 (224th) | 126.4 (13th) |
| Imported list as it is | 110.6 (674th) | 108.1 (472nd) | 118.5 (946th) |
| The 14-non-engine core for the imported one, the rest the same | +1.1 | +0.1 | +2.9 |
| One more Bifrost for a non-engine card | -1.3 to -1.8 | -1.5 to -1.9 | -1.2 to -1.7 |
| Terraforming (imported core, 14-non-engine core) | -1.5, -1.7 | -1.7, -1.8 | -1.3, -1.5 |
| A second Chimera Fusion (the two cores) | -0.5, 0.0 | -0.4, +0.1 | -0.3, +0.4 |
| A first Apprentice (the two cores) | +0.7, +0.2 | -0.2, -0.7 | +1.3, +0.6 |
| One for One (the two cores) | -0.8, -0.4 | -0.7, -0.1 | -0.7, -0.4 |
| A second Gazelle (the two cores) | -1.8, -1.5 | -0.2, +0.9 | -0.6, -0.6 |

- **The answer of the sections above does not stand.** "The imported core with as many
  non-engine cards as the build space allows" was the other opponent's answer. Under
  this one the imported list as it is sits between 472nd and 946th of the 1,138 lists,
  and the 14-non-engine list near the top in two readings of three.
- **What holds in all three readings.** Bifrost and Terraforming each cost a slot,
  1.2 to 1.9 a copy; the imported list runs three of them. The larger Chimera package
  (three Swordknight, three Coatl) is level or ahead at the same non-engine count. A
  second Chimera Fusion is level (-0.5 to +0.4) and One for One a little behind. The
  best list holds 12 to 15 non-engine cards, not 19.
- **The number of non-engine cards is flat at 25.** The twelve best lists of the
  expected count run from 12 to 19 non-engine cards within 0.8 of each other, which is
  less than the search can tell apart. Below 25 a card the best lists hold 9 to 12, at
  35 and 50 the imported core at 19 is best again. So the weight still decides the
  count of non-engine cards, but at Zach's 25 it no longer pushes it to the top.
- **What the readings disagree on, and so is not decided:** Apprentice and the second
  Gazelle. Each is within a point of level, with the sign changing between readings.
  These rest on few hands (Apprentice alone on four) whose single numbers move by 30 or
  more from one search to the next.

**Gazelle.** A second copy in the Deck changes little for most hands: the mean of the
123 moves by -1 to +11 points card by card. Beside one other card it lifts the total
with no hand trap by 30 to 50 on four hands of seven (and lowers it by 15 and 20 on
two, which is the search), and after Ash or Veiler six of the seven end on the same
number with either deck, 80 to 130; the seventh, with Apprentice, fell from 155 to 85.
Where it paid is Zach's three-card hand: 115 to 240 against Ash and Veiler. **The count cannot see that**: it
values a hand with three playable cards as its best two. So its "-1.5 for a second
Gazelle" is the price of the slot with the gain left out, and the question it leaves is
how often a list opens Gazelle beside two other playable cards and what those hands do,
which no run here has scored.

**Limits, in order of weight.**

1. Three-card hands (above, and for Chimera Fusion as before).
2. The opening search. The Berfomet hand's best line with no hand trap came out at 230
   in this run and 265 in the trial an hour earlier. The opponent held one card more
   in the trial; that changes the search's random path (likely through the names Mind
   Scan may declare; not checked further). Single hands are not repeatable; means over a kind are steadier,
   and kinds with one or two hands are not means.
3. The player after a hand trap lands does not weigh a further one ("The player",
   above). Not built.
4. Ash with no Veiler or Impermanence beside it is used on the first effect it can
   negate. That is my reading of "wait on the ash". If the opponent holds it past a
   starter's first search, the Ash column rises and one-card hands are worth more.
5. The Fuwalos numbers are the old ones (`g4_fuwalos`): Fuwalos was already used at its
   first chance, but those five hands were not scored again and their price is still
   not derived.


## Open problems, in order

1. **Decide how hands are searched.** The one-card hands have now been run both ways
   and each way wins somewhere. Options: run the two-card hands both ways and keep the
   higher score for each (twice the time); or add to each hand one search that starts
   from the policy carried between hands (a third more time). Until then the "Best
   known" column above is the one-card result to use. Zach, 2026-12-01, on running the
   pairs a second time: "For now we'll say no". So the two-card scores stay
   single-run lower bounds until that is revisited.
2. **Separate "the search fell short" from "the hand is weaker"** for the hands that
   find Toon World instead of Rabbit (finding 5). The search has no line to follow
   there. The first run's better scores for Toon Table of Contents, Toon World and
   Terraforming show the rerun did fall short on them.
3. **Two-card hands the pairs do not cover.** Fiend non-engine cards as Chimera Fusion
   material are not covered by pairs of engine cards. The scoring also lets a search
   fuse two hand traps into Guardian Chimera for a net gain (two-card run above).
4. **Ash Blossom in the build comparison.** Every hand now has a score against the Ash
   (section above), but `compare_builds.py` does not read it yet, so builds are still
   compared without disruption. Whether the player should be modelled as playing around
   the Ash is undecided; today they do not.
5. **Build comparison.** `compare_builds.py` values a hand by its best one- or two-card
   combination, measured on the imported decklist. A build with fewer copies of a card
   that a line fetches from the Deck (the second Rabbit, the second and third Toon
   World) may do worse than that says. Normal Summon contention between two starters is
   only captured where the pair was scored together.
6. **Scoring weights** other than the hand-trap weight are first guesses: boss 50,
   interaction 30, monster 5, Graveyard target 10. Mind Scan is scored without its
   conditions. The lists in `config/toon_chimera_evaluation.json` have not been reviewed
   by Zach.

## Cost

Measured 2026-12-01 on seven searches of 1,800 lines each (a strong one-card hand
guided and unaided, a searcher hand, two strong and weak pairs, two bricks), then
again after the changes below. Machine: 8-core M2, 24 GB.

**Where the time went.** Every line started a new duel, and the engine cannot copy
or reset one.

| | Share of time |
|---|---|
| The engine compiling its Lua scripts for the new duel | 57% |
| Playing the game | 23% |
| Adding cards, creating and destroying the duel | 8% |
| Python: reading messages, building options, the policy | about 10% |

A duel cost 13 ms before its first move. 11 ms of that was the shared rules scripts
(`utility.lua` and the `proc_*.lua` files), not the deck's own 40 card scripts (under
2 ms).

**Where the effort was wasted.**

| Search | Lines | Distinct lines | Repeats | Final answer first found at line |
|---|---|---|---|---|
| Rabbit, unaided | 1,800 | 244 | 86% | 2 |
| Terraforming, unaided | 1,800 | 143 | 92% | 21 |
| Evil Box (brick), unaided | 1,800 | 5 | 100% | 285 |
| Evil Box + Toon Terror (brick), Rabbit waypoints | 1,800 | 11 | 99% | 171 |
| Rabbit, Rabbit waypoints | 1,800 | 1,165 | 35% | 543 |
| Swordknight + Nightmare Apprentice, Swordknight waypoints | 1,800 | 1,042 | 42% | 536 |
| One for One + Toon World, Rabbit waypoints | 1,800 | 1,107 | 38% | 829 |

Most lines a search plays are exact repeats of a line it has already played, more so
the longer it runs (58 to 78% of a guided search's last quarter). A brick hand cost
almost as much as a combo hand: five two-action lines, 1,800 times, three searches
over.

**What was changed (all exact: the same lines, scores and boards as before).**

1. **A line played before is not played again** (`LinePlayer.memory`). The player
   remembers every decision point it has reached and the choices open there, follows a
   line through what it remembers without the engine, and starts a duel only when a
   line goes somewhere new. One player serves all three searches of a hand.
2. **Shared scripts are loaded once per duel, not twice.** `utility.lua` loads the
   `proc_*.lua` files itself; our preload list loaded 13 of them again. A duel now
   costs 9.8 ms to create, down from 13.
3. **Card data and names are read from the database once**, not about 200 times a
   line.

**Checked.** Five searches played exactly the same sequence of lines with the memory
as without, and four of them were compared line by line with the code before these
changes. 16 pairs taken at even spacing from the two-card run were scored again and
came out identical to that run in every field. Tests for the memory are in
`tests/integration/test_policy_search.py`.

**Result.**

| | Before | After |
|---|---|---|
| Strong guided search (Rabbit with its waypoints) | 47.5 s | 28.1 s |
| Weak hand, unaided (Terraforming) | 23.7 s | 1.9 s |
| Brick pair | 19.5 s | 0.2 s |
| Recovery searches after the Ash (one hand) | 8.2 s | 1.7 s |
| A pair, three searches, on four workers (16 sampled pairs) | 29 s | 8 s |

So the two-card run that took 5,408 seconds for its first 51 pairs in one process
would now take about 23 minutes in all on four workers.

**Not done.**

- What is left is duels for lines that really are new, and each still replays its
  whole line from the first move. Copying a ready duel by forking the process was
  measured at 1.6 ms against 9.8 ms to create one, and the copy plays on correctly;
  it would take perhaps another quarter to a third off strong hands. Not built.
- All three searches per hand were kept. In the two-card run, dropping the unaided
  search would have lowered 21 of 175 pairs, the Rabbit-guided one 70 and the
  Swordknight-guided one 48.
- 2 to 10% of lines end at a prompt the search does not answer (declaring a card
  name or a number). They are thrown away. That is a gap in what the search can
  play, not a cost.
- Hands are independent, so `evaluate_hands.py --workers 4` scores four at once, one
  engine process each. Zach, 2026-12-01: more compute is fine "as long as the
  computer is still fine and has no risk of crashing"; four low-priority processes
  on this machine's four performance cores is what has been measured.
