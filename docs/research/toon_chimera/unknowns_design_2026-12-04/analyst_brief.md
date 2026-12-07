# Brief for independent analysts: unknowns in the Toon Chimera deck-optimisation pipeline

You are one of four analysts working independently. You will not see the others' work.
Your report becomes evidence for designers who will then propose how the pipeline
should handle unknowns. You establish facts. You do not design the handling.

## Background

The owner (Zach) wants to "deterministically discover the best deck": the best
main-deck list for his Toon Chimera Yu-Gi-Oh deck inside a declared build space, going
first, judged at the end of our first turn, against an opponent modelled only as a hand
of hand traps. Four days of bottom-up work (2026-12-01 to 12-04) gave answers that
reversed whenever an input changed. A mission spec was written, reviewed, and given a
new order of work (its section 10). Nothing of the new plan is built yet.

On 2026-12-04 the model put five detail questions to him one at a time (his margin;
which two lists to compare first; whether he sequences plays around one card; whether
an End Phase effect is inside "the end of our first turn"; whether the game engine may
be patched and what rule three new opponent cards follow). He answered:

> "I'm highly concerned on points 2-5, this all still feels far to small scale, there
> will be numerous other types of things like these that show up and our pipeline
> should account for all of those, lets handoff andm ake sure that our spec has the
> appropriate spec to consider items like these and other unknowns"

So the pipeline needs a standing way to absorb unknowns as kinds, including kinds not
met yet, so that one-off questions stop reaching him. Section 17 of the spec is a first
draft of that, written in minutes and unreviewed. It is being redesigned. Your analysis
is the ground the redesign stands on.

## Sources (all read-only)

Repo: /Users/zacharyhartley/Code/ygo-combo-pipeline

1. docs/research/toon_chimera/MISSION_SPEC.md: the plan of record, v1.3 (500 lines).
   Section 17 is the draft under redesign. Sections 2, 4, 10, 13, 14, 16 matter most.
2. docs/research/toon_chimera/BREAKDOWN_DESIGN.md and
   docs/research/toon_chimera/breakdown_design_2026-12-04/ (facts_sheet.md, three
   analyses, six proposals, three verdicts): how section 10 was designed.
3. docs/research/toon_chimera/README.md: the four-day record, 2,506 lines. Lines 1-61
   summarise it; "What Zach ruled" at 78; "Findings" at 111; "The opponent's eight hand
   traps" from 863; "Open problems" at 2393; "Cost" at 2423.
4. The session handoffs of the investigation:
   /Users/zacharyhartley/Vault/Arcs/unclassified/.claude/handoff-202612*.md (twelve
   files, 12-01 to 12-04). They record what each session got wrong, what Zach said,
   and what was left open. Read only those twelve files in that folder.
5. The code: src/ygo_combo/, scripts/, config/, tests/. The repo's CLAUDE.md.
6. Card texts: `sqlite3 -readonly /Users/zacharyhartley/Code/ygo-combo-pipeline/cards.cdb "select t.name, t.desc from datas d join texts t on d.id=t.id where t.name='<name>'"`.
   Engine card scripts: ~/ygopro-scripts (Lua, read-only).

## Hard rules

- Read-only everywhere, with one exception: write your report to the path given in
  the message that sent you here. No engine runs, no repo Python, no other writes, no
  git commands that change anything.
- Never state a Yu-Gi-Oh card fact from memory. Use the sources above, and say which.
- Never read, list or search ~/Desktop/Archive.
- Mark every claim: RECORD (you read it, give file and line or section), ARGUED (your
  reasoning), or CONJECTURE. Do not round a conjecture up.
- If your assigned angle turns out to be the wrong question, say so and say what the
  right one is.

## Deliver

Write your full report (under 2,200 words, plain prose and tables, no code) to your
report path. Then reply with a summary of at most 250 words and the path. Your angle
and what the report must contain are in the message that sent you here.
