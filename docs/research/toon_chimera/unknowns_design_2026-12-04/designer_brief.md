# Brief for independent designers: how the pipeline handles unknowns

You are one of six designers working independently. You will not see the others' work.
An independent panel will judge all six proposals, and the existing first draft, on the
criteria below. This is a design exercise: nothing is built or run.

## The problem

The owner (Zach) wants to "deterministically discover the best deck": the best
main-deck list for his Toon Chimera Yu-Gi-Oh deck inside a declared build space, going
first, judged at the end of our first turn, against an opponent modelled only as a hand
of hand traps. Four days of bottom-up work gave answers that reversed whenever an input
changed. A mission spec was written and reviewed, and its order of work (section 10)
was designed by independent designers and judges and accepted by him. Nothing of the
new plan is built yet.

The model then put five detail questions to him one at a time: his margin (how small a
difference between two lists would make him switch); which two lists to compare first;
whether he sequences his plays to have one card face-up early; whether an End Phase
effect is inside "the end of our first turn"; whether the game engine's source may be
patched, and what rule three newly added opponent cards follow. He answered:

> "I'm highly concerned on points 2-5, this all still feels far to small scale, there
> will be numerous other types of things like these that show up and our pipeline
> should account for all of those, lets handoff andm ake sure that our spec has the
> appropriate spec to consider items like these and other unknowns"

So: the pipeline, and the spec that governs it, must have a standing way to absorb
unknowns as kinds, including kinds nobody has met yet, so that one-off questions stop
reaching him. The opposite failure is also on the record and must not come back: "Rulings
were short, and the model's interpretation of each was built for hours before he saw
it" (spec section 2).

## What is under question

Section 17 of the spec: how the pipeline handles unknowns. The version in the spec
(v1.3) is a first draft written in the last minutes of a session, unreviewed: a rule in
seven steps (classify, default, bracket, measure whether it matters, close or escalate,
register), eight classes A to H, and a list of ways an unlisted unknown gets caught. It
is ONE CANDIDATE. It has to win on the merits. Do not defer to it and do not reject it
for novelty's sake.

You are designing the mechanism: what an unknown is in this pipeline; how one is
noticed; what happens to it without the owner; how it is decided whether it matters;
what reaches the owner, when and in what form; what is recorded and what the report
says; how all of that is enforced so that a new session that has read none of this
history still follows it; and how it fits the seven stages of section 10.

## What is fixed (the owner's rulings; do not redesign these)

Going first only; the game stops at the end of our first turn; the opponent is
non-engine only (eleven kinds of hand trap, 18 of a 40-card deck, each used at its
first good chance by a fixed rule, not seeing our hand); the build space file; the
Extra Deck is fixed; the tool carries no deck knowledge in its code; the owner's known
lines are checks, never guides; the claim is "best under declared inputs", with
intervals and ties allowed; the owner chooses the number of non-engine cards and the
tool prices a slot; 40 cards and a candidate set before the whole space; the order of
stages in section 10; and the requirement quoted above. If you think a ruling makes the
goal unreachable, say so in one paragraph and design within it anyway.

## Read (read-only)

Repo: /Users/zacharyhartley/Code/ygo-combo-pipeline. Folder for this exercise:
docs/research/toon_chimera/unknowns_design_2026-12-04/

1. unknowns_design_2026-12-04/facts_sheet.md: what four independent analyses
   established today (the inventory of unknowns that actually arose; the structure of
   where an unknown can enter; the silent choices in the existing code; what happened
   each time something reached the owner). Read this first. Treat RECORD items as
   facts, ARGUED and CONJECTURE items as claims. The four full analyses are beside it
   (analysis_1 to analysis_4) if you need the detail behind an item.
2. docs/research/toon_chimera/MISSION_SPEC.md: the plan of record, v1.3. Section 17 is
   the draft. Sections 2, 4, 5, 8, 9, 10, 13 and 14 are what it has to fit.
3. docs/research/toon_chimera/BREAKDOWN_DESIGN.md: how section 10 was reached, and the
   facts about the game (its sections 2 and 3).
4. Optional: docs/research/toon_chimera/README.md, the four-day record, 2,506 lines.
   Do not read it whole; grep it. Lines 1-61 summarise it.
5. Optional: the code under src/ygo_combo/ and config/; card texts by
   `sqlite3 -readonly /Users/zacharyhartley/Code/ygo-combo-pipeline/cards.cdb "select t.name, t.desc from datas d join texts t on d.id=t.id where t.name='<name>'"`.

Hard rules: read-only everywhere. No engine, no repo Python, no file writes at all:
your reply is the proposal and it is saved for you.
Never state a Yu-Gi-Oh card fact from memory (use the facts sheet, the spec or
cards.cdb). Never read or list ~/Desktop/Archive.

## Machine and owner

One 8-core laptop, 24 GB. The owner rules in short messages, corrects by example, wants
altitude before detail, and has asked that no more than about a day pass between
outputs he can react to. He has a standing instruction that the model works
autonomously and he gives decisions only. He will answer judgment questions about end
boards. The work is done by AI sessions that start with no memory of earlier ones
except what is written in the repo.

## Criteria the panel will use (fixed before any analysis or proposal was written)

1. Covers the record by kind: every unknown that actually arose in the four-day record
   is absorbed by a standing rule, with no new one-off question, and the design says
   what happens to one that fits no kind.
2. Catches what nobody listed: there are mechanisms that detect an unknown no one wrote
   down, including silent ones (a wrong engine behaviour, a choice the tool narrowed
   without saying, an assumption nobody examined). Each detector can actually fire, and
   the design names what it cannot see.
3. Owner load, both ways: few things reach Zach, each only once it is shown to matter,
   as examples from his own deck, batched. And nothing that only he can settle is
   settled for him out of sight: the record's failure of an interpretation built for
   hours before he saw it must not recur.
4. "Matters" is a test, not an opinion: whether an unknown changes a conclusion is
   defined so that it can be computed with what exists at each stage, including before
   his margin is known, and the cost of the test is stated (re-pricing a stored tree
   against re-solving in the engine).
5. Defaults and brackets are sound: a default is a rule over a kind, not a ruling on
   one card. A bracket really bounds the readings, or says it does not. Results under a
   default are labelled as such. No default silently overrides a ruling.
6. Growth is bounded: the grid, the register and the number of open brackets do not
   grow without limit; there is a rule for when there are too many axes; the machine
   and the one-day cadence are respected.
7. A mechanism, not a discipline: the design is carried by artifacts the pipeline
   produces and checks (data, tests, what the report prints), so that a new session
   which has read none of the history still follows it. Each element has a test that
   can fail. It keeps deck knowledge out of the tool's code.
8. Consistent with the facts, the rulings and section 10: it contradicts nothing
   established, breaks no ruling, and says what it changes in stages 0 to 6.

## Deliver (under 1,600 words, plain prose and tables, no code)

Reply with the whole proposal and nothing else. Begin it with a heading line that
starts with "# " and names your lens.

1. **What an unknown is, and its kinds.** Your definition, and your scheme for sorting
   unknowns (by subject, by property, by handling path, or no sorting at all), with the
   reason it is the right cut. At most ten kinds or paths.
2. **The life of an unknown,** step by step, from the moment it is noticed (or not
   noticed) to the moment it is closed, an axis of the report, or in front of the
   owner. For each step: who or what does it, what artifact it leaves, and the test
   that says it was done.
3. **The test for "matters".** Exactly what is computed, on what, at what cost, and
   what is said while the owner's margin is unknown.
4. **What reaches the owner.** The complete list of conditions under which something
   goes to him, the form it takes, and how his answer is read back to him so that a
   misreading shows within a day. And the complete list of what never goes to him.
5. **How an unknown nobody listed is caught.** Each detector: what it watches, what
   makes it fire, what it cannot see.
6. **How it is enforced:** the artifacts (files, schemas, tests, report sections), so
   that it survives a session with no memory. What a new session reads first.
7. **Worked through the record.** Take the five questions of 2026-12-04 and at least
   five other unknowns from the facts sheet's inventory, of different kinds, including
   at least two that were silent for a long time. Show what your design does with
   each: where it is caught, what is decided without the owner, what he sees.
8. **What changes in section 10's stages** and in the rest of the spec.
9. **The strongest objection to your own proposal,** and your honest answer. If the
   objection wins in some case, say which.
10. **One thing nobody has asked** that this problem needs.

Your lens is given in the message that sent you here. Argue from it honestly: if your
lens loses on a point, concede the point.
