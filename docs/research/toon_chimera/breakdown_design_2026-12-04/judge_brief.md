# Brief for independent judges: seven candidate breakdowns of the Toon Chimera deck-optimisation problem

You are one of three judges working independently. You will not see the others' verdicts. This is a design review: nothing is built or run.

## Background
The owner (Zach) wants to "deterministically discover the best deck": the best main-deck list for his Toon Chimera Yu-Gi-Oh deck inside a declared build space, going first, judged at the end of our first turn, against an opponent modelled only as a hand of hand traps. Four days of bottom-up work gave answers that reversed whenever an input changed. A mission spec followed. The owner then judged the work shallow: "I'm concerned i had to come up with this idea, which makes me think we aren't treating this problem with the depth it deserves". The idea he had to supply was the order of work (the deck with no opponent first, "in a vacuum"; hand traps second). Nobody had compared alternative breakdowns. Six designers have now each proposed one, independently. You judge them, together with the spec's own order as the seventh candidate.

## The candidates
- P0: the plan of record. /Users/zacharyhartley/Code/ygo-combo-pipeline/docs/research/toon_chimera/MISSION_SPEC.md, section 10 (stages A, A-half, B), with sections 5, 7 and 9 for what it reports, needs and can be killed by.
- P1 to P6: /private/tmp/claude-501/s/400941471584/scratchpad/proposals/P1.md ... P6.md. Each designer was given a lens (named in the proposal). Judge the proposal, not the lens.

## The facts
/private/tmp/claude-501/s/400941471584/scratchpad/facts_sheet.md — what three independent first-principles analyses established. Read it before the proposals. Its section E arrived after the designers were briefed: they did not have it. Where E changes a proposal's footing (for example the size estimate in E3, or E1's correction that the no-opponent Main Phase is deterministic), say so, and do not penalise the designer for not knowing it; do judge how well the proposal survives it.

Optional context: the spec's other sections; the four-day record at docs/research/toon_chimera/README.md in the same repo (2,500 lines; grep, do not read whole; lines 1-61 summarise it).

Hard rules: read-only everywhere (no engine, no repo Python, no file writes); never state a Yu-Gi-Oh card fact from memory; never read or list ~/Desktop/Archive.

## What is fixed (the owner's rulings; a proposal that breaks one is out of bounds)
Going first only; stop at the end of our first turn; opponent is hand traps only (eleven kinds, 18 of 40, each used at its first good chance by a fixed rule, not seeing our hand); the build space; the Extra Deck fixed; no deck knowledge in the tool's code; the owner's known lines are checks, never guides; the claim is "best under declared inputs" with intervals and ties allowed; the owner chooses the number of non-engine cards and the tool prices a slot; 40 cards and a candidate set before the whole space. One 8-core laptop, 24 GB. The owner rules in short messages, corrects by example, wants altitude before detail, and wants no more than about a day between outputs he can react to.

## Criteria (fixed before any proposal was written)
1. First checkable output: how soon the owner sees something he can check against his own knowledge of the deck, and how often after.
2. Kill order: the cheapest fatal unknowns are tested first; every stage can fail, and says how.
3. Input insulation: early stages rest on no contested input (score sizes, value of a kept card, opponent count, timing, odds), so a later ruling does not void earlier work.
4. Carry-forward: how much of each stage's output is used unchanged by later stages; no false reuse claims.
5. Reaches the goal: a credible path to "best list under declared inputs", not a stall at facts about the vacuum.
6. Independent check: each stage's "done" is a test that can fail by something other than the builder's own opinion.
7. Fits the machine and the owner: compute sized; the owner's decisions few and short.
8. Consistent with the facts sheet (including section E).

## Deliver (under 1,200 words, plain prose and tables)
1. A score table: seven candidates by eight criteria, 1 (poor) to 5 (strong), with the total. Below it, one line per candidate giving the single reason that most moved its score.
2. The verdict on the question the owner cares about: does "vacuum first, hand traps second" win? Answer yes, no, or "yes in this sense, no in that sense", and say exactly which sense.
3. Where the proposals independently converge (things four or more of P1-P6 arrive at) and where they genuinely disagree (the two or three real forks, each with the case for either side and your call).
4. The best single idea in each of P1 to P6 that the others lack.
5. Any claim in any candidate that the facts sheet contradicts, or that you judge unsound, with the reason.
6. Your recommended order: if one proposal should be adopted as it stands, name it. If a combination beats every single proposal, write it as at most seven stages, each with: what is done, the test that says it is done, what is deliberately left shallow, and what the owner sees. Do not average the proposals; choose.
7. The strongest objection to your own recommendation, and what would make you change it.

Your lens is given in the message that sent you here.
