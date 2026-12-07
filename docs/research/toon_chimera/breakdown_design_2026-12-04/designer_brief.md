# Brief for independent designers: break down the Toon Chimera deck-optimisation problem

You are one of six designers working independently. You will not see the others' work. An independent panel will judge all six proposals on the criteria below. This is a design exercise: nothing is built or run.

## The problem
The owner (Zach) wants to "deterministically discover the best deck": the best main-deck list for his Toon Chimera Yu-Gi-Oh deck inside a declared build space, going first, judged at the end of our first turn, against an opponent modelled only as a hand of hand traps. Four days of bottom-up work produced answers that reversed every time an input changed. A mission spec was then written and reviewed. The owner accepted it but judged the work shallow, in his words: "I'm concerned i had to come up with this idea, which makes me think we aren't treating this problem with the depth it deserves". The idea he had to supply was the order: solve the deck with no opponent first ("in a vacuum"), bring hand traps in second. Nobody compared alternative breakdowns. That is your job.

## What is under question
The decomposition of the problem into sub-problems, the ORDER they are attacked in, and how DEEP each stage goes before the next starts (what "done" means for it). The spec's current order (its section 10: vacuum, then knockouts, then hand traps) is ONE CANDIDATE. It has to win on the merits. Do not defer to it and do not reject it for novelty's sake.

## What is fixed (the owner's rulings; do not redesign these)
Going first only; the game stops at the end of our first turn; the opponent is non-engine only (eleven kinds of hand trap, 18 of a 40-card deck, each used at its first good chance by a fixed rule, not seeing our hand); the build space file; the Extra Deck is fixed; the tool carries no deck knowledge in its code; the owner's known lines are checks, never guides; the claim is "best under declared inputs", with intervals and ties allowed; the owner chooses the number of non-engine cards and the tool prices a slot; 40 cards and a candidate set before the whole space. If you think a ruling makes the goal unreachable, say so in one paragraph and design within it anyway.

## Read (read-only)
1. /private/tmp/claude-501/s/400941471584/scratchpad/facts_sheet.md — what three independent first-principles analyses established today. Treat PROVEN items as facts, ARGUED and PREDICTION items as claims. Read this first.
2. /Users/zacharyhartley/Code/ygo-combo-pipeline/docs/research/toon_chimera/MISSION_SPEC.md — the plan of record, v1.1 (25 KB). Sections 2, 5, 7, 9, 10, 14, 16 matter most.
3. /Users/zacharyhartley/Code/ygo-combo-pipeline/docs/research/toon_chimera/README.md — the four-day record, 2,500 lines. Do not read it whole; grep it. Lines 1-61 summarise it; "Findings" is at 111; "The first-chance run, read" at 2279; "Cost" at 2423.
4. Optional: config/toon_chimera_build_space.json, config/toon_chimera_deck.json in the same repo; card texts by `sqlite3 -readonly /Users/zacharyhartley/Code/ygo-combo-pipeline/cards.cdb "select t.name, t.desc from datas d join texts t on d.id=t.id where t.name='<name>'"`.

Hard rules: read-only everywhere (no engine, no repo Python, no file writes); never state a Yu-Gi-Oh card fact from memory (use the facts sheet or cards.cdb); never read or list ~/Desktop/Archive.

## Machine and owner
One 8-core laptop, 24 GB. Today's inexact search costs about 5 core-minutes a hand; a duel costs about 10 ms to create and the engine cannot copy or reset a duel (forking a process was measured at 1.6 ms). The owner rules in short messages, corrects by example, wants altitude before detail, and has asked that no more than about a day pass between outputs he can react to. He will answer judgment questions about end boards.

## Criteria the panel will use (fixed before any proposal was written)
1. First checkable output: how soon the owner sees something he can check against his own knowledge of the deck, and how often after.
2. Kill order: the cheapest fatal unknowns are tested first; every stage can fail, and says how.
3. Input insulation: early stages rest on no contested input (score sizes, value of a kept card, opponent count, timing, odds), so a later ruling does not void earlier work.
4. Carry-forward: how much of each stage's output is used unchanged by later stages; no false reuse claims.
5. Reaches the goal: a credible path to "best list under declared inputs", not a stall at facts about the vacuum.
6. Independent check: each stage's "done" is a test that can fail by something other than the builder's own opinion.
7. Fits the machine and the owner: compute sized; the owner's decisions few and short.
8. Consistent with the facts sheet.

## Deliver (under 1,300 words, plain prose and tables, no code)
1. Your sub-problem map: a table of the sub-problems as YOU see them (at most 12): what goes in, what comes out, what it is sensitive to, what it is provably not sensitive to. Do not copy the spec's list.
2. Your breakdown and order: the stages in sequence. For each: what is done; how deep (the test that says it is done, and what is deliberately left shallow); what the owner gets to react to; how it can fail and what happens then; what it hands to later stages.
3. The argument: why this order beats the best alternative you considered. Be specific about what the alternative gets wrong, with reference to the facts sheet or the record.
4. The strongest objection to your own proposal, and your honest answer. If the objection wins in some case, say which.
5. One thing nobody has asked that this problem needs (a missing sub-problem, a wrong assumption in the brief, a cheaper route).

Your lens is given in the message that sent you here. Argue from it honestly: if your lens loses on a point, concede the point.
