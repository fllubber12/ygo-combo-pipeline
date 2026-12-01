# Toon Chimera: deck-building investigation

Started 2026-12-01. Status: tooling built and tested, one-card scores not yet
trustworthy, two-card scores not run, no builds compared.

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
| Opponent's single hand trap | same (`--hand-trap`) | Works at test scale; not yet used for any result |
| Zach's two lines, as waypoints and as stored actions | `config/lines/toon_chimera_{rabbit,swordknight}.{txt,actions.json}` | Replayed exactly in `tests/integration/test_policy_search.py` |
| Scoring: board after the End Phase, kept hand traps, conditions for interaction | `config/toon_chimera_evaluation.json`, `engine/state.py` | Weights are first guesses except the hand-trap weight (Zach: "closer to equal") |
| Many hands at once | `scripts/evaluate_hands.py` | Works; defaults changed after the run below |
| Build comparison | `src/ygo_combo/build_analysis.py`, `scripts/compare_builds.py`, `config/toon_chimera_build_space.json` | Unit-tested; dry-run only, no real result |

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
6. **Carrying what one hand taught over to the next made the search worse.** See the
   run below.

## The one-card run of 2026-12-01 (not trustworthy)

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

**The Rabbit row is wrong, and the rows around it are suspect.** The stored Rabbit line
ends on a board that scores far higher. Rescoring the same Rabbit hand afterwards at
`--iterations 30,60` with the Rabbit waypoints:

| Policy the search started from | Waypoints passed | Board (with hand traps at 25) |
|---|---|---|
| None | 48 of 48 | 290 |
| The two taught lines only | 48 of 48 | 290 |
| The shared policy after the 19-hand run | 19 of 48 | 220 |

So the shared policy degraded the search, and `30,30` was too small. `evaluate_hands.py`
now defaults to `30,60`, one pass and no carrying over. What the table does show is
which cards do something on their own and which are bricks; the bricks agree with
Zach's description of the deck.

Every score is a board the engine reached, so every score is a lower bound.

## Open problems, in order

1. **Rerun the one-card hands** with the new defaults and check that Rabbit and
   Swordknight reach their stored boards. This is the acceptance test for the scoring.
2. **Separate "the search fell short" from "the hand is weaker"** for the hands that
   find Toon World instead of Rabbit (finding 5). The search has no line to follow
   there.
3. **Run the two-card hands** (about 190 pairs; at `30,60` with three searches each,
   roughly two minutes a pair, so six hours at low priority). Not started. Fiend
   non-engine cards as Chimera Fusion material are not covered by pairs of engine cards.
4. **Ash Blossom.** `worst_interruption` exists and is tested but no hand has been
   scored with it. The player is assumed to follow their best line without knowing about
   the Ash and to recover from wherever it lands.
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

A line takes about 20 ms to play, almost all of it the engine loading its scripts for a
new duel; the engine cannot copy a duel in progress, so every line starts from a new
one. One search at `30,60` is 1,800 lines, about a minute. Engine runs are kept to one
low-priority process.
