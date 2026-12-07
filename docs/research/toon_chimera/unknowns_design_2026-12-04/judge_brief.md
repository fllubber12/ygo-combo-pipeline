# Brief for independent judges: seven candidate designs for how the pipeline handles unknowns

You are one of three judges working independently. You will not see the others'
verdicts. This is a design review: nothing is built or run.

## Background

The owner (Zach) wants to "deterministically discover the best deck": the best
main-deck list for his Toon Chimera Yu-Gi-Oh deck inside a declared build space, going
first, judged at the end of our first turn, against an opponent modelled only as a hand
of hand traps. Four days of bottom-up work gave answers that reversed whenever an input
changed. A mission spec followed; its order of work (section 10) was designed by
independent designers and judges, and he accepted it. Nothing of the new plan is built.

The model then put five detail questions to him one at a time: his margin; which two
lists to compare first; whether he sequences his plays to have one card face-up early;
whether an End Phase effect is inside "the end of our first turn"; whether the engine's
source may be patched, and what rule three new opponent cards follow. He answered:

> "I'm highly concerned on points 2-5, this all still feels far to small scale, there
> will be numerous other types of things like these that show up and our pipeline
> should account for all of those, lets handoff andm ake sure that our spec has the
> appropriate spec to consider items like these and other unknowns"

The opposite failure is also on the record: "Rulings were short, and the model's
interpretation of each was built for hours before he saw it" (spec section 2).

A first draft of the answer was written in minutes as section 17 of the spec. Six
designers have now each proposed a design, independently. You judge them, together with
the first draft as the seventh candidate.

## The candidates

Repo: /Users/zacharyhartley/Code/ygo-combo-pipeline. Folder:
docs/research/toon_chimera/unknowns_design_2026-12-04/

- U0: the first draft. docs/research/toon_chimera/MISSION_SPEC.md, section 17.
- U1 to U6: unknowns_design_2026-12-04/proposal_U1.md ... proposal_U6.md. Each
  designer was given a lens (named in the proposal). Judge the proposal, not the lens.

## The facts

unknowns_design_2026-12-04/facts_sheet.md: what four independent analyses established
(the unknowns that actually arose; where an unknown can enter; the silent choices in
the existing code; what happened each time something reached the owner). Read it before
the proposals. The four full analyses are beside it. The designers had all of it.

Context: the rest of the spec (sections 2, 4, 5, 8, 9, 10, 13, 14);
docs/research/toon_chimera/BREAKDOWN_DESIGN.md; the four-day record at
docs/research/toon_chimera/README.md (2,506 lines; grep, do not read whole).

Hard rules: read-only everywhere. No engine, no repo Python, no file writes at all:
your reply is the verdict and it is saved for you.
Never state a Yu-Gi-Oh card fact from memory. Never read or list ~/Desktop/Archive.

## What is fixed (the owner's rulings; a proposal that breaks one is out of bounds)

Going first only; stop at the end of our first turn; opponent is hand traps only
(eleven kinds, 18 of 40, each used at its first good chance by a fixed rule, not seeing
our hand); the build space; the Extra Deck fixed; no deck knowledge in the tool's code;
the owner's known lines are checks, never guides; the claim is "best under declared
inputs" with intervals and ties allowed; the owner chooses the number of non-engine
cards and the tool prices a slot; 40 cards and a candidate set before the whole space;
the order of stages in section 10; the requirement quoted above. One 8-core laptop,
24 GB. The owner rules in short messages, corrects by example, wants altitude before
detail, wants no more than about a day between outputs he can react to, and has a
standing instruction that the model works autonomously and he gives decisions only. The
work is done by AI sessions with no memory of earlier ones except what is in the repo.

## Criteria (fixed before any analysis or proposal was written; see criteria.md)

1. Covers the record by kind: every unknown that actually arose is absorbed by a
   standing rule, with no new one-off question; and the design says what happens to one
   that fits no kind.
2. Catches what nobody listed: detectors for an unknown no one wrote down, including
   silent ones. Each can actually fire; the design names what it cannot see.
3. Owner load, both ways: few things reach him, each only once shown to matter, as
   examples from his deck, batched. And nothing only he can settle is settled for him
   out of sight.
4. "Matters" is a test, not an opinion: computable with what exists at each stage,
   including before his margin is known; cost stated.
5. Defaults and brackets are sound: rules over a kind; a bracket really bounds or says
   it does not; results under a default are labelled; no default overrides a ruling.
6. Growth is bounded: grid, register and open brackets; a rule for too many axes; the
   machine and the one-day cadence.
7. A mechanism, not a discipline: carried by artifacts the pipeline produces and
   checks, so that a session with no memory follows it; each element has a test that
   can fail; no deck knowledge in the tool's code.
8. Consistent with the facts, the rulings and section 10; says what it changes in
   stages 0 to 6.

## Deliver (under 1,500 words, plain prose and tables)

Reply with the whole verdict and nothing else. Begin it with a heading line that
starts with "# " and names your lens.

1. A score table: seven candidates by eight criteria, 1 (poor) to 5 (strong), with the
   total. Below it, one line per candidate giving the single reason that most moved
   its score.
2. The verdict on the first draft: does the classify, default, bracket, test, escalate
   rule with eight subject classes survive? Answer yes, no, or "this part yes, that
   part no", and say exactly which.
3. Where the proposals independently converge (things four or more of U1 to U6 arrive
   at) and where they genuinely disagree (the two or three real forks, each with the
   case for either side and your call).
4. The best single idea in each of U1 to U6 that the others lack.
5. Any claim in any candidate that the facts sheet contradicts, or that you judge
   unsound, with the reason. In particular: any bracket claimed to bound that does not;
   any detector that cannot fire; any rule that would have let one of the record's
   long-silent unknowns through.
6. A replay test of your own choosing: pick three unknowns from the facts sheet's
   inventory that you judge hardest (say why), and state what each of the two or three
   leading candidates would have done with each.
7. Your recommended design: if one proposal should be adopted as it stands, name it.
   If a combination beats every single proposal, write it as the section itself would
   read, in outline: the kinds or paths; the life of an unknown; the test for
   "matters"; what reaches the owner; the detectors; the artifacts. Do not average the
   proposals; choose.
8. The strongest objection to your own recommendation, and what would make you change
   it.

Your lens is given in the message that sent you here.
