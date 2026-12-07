# U4. The owner's side of the channel first

## 1. What an unknown is, and its kinds

An unknown is anything a reported verdict rests on that was neither computed from declared inputs nor ruled by Zach **in a form he checked by eye**. A ruling whose reading he has not seen rendered is still an unknown: the record's costliest kind (row 20, 52 hours).

Sorting is by handling path, because the path fixes what reaches him. A session writes the two most different answers and takes the first test that passes:

| Path | Test | Handling | Zach |
|---|---|---|---|
| SETTLE | card text, engine or stored results tell them apart | run once, record | never |
| DERIVE | it is our play, or which things get compared | solver or rule decides; his habit or named list is a check beside it | shown |
| MEASURE | declared game, score, build space and claim wording are identical under both | model decides and attaches a known-answer check or a measured error; else results are bounds | never |
| READ | it is the meaning of his sentence | reading card before any build | always shown |
| SWEEP | his; only re-prices stored trees | all readings priced jointly | a flip line |
| BRANCH | his; changes the tree | named readings re-solved on census hands | card if a verdict differs |
| DECLARE | nothing runnable separates them | printed condition on the claim | wording, once |

"His" means failing the first three tests; no knowledge of him is needed. Where two answers cannot yet be written, a SURFACE entry gets an author and one sheet's deadline.

Defaults are per path, never per card. READ takes the narrowest reading (fewest config values changed; no information or ability his sentence did not name). BRANCH never takes the reading best for us. Results print "under default D-n". A default applies only where no ruling id exists.

## 2. Life of an unknown

| Step | Done by | Artifact | Failing test |
|---|---|---|---|
| Noticed | detector (part 5) or session | ledger entry: two answers, author, what rests on it | a declared-game config value or handler default with no ledger or ruling id |
| Sorted, handled | session, then pipeline | path, its evidence, the run | SETTLE without a run; MEASURE without a check; READ without a ruling id; a result lacking input hash or default labels |
| Shown | sheet generator | the panel it appears on | visible on no panel and no machine check |
| Tested, ended | part 3; pipeline | swing, gap, sign per conclusion; then closed, report axis, decision card or declared condition | "closed" without numbers; any other state ("owed" is not one) |

## 3. The test for "matters"

Every conclusion is a set of differences between two lists (B6). Per unknown and pair, across readings: the smallest and largest absolute difference, and whether the sign is constant. It matters when two readings give different verdicts (ahead, behind, tied, undecided).

Margin unknown: the report says "A leads B by 3.1 to 4.4; a tie if your margin exceeds 3.1". Matters then means the sign changes or the swing exceeds the gap. The margin is never asked in the abstract.

Cost. SWEEP re-prices stored trees without the engine, in minutes, over every conclusion, jointly for unknowns touching the same hand-by-holding units (B8); breakpoints are computed, so sweeps add no grid cells. BRANCH costs one census re-solve per reading. Named readings are a list, not a bound, and print as one. A census can prove a flip, never its absence (B7): the label is "no flip on N hands; footprint at most W", closing only when W is under the nearest verdict boundary. At stage 0 tree-changing unknowns print as "untestable until stage 3".

The asymmetry from his seat: showing never waits on "matters"; asking always does.

## 4. What reaches the owner

**Routinely, the day sheet.** Generated, one page, the daily output he already asked for. Its panels are what was on screen when he volunteered corrections: lists as card counts; each card's rate; what each hand trap leaves; his lines beside the run's number; a value rule followed to the deck it implies. Prose lists of choices confer no status; silence is never acceptance.

**After any ruling, a reading card,** leading the next sheet. His words verbatim; the reading as a config change; at least one rival reading the words allow; each rendered from his deck (a pilot hand showing where each hand trap lands, about five minutes; the deck a number implies; the opponent's cards by name). No tree-changing solve runs on a reading not yet shown: the solver refuses the config. Shown but unanswered, work proceeds on the narrowest reading, the rival runs on the census hands, and the core-hours resting on it head the sheet.

**Decision cards,** at most three a sheet, only when: a READ or BRANCH rival changes a verdict; a SWEEP flip sits where a choice of his turns; two rulings conflict; a kill criterion fires; a run exceeds a machine-day (README 873); or section 10 names a gate. Each: what turns on it, options as pictures, what runs meanwhile. Answers accepted: an option, "neither" with an example, "equal", "depends", nothing. The harness's turn-ending question is always the sheet pointer.

**Never:** card facts; engine behaviour; how we play; which lists or hands go first; arithmetic on his words; engineering; any question without a rendered option.

**Record.** `rulings.jsonl`: his words, what was on screen, form, reading, rivals, rendering, status (shown; confirmed, quoting him; corrected; overtaken), a tentative flag ("for now", "roughly"), and what rests on it.

**Owed list:** abolished. At most five open items of his. A sixth, or any card unanswered on three sheets, becomes a standing split in the report. A test fails if an open item cites a superseded ruling.

## 5. Catching the unlisted

| Detector | Fires when | Blind to |
|---|---|---|
| Sheet panels, his predictions written first | he says "no way" | misreadings whose pictures look plausible; whatever only shapes numbers |
| His lines replayed | end board absent, or number differs | lines he does not know |
| Provenance gate | a declared-game value lacks a ruling or ledger id; a card lacks script, database row or opponent rule; a stored tree's input hash is stale | readings buried in code |
| Default-answer counter, reason codes saved | a prompt is answered by default, narrowed, or answered for the wrong player; the value becomes a bound | an engine wrong everywhere |
| Invariants | fixed line ≤ plan ≤ sees-their-hand; text dominance; merged equals unmerged | faults shared by both routes |
| Uncovered effects | a best line uses an effect no text-against-engine test covers | database out of step with print |

Unseen by all: whether his judgment tracks wins or real opponents match the declared one.

## 6. Enforcement

`unknowns/ledger.jsonl`, `unknowns/rulings.jsonl`, generated cards and `sheet/day_N`; schema and provenance tests in the suite; the solver's refusals; a handoff generator that rejects free-text owed bullets. A new session reads the latest sheet first: exposure meter, unconfirmed readings, open cards. All of it is data: no card id in code.

## 7. Through the record

| Unknown (row) | Path | Without him | He sees |
|---|---|---|---|
| Margin (58) | SWEEP | flip thresholds | tie lines |
| Two lists (59) | DERIVE | by rule; any list he names is added | lists as counts |
| Mind Scan sequencing (45) | DERIVE | solver's plan | his habit beside it |
| End Phase (10; silent 3 days) | READ, then BRANCH | gate forces the 12-01 choice into config; both solved on census hands | his Rahamu line's two boards |
| Engine patch (57) | MEASURE | patched; check: equal digests offer identical prompts | nothing |
| Dominus (56) | BRANCH | no-rule config refused; first chance as labelled default; a rival that holds | where each lands on his hands |
| "At the best moment" (20; 52 hours) | READ | narrowest: no sight of our hand; solve refused until shown | one pilot hand, both readings |
| Best two cards (16; silent 3 days) | MEASURE | error measured on three-card hands, or a bound | his three-card line beside it |
| Kept-card weight (8) | SWEEP, jointly with the opponent's count | best count as a function | the deck each value implies |
| Dropped lines (15) | SURFACE, then MEASURE | counter turns values into bounds | bound flags |
| Real win rates | DECLARE | nothing | claim wording |

## 8. Changes to section 10 and the spec

Stage 0 also builds the ledger and rulings file from the record and puts the seven unchecked readings on sheet 1; the margin is not asked. Stage 1's "asked as two boards" is the reading card, covering the End Phase and Dominus; counter and gate land here. Stages 2 and 3: census hands are the BRANCH test bed; the stage 3 decision lists open branches. Stage 4 carries batched worth cards; stage 5 gives a verdict per reading; stage 6 prints declared conditions. Section 17 is replaced; section 4's "reading [P]" marks become ruling ids; principle 6 becomes the sheet; section 14's item 7 is the model's, item 8 a card.

Too many axes: over four open branches, the smallest-footprint ones freeze at the narrowest reading and print as conditions.

## 9. Strongest objection

The sheet is a review duty renamed, and the record cannot say he read what was shown. Answer: it replaces the daily output, silence confirms nothing, and one day bounds what is built unseen. The objection wins twice. A misreading whose renderings both look right to him and agree on the census hands runs on, labelled, until wider hands split it. And unknowns that only shape numbers (rows 9, 11, 27, 35) never drew a correction: there my lens loses and the machine detectors carry everything.

## 10. Unasked

His minutes per sheet. Everything above spends it and nobody has measured it. Each ruling records the panel on screen; a panel that draws no reply in two weeks is cut.
