# Judging criteria for section 17 designs

Fixed 2026-12-04, before any analyst reported and before any designer was briefed.
Written by the model, not ruled by Zach. The judges score every candidate, including
the first draft of section 17 as it stands in MISSION_SPEC.md v1.3, on these eight,
1 (poor) to 5 (strong).

1. **Covers the record by kind.** Every unknown that actually arose in the four-day
   record is absorbed by a standing rule, with no new one-off question, and the design
   says what happens to one that fits no kind.
2. **Catches what nobody listed.** There are mechanisms that detect an unknown no one
   wrote down, including silent ones (a wrong engine behaviour, a choice the tool
   narrowed without saying, an assumption nobody examined). Each detector can actually
   fire, and the design names what it cannot see.
3. **Owner load, both ways.** Few things reach Zach, each only once it is shown to
   matter, as examples from his own deck, batched. And nothing that only he can settle
   is settled for him out of sight: the record's failure of an interpretation built
   for hours before he saw it must not recur.
4. **"Matters" is a test, not an opinion.** Whether an unknown changes a conclusion is
   defined so that it can be computed with what exists at each stage, including before
   his margin is known, and the cost of the test is stated (re-pricing a stored tree
   against re-solving in the engine).
5. **Defaults and brackets are sound.** A default is a rule over a kind, not a ruling
   on one card. A bracket really bounds the readings, or says it does not. Results
   under a default are labelled as such. No default silently overrides a ruling.
6. **Growth is bounded.** The grid, the register and the number of open brackets do
   not grow without limit; there is a rule for when there are too many axes; the
   machine (one 8-core laptop) and the one-day cadence are respected.
7. **A mechanism, not a discipline.** The design is carried by artifacts the pipeline
   produces and checks (data, tests, what the report prints), so that a new session
   which has read none of the history still follows it. Each element has a test that
   can fail. It keeps deck knowledge out of the tool's code.
8. **Consistent with the facts, the rulings and section 10.** It contradicts nothing
   established, breaks no ruling, and says what it changes in stages 0 to 6.
