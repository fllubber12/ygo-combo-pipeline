# Judge 1 verdict: the engineer who would have to build it

Read for this verdict: `facts_sheet.md`, `analysis_3_silent_choices.md`, all seven candidates, and `policy_search.py`, `first_chance.py`, `combo_enumeration.py`, `interface.py`, `scripted_duel.py`. Nothing was run.

## 1. Scores

| | C1 | C2 | C3 | C4 | C5 | C6 | C7 | C8 | Total |
|---|---|---|---|---|---|---|---|---|---|
| U0 | 2 | 1 | 2 | 2 | 1 | 2 | 1 | 2 | 13 |
| U1 | 4 | 4 | 4 | 4 | 4 | 3 | 3 | 4 | 30 |
| U2 | 4 | 4 | 4 | 5 | 4 | 3 | 3 | 4 | 31 |
| U3 | 4 | 5 | 4 | 4 | 4 | 4 | 4 | 4 | 33 |
| U4 | 4 | 3 | 5 | 4 | 4 | 4 | 3 | 4 | 31 |
| U5 | 4 | 4 | 4 | 4 | 4 | 4 | 5 | 3 | 32 |
| U6 | 4 | 4 | 4 | 4 | 4 | 4 | 4 | 4 | 32 |

U1 to U6 sit within three points; the ranking among them is not decisive.

- **U0:** its detectors do not exist in the code. The solver ends a line quietly (`policy_search.py` 557, 603, 620) where the draft says "gives a bound".
- **U1:** classes survive only as an authority table that a session fills in by opinion, and "exactly searched worst point" is an unpriced minimax tree.
- **U2:** the best definition of "matters" and the only honest cost line ("unmeasured"), but the box test is its engine and is the weakest mechanism on the table.
- **U3:** every detector names a code site that exists and ships with a planted fault.
- **U4:** the only design that stops the costliest failure before any build, but its day sheet is a review duty and its detectors are thin.
- **U5:** sorting is a fact about the code (where a parameter is read), not a judgment; it loses on C8 for making the use-or-pass tree the default.
- **U6:** the warrant definition and the one-stage deadline are right; two of its worked rows credit a census that cannot see code.

## 2. The first draft

This part yes, that part no.

**Survives:**
- never wait on an unknown;
- label every default;
- test before escalating;
- reach him with batched examples from his deck;
- one register.

**Does not survive:**
- Step 1, subject classes as the router: 23 of 60 rows fit none (A4).
- Defaults A, B, C, G, and D for Dominus (A5, D5).
- Step 3's "two extremes bound every reading" (B5).
- Step 4's "tested on the stage 3 hands first" as a way to close (B7).
- The "never uses it" bracket end, which is the tool's existing best-case bug (E4).
- The detector paragraph, which names checks and specifies no artifact.

## 3. Convergence and forks

**All six arrive at:**
- handling by two properties (settleable; tree, price or nothing);
- pair differences with four verdicts, and margin thresholds before the margin is known;
- a footprint bound before a re-solve;
- a prompt census of offered against explored, with addressee;
- fail-closed loading for a missing script, database row or opponent rule;
- a version stamp on results;
- unknown never scored as our best case;
- readings shown back as a case from his deck;
- lists chosen by rule but printed as card counts;
- a check for effects used that no test covers.

Five of six add a verbatim rulings file and seed the register from the 60 rows and 22 silent points.

**Fork A: store the superset (U5 by default, U6 if affordable) or branch per reading (U1 to U4).**
- For the superset: a ruling selects instead of voiding.
- Against: the engine has no copy call, so every branch is a replay from the start (`policy_search.py` 500-508). Use-or-hold multiplies negated restarts by windows per holding, on a base the spec already expects to hit its cap.
- My call: split it.
  - Both end-of-turn snapshots: always. It is one capture at a phase message.
  - Offers: always. `Line.offers` already records every window where the engine offered a held card, and `first_chance.py` already evaluates the rule over them with no engine.
  - Exploring use-or-hold: only on stage 3's four hands, as a measurement.

**Fork B: what triggers the show-back.** U2, U3, U5 and U6 use a machine-time meter; U4 refuses before the build; U6 also uses the next sheet.
- The result files built under the sees-our-hand reading sum to about 30 core-hours (my addition of the "SECONDS a hand" lines in three files). That is under four hours of this laptop.
- A one-machine-day cap would not have fired in the 52 hours. The cost was session time and conclusions, not machine time.
- My call: U4's gate, with pilot hands exempt. The meter stays as a printed line.

**Fork C: subject classes as an authority table (U1) or none.**
- My call: none. U5's author field plus the quote check carries authority and can fail; a class cannot.

## 4. Best single idea in each

- **U1:** a ruling carries a term, the stage at which its example is shown again. This targets the four reversals that were asked and answered "for now".
- **U2:** the divergence log. It is the cheap half of the superset and is mostly already in the code.
- **U3:** a detector count is priced as interval width, in the same currency as "matters". This is what makes the census bite. Runner-up: invert the unit tests that pin silent choices (C6).
- **U4:** the narrowest reading by default, with the solver refusing a tree-changing config whose reading has not been rendered.
- **U5:** the solve-time or report-time tag, tested by "re-price equals fresh solve"; and the check that an owner-authored value appears verbatim in his quote.
- **U6:** an unknown defined backwards from the conclusion as a missing warrant; and an entry open past one stage fails the build.

## 5. Unsound or contradicted claims

- **U2, "the box test does not grow with the number of axes."** One pass does not; resolution does. Interval arithmetic on a difference of two list values drops the correlation between them (the same weights sit on both sides). It will straddle on the one-point gaps the record is about, and splitting is exponential in axes. I judge it expensive and speculative. Enumerated breakpoints on the stored tree (U5, U6) are the sound version.
- **U5, "any timing rule over public information becomes a re-pricing."** True only if re-pricing means re-running the hidden-information induction over the stored tree, which is a second solver, not minutes.
- **U5, "sees their hand truly bounds."** It bounds list values, not the sign of a difference (B5a). It also needs the opponent's own prompts fully enumerated; today they take the first option (`policy_search.py` 553-571).
- **U5, "nothing fits no path."** Its own row 43 concedes otherwise.
- **U6, End Phase and rule flags "caught by census".** Both are constants in code (`policy_search.py` 517; `duel_factory.py` 230 per analysis 3). No census of config keys sees them; only the seed does. "Settle: both flag sets on the census hands" can show a flip, never absence (B7).
- **All six, footprint "before any run".** Touch sets come from a solve, the score range is undefined before stage 4, and a script that inspects the Deck without raising a prompt is invisible to the binding (spec 16.2). Expect it to close little before stage 3.
- **"Refuse a card with no script" (all six).** The reader's own comment says a missing script is normal for many cards (`interface.py`, ~line 436). The refusal must key on the database type flag, and be raised after the callback returns.
- **Disciplines in disguise:**
  - the second reader (U3) and fresh reader (U6);
  - "a session may put to him only generated items" (U1);
  - the day sheet being read (U4);
  - any "shown" flag;
  - "the report refuses to render", which binds only output that goes through the generator, and the record's outputs were README prose. The existing pre-commit hook is the one place to enforce stamps on result files.
- **Cheap and decisive** (hours to two days each; each fails under a planted fault):
  - the prompt ledger by addressee. Unparsed types currently return no data and so fall to our policy (`policy_search.py` 529). The 20-type table and `UnexpectedPrompt` already exist in `scripted_duel.py`;
  - end reasons written to results;
  - a raise where `first_chance.py` line 121 now returns "never used";
  - built duel equals declared decks;
  - the fingerprint;
  - the quote check.

## 6. Replay

I chose these three because each is a different kind of invisibility: a confident reading with plausible output, a constant in code that sits in four cuts at once (E3), and an engine setting no prompt reveals.

| Unknown | U3 | U5 | U6 |
|---|---|---|---|
| Row 20, sees our hand | Second reader may share the reading; meter does not fire; caught by his line beside the number, about a day | Quote check marks it "model's reading" at entry; shown in the next daily output; cap does not fire | Read-back sheet next day with a pilot hand; cap does not fire |
| End Phase capture point | Invisible unseeded; seeded, a branch | Seeded; both cut points stored; shown on a flip | Seeded; both snapshots; shown once on his line |
| TCG rule flags | Flags in the stamp: recorded, not tested | Entry; "no flip found on four hands" (honest) | Labelled "settle" (overclaims) |

U4 alone stops row 20 before any build. No candidate can close the flags; the right output is a printed condition plus outside evidence.

## 7. Recommendation: a combination on U5's spine

No single proposal should be adopted as it stands. The section would read:

- **Definition (U6).** An unknown is any input to a conclusion with no warrant. Warrants are: a test that can fail; a computation over stored results; a ruling read back as a case.
- **Paths (U5).** Fact, Bound, Price, Tree, Condition, Fault. Price or Tree is the parameter's read-time tag, tested by "re-price equals fresh solve". No subject classes; an author field.
- **Life.**
  1. Bound to an entry, or no run.
  2. Attributed, with the quote check.
  3. If it binds a solve-time parameter: narrowest reading, rendered on a pilot hand before any other solve (U4).
  4. Tested.
  5. Closed, made an axis, or sent to the owner.
  6. Open past one stage fails the build (U6).
- **Matters.** Pair differences, four verdicts, margin thresholds. Detector counts enter as width (U3). Price by enumerated breakpoints. Tree by footprint from recorded offers, then re-solve heaviest first, reported as "no flip on X% of weight".
- **Reaches him.** Reading cards; flips only he can author, as two boards; section 10's gates; daily exhibits. At most three decisions a day; rulings carry a term (U1).
- **Detectors (U3's set).** Each has a planted fault; pinned tests are inverted; the blind list is printed.
- **Stores.** Both end snapshots; all eleven kinds; offers. Use-or-hold is measured at stage 3, not assumed.
- **Growth.** Entries are bounded by parameters plus message types. Three branches of three readings; more that matter is a kill criterion (U6).
- **Artifacts.** `config/assumptions.json`, `rulings.jsonl`, the result schema, the pre-commit hook.

## 8. Strongest objection

The spine catches only what binds a parameter or a prompt. The record's worst unknowns were readings and code logic that bind nothing until someone seeds them, and seeding is a one-time act of diligence. The build also adds three to five days before stage 0's first output, against a one-day cadence.

I would change the call in two cases:
- If stage 3 measures use-or-hold at under about ten times the fixed-rule tree, adopt U5 whole.
- If the census cannot be driven to zero on the four hands in stage 2, every verdict is "undecided" and U4's show-first design should lead.
