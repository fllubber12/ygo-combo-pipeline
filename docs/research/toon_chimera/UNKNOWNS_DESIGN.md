# Unknowns design: how the pipeline handles what it does not know

**Date:** 2026-12-04. **Status:** proposed. The result is section 17 of
[MISSION_SPEC.md](MISSION_SPEC.md) v1.4. Zach has not ruled on it. Nothing was built
or run.
**Question:** Zach required that the pipeline account for unknowns as kinds, so that
one-off questions stop reaching him (his words, spec section 13). The spec's v1.3
section 17 was a first draft of that. Is it the right design, and if not, what is?

**How it was produced.** The method of [BREAKDOWN_DESIGN.md](BREAKDOWN_DESIGN.md).
Four independent analysts established the ground: every unknown in the four-day
record; where an unknown can enter, from the structure of the claim; where the
existing code decides silently; what happened each time something reached Zach. Six
independent designers each proposed a design, one assigned to defend the first draft
and one given no stance. Three independent judges scored the six and the first draft
on eight criteria written to disk before any analyst reported. Every brief and report
is in [unknowns_design_2026-12-04/](unknowns_design_2026-12-04/); the first draft is
kept there as `draft_U0_section17_v1.3.md`. The model condensed the analyses into
`facts_sheet.md`, re-read four of their claims in the source, and wrote the merge.

Marks: **[U]** unanimous among those asked. **[E]** an estimate, not measured.
**[M]** the model's call at a fork. **[Z]** Zach's words.

## 1. The verdict on the first draft

**Part of it survives. Its way of sorting, its brackets and five of its defaults do
not.** [U, three judges]

Scores, three judges, eight criteria, 5 each (maximum 120): first draft 41;
detection-first 99; no stance 96; sensitivity-first 94; owner's side first 92; built
into the tool 91; the draft's advocate 90. The six proposals sit within nine points
and no judge ranked them by total. No judge adopted a proposal as it stood. Each built
a combination on a different one (built into the tool; sensitivity-first; no stance
with the owner's-side channel), and the three combinations share one core.

- Survives: the pipeline never waits on an unknown; a default is a rule over a kind;
  test before escalating; batched examples from his deck; one register.
- Fails: the eight subject classes as the way to sort. 23 of the record's 60 unknowns
  fit none, and six classes each split across different handling. The designer
  assigned to defend the classes conceded them as a router and kept them only as a
  note of who may settle a thing.
- Fails: "the two extremes bound every reading". The plan is re-chosen at every
  reading, so two ends that agree prove nothing between them; "never uses it" is not
  guaranteed to be our best case; and "worst moment" bounds only if the opponent's
  side is searched exactly (the record has 270 falling to 95 because it was not).
- Fails: closing an unknown because the stage 3 hands showed no change. Four hands can
  show a flip, never that there is none.
- Fails: the draft's defaults for card behaviour (the engine as sole authority), our
  play (no bracket), the tool ("the model decides and records why", which is what was
  done with the approximations that later broke), the End Phase (settled by default,
  though it is the edge of the game he declared), and the Dominus cards (the default
  is the rule he corrected for Ash and Ghost Ogre on 2026-12-03).
- And the draft's rule begins at "classify it", so it never meets the costliest kind
  in the record: a guess nobody knew was a guess.

## 2. What the analysts established

The full list is `facts_sheet.md`. What moved the design:

1. **The record holds 60 unknowns. 29 changed a reported conclusion.** Zach exposed 14
   of those after seeing output; the model's own checks 10; reviewers 4; accident 1.
2. **What cost days was a confident guess of the model's, built on without being
   shown.** 13 unknowns were live a day or more; 11 carried such a guess. Of 15 the
   model flagged when it made them, it tested 3.
3. **Told against shown.** About 63 of the model's choices were reported to him in
   prose; no objection to any is recorded, including the one that was wrong for 29
   hours. Every result or concrete case from his deck put in front of him drew a
   usable reply. Of twelve inputs that changed a conclusion, nine he volunteered or
   gave on seeing output.
4. **Abstract questions mostly failed:** of twelve, one settled as asked.
5. **Handling follows two properties, not subject:** whether something the pipeline
   can run settles it, and whether it changes the tree, only re-prices it, or changes
   nothing computable. The second depends on what a solve stores.
6. **The tool turns "unknown" into "best case for us"** in at least three places: an
   opposing card with no rule is never used; a hand trap whose continuation cannot be
   played is skipped; a line that dies is dropped. The three Dominus cards appear in
   no source, config or test file (re-read by the model).
7. **Twenty-two silent choices in the code beyond the six the spec lists.** Four of
   the six are confirmed and two partly. The End Phase is already inside the turn in
   the present code, by a choice of 2026-12-01 that was reported in prose and never
   ruled (re-read by the model).
8. **No internal check sees an error that both of its routes share.** A named list of
   what only outside evidence can catch is in facts sheet B9.

## 3. Where the six designers converged

All six, independently [U]: handling by the two properties; "matters" as a changed
verdict on the difference between two lists, with his margin reported as a threshold
before he names one; a prompt ledger of options offered against options explored;
loading that stops on a missing script, database row or opponent rule; a fingerprint
on every result; unknown never scored as our best case; his rulings read back to him
as a case from his deck; lists chosen by rule but printed as card counts so that he
can still name one; a check for effects an answer used that no test covers.

Five of six: a file of his rulings verbatim; the register seeded from the 60 recorded
unknowns and the 22 silent choices.

## 4. The forks, and how each was called [M]

1. **Store more, so that a ruling selects a result instead of voiding one; or keep one
   fixed-rule tree and re-solve per reading.** One designer stored "use or hold" at
   every opposing window by default, and one if affordable. Against: the engine cannot copy a duel, so
   every branch is a replay, and the size is unmeasured. All three judges made the
   same split, and it is adopted: both end-of-turn snapshots, all eleven kinds and
   every offered window are always stored (cheap; the code already records offers);
   exploring "use or hold" is measured on stage 3's four hands and adopted only if
   affordable. One judge's switch: under about ten times the fixed-rule tree. [E]
2. **A gate or a meter on an unshown reading.** Four designers capped the machine time
   that may rest on a reading he has not seen (three at a machine-day, one at four
   machine-hours). One refused the solve until the reading is rendered on one of his
   hands. The engineer judge added up the results built under the wrong opponent of
   2026-12-02: about 30 core-hours, under four hours of this laptop [E]. A machine-day
   meter would not have fired; the cost was session time and conclusions. Called: the gate, pilot
   hands excepted. It waits on a rendering that takes minutes, not on his answer.
3. **Too many open unknowns: freeze the least important at their defaults, or carry
   them as width.** Four designers froze. The decision-science judge: the ranking that
   picks what to freeze is made one unknown at a time, so one that flips a verdict
   only together with another ranks last and is frozen. Called: width in the claim,
   with a second column "at the readings in force", labelled conditional, so that a
   daily output survives. That judge's own objection, that width may leave everything
   undecided for weeks, is recorded in section 17.9 with the condition that reopens
   the call.
4. **Show his readings always, or only when a verdict changes.** Before stage 3 no
   tree exists, so "only when it changes" cannot be tested during exactly the days a
   wrong reading is being built on. Called: always, for readings that change the tree;
   readings that are sizes are swept and shown as the deck each implies.
5. **An approximation: a proven bound or no verdict; or an error measured on sample
   hands.** Called: the first. A sampled error is "no flip found" again.
6. **A daily page of shown forms, or asked items only.** The owner's-advocate judge
   chose the page, with a fallback to asked items only. Called: the page, because it
   is the daily output the spec already promises and because his corrections in the
   record came from those forms. This is the fork most his to overrule (section 6).

## 5. What the judges struck from every proposal

Carried into section 17 as limits, not as mechanisms:

- The "footprint" that closes an unknown without a run is not free and not early: the
  set of hands an unknown touches comes from a solve, and the score range does not
  exist before stage 4. Closures must be summed against the gap, not judged singly.
- "Never our best case" protects a value, not a difference. A pessimistic point
  favours the list that touches the unknown less. Only width is neutral.
- Sorting re-pricing from tree-changing by a sample test shows dependence, never its
  absence. It is set by where the parameter is read, and then checked.
- A constant written in code binds no input, so no loader or ledger sees it. Every
  proposal that claimed to catch the End Phase capture point that way was wrong: it is
  caught only because the analysts seeded it.
- A missing script is normal for many cards; the refusal must key on effect cards.
- "The report refuses to render" binds only output that goes through the generator,
  and the record's outputs were prose. The pre-commit hook is the place that can
  enforce the result format.
- Disciplines presented as mechanisms: the fresh reader; any "shown" flag; a rule that
  a session may ask only generated questions; that he reads the page.
- No proposal can close the engine's unset TCG timing flags. The honest output is a
  printed condition and outside evidence.

## 6. For Zach to rule

1. **Does this section 17 stand?** The whole of it is the model's reading of his
   sentence, so by its own rule it is shown here as a case and not asked in the
   abstract: section 17.8 lists what becomes of the five questions of 2026-12-04 and
   of every other open item. One is decided without being shown to him (engine
   patching); the rest are derived, swept or drafted and then shown; none is asked.
2. **Inside that, the one fork that is most his:** whether he wants the daily page of
   shown forms that need no reply (called yes above), or decisions only.

Not put to him: his margin (reported as bands from stage 0; he may name one at any
time); every other item of section 17.8.

## 7. Corrections this implies to the rest of the spec (not applied)

- Section 4: the input grid becomes the register's open Sweeps and Branches. The
  "reading [P]" marks become entries with a reading card each.
- Section 5: gains the two columns per conclusion, the weakest warrant per conclusion,
  and the printed list of what no internal check can see.
- Section 8, principle 2: gains "an unknown is width, never our best case". Principle
  6: the daily output is the generated page.
- Section 10: the sentence that the turn's end cannot be re-priced no longer holds
  once both snapshots are stored. Stage tests gain the additions of section 17.7.
- Section 14: item 7 (engine patching) is the tool's and is not his to rule. Item 8
  (Dominus) is a reading card at stage 1.
- Section 16: its four questions become register entries.
- The corrections [BREAKDOWN_DESIGN.md](BREAKDOWN_DESIGN.md) section 8 proposed to
  sections 5, 7 and 9 are still not applied.

## 8. Outside the repo

Two things in the working harness bear on this design and are not the spec's to fix.
A hook makes a session's turn end on a question, and one session records putting the
same two questions to Zach turn after turn because of it; under section 17 a turn
should be able to end on a pointer to the page. And every ruling of the four days
went by chat, with no decision record made: the rulings file of section 17.4 is the
repo's answer, and does not replace whatever record the vault requires.

## 9. What to expect

The first effect is at stage 0, with no engine: the register seeded with 82 entries,
his rulings in one file with the seven readings that were never checked, and his
margin reported as bands. The first thing he should see that is new in kind is at
stage 1: his own lines under two readings of his own words, before anything is solved
on either.
