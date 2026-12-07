# U6 (no stance): warrants, supersets and read-backs

## 0. Where the brief's framing is off

1. It asks for an unknown's life "from the moment it is noticed". Eleven of the thirteen long-lived reversals were confident guesses nobody held as unknowns (A6.1, E1). So I define an unknown backwards from the conclusion, by a missing warrant; nobody has to notice it.
2. "Questions stop reaching him" is half of it: he exposed 14 of the 29 reversals, 12 on seeing printed output (A2, A6.5). The target: no abstract questions, more output he can check by eye.
3. His sentence repeats the morning's ("too small scale ... model all possibilities exactly"): do not pick a reading and ask; compute the readings. That constrains what a solve stores (B4), which no handling rule supplies. This is my reading, so R1 shows it back to him first.

## 1. Definition and kinds

**An unknown is any input to a reported conclusion that has no warrant.** Three warrants exist: a test that can fail; a computation over stored results; a ruling of his read back to him as a case from his deck. A model's choice, a default, a reading of his words and his silence are not.

Sorted by handling path (B2). Subject predicts no handling (B3, E3); it is a tag.

| Path | Enters when | What is done |
|---|---|---|
| 0 Surface | No ledger entry | Entry and author; dependent results labelled |
| 1 Settle | The pipeline can afford to run it | A test; closed |
| 2 Bound | Beyond budget; every approximation | A proven interval, or it enters no verdict |
| 3 Sweep | Re-prices or re-filters stored trees | Flip points, tested jointly, never asked first |
| 4 Branch | Changes the tree | Closed list of readings; footprint bound first |
| 5 Declare | No computable output differs | A printed condition; only outside evidence moves it |
| 6 Reframe | The question, deliverable or his authority | Independent review, then options in a batch |

Fits none: "unsorted" at 0 for one stage at most; then 5 if nothing computable differs, otherwise 6.

**The lever no handling rule has: store supersets, so path 4 becomes path 3.** End positions captured before and after the End Phase. All eleven kinds in every holding (removing one is re-pricing, B4). If stage 3 finds it affordable, the opponent's "use or hold" at every legal window, so first chance, any Dominus rule, "wait on the Ash", "never uses" and "sees our hand" become filters over one tree. A ruling then selects; it voids nothing.

## 2. The life of an unknown

| Step | By | Artifact | Test that fails |
|---|---|---|---|
| Inputs listed backwards | Tool | Each stored result carries ledger ids, version and config hashes, and default-answer counts by prompt type | Report refuses a result with an unentered input |
| Entry | Session | Ledger row: statement, path, readings, default, warrant, footprint, dependents | Schema; a config key or handler default with no row |
| Fail closed | Tool | A missing script, database row or opponent rule stops the run; a defaulted prompt, dead line or cap makes the unit an interval | One seeded fault per case |
| Path work | Tool | Test reference, interval, flip table or reading solves | An entry open past one stage fails the build (A6.2) |
| Exposure cap | Tool | Machine-hours resting on each unwarranted tree-changing entry | Over one machine-day before its case is shown |

A default is the path's rule, never a ruling on a card. "Unknown" is never scored as our best case (E4). A default that conflicts with a ruling fails the build and goes to him. The report's front page gives each conclusion's weakest warrant.

## 3. "Matters"

Every conclusion is a set of pair differences (B6). Each pair and reading gives an interval and one of four verdicts (ahead, behind, tied, undecided). An unknown matters when two readings give different verdicts.

Margin unknown: the smallest and largest absolute difference across readings and whether the sign is constant, which states the flip as a threshold on the margin. Before the score is fitted, only sign change and swing over gap are stated.

| Path | Computed on | Cost |
|---|---|---|
| Sweep, filter | Stored trees, all jointly (B8) | Minutes to one solve pass, no engine; stage 0 uses the saved lists, labelled old data |
| Branch | Footprint bound first (B7); then engine solves on the heaviest footprint units, jointly where footprints meet | One machine-day per unknown at most |

A branch test reports "flip found" or "no flip on X% of footprint weight; the rest bounded by weight times score range", never "does not matter".

## 4. What reaches him

| | Condition | Form |
|---|---|---|
| R1 | Any ruling of his | Next day's sheet: his words, the rule built, what it does on one of his hands. Not a question |
| R2 | An unknown that matters and only he can settle | Two boards or lists from his deck, the verdict under each. Three a day, ranked by flipped weight |
| R3 | Board judgments (stage 4) | Pairs and wins-of-ten |
| R4 | Reframe; kill criteria; rulings in conflict; a run beyond a day | Options with a recommendation |
| R5 | Daily exhibits | A decklist as counts, a card's rate, what each hand trap leaves, the plan on his hand (D2). No reply needed |

His answer is stored verbatim; a reading becomes "ruled" only after its R1 case has been in front of him. "Shown, no objection" is a printed status, not a warrant.

Never: what text, engine or computation settles; how we play; which lists first (by rule, shown; he may name any, E2); choices proven to change no output; readings that share a verdict; anything abstract or in prose.

## 5. Detectors

| Detector | Fires on | Blind to |
|---|---|---|
| Default-answer and offered-against-explored counts | A narrowed prompt; an unknown message; a prompt addressed to the opponent | An engine wrong everywhere |
| Unowned-choice census | A config key, handler default or cap with no ledger row; a result from other versions | Logic not expressed as data |
| Unchecked-effect coverage | An effect the answer used with no text-against-engine row | A row its author misread |
| Invariants | Fixed line ≤ plan ≤ sees-their-hand; merged = unmerged; re-price = fresh solve; text dominance | Faults both routes share |
| His lines, predictions, exhibits | A number against his prior | A wrong answer he finds plausible |
| Fresh reader each stage | Card text and code diff, no history | What the text does not say |

Unseen by all: the opponent's turn, real opponents, whether his judgment tracks wins: Declare rows, with an outside-evidence column (logged games).

## 6. Enforcement

`config/assumptions.json` (the ledger) and its schema; a rulings file of verbatim words and read-back dates; stamps on stored results; a test folder run first in every session; a report generator that refuses on a missing entry, an over-age entry or a breached cap. The handoff's owed list is generated from the ledger (D6). A new session reads the latest report's front page, then the ledger. Card names appear only in data.

## 7. The record

| Unknown | Caught by | Without him | He sees |
|---|---|---|---|
| Margin | Seed | Sweep | Verdicts as thresholds; he may name one |
| First two lists | Seed | By rule | The choice, in R5 |
| Mind Scan sequencing | Seed | Withdrawn: the plan is a maximum; declarations enumerated | His habit beside the plan |
| End Phase | Census: the capture point is a silent constant | Both snapshots; sweep | R1: his Rahamu line, both ways |
| Engine patch | Seed | Settle: equal message streams, patched and unpatched | Nothing |
| Dominus rules | Fail closed | Filters, or closed readings; outside cost declared | R1 boards; R2 if verdicts split |
| Sees our hand (20; 52 hours) | R1; exposure cap | One pilot hand, where each hand trap landed | That hand, within a day |
| Best two cards; Deck copies (16, 18; days) | Bound rule; over-age failure | No interval, no verdict | His line found or not |
| Kept-card weight with count (8, 28) | Seed | Joint sweep | The deck each value implies |
| Narrowed prompts (54, pre-existing) | Counts | Units become intervals | Counts |
| Rule flags (C2, never surfaced) | Census | Settle: both flag sets on the census hands | A note if they differ |

## 8. Changes

- Stage 0: ledger seeded from the 60 rows and 22 silent choices; one R1 sheet for the seven unchecked readings (D4); the margin reported as thresholds, not asked.
- Stage 1: fail-closed loading; the 21-prompt table; a text row for every effect in the space; "asked as two boards" becomes R1.
- Stage 2: both end snapshots; stamps; zero defaults or an interval.
- Stage 3: the use-or-hold tree measured against the fixed-rule tree; "filter equals fresh solve" a done-test; the decision with him gains the count of surviving branches.
- Spec: section 17 replaced; the section 4 grid, section 14 items 7 and 8, section 16 and every [P] and [L] mark become ledger rows; principle 2 gains "never our best case".

Growth: sweeps are not axes. At most three open branches of three readings; a fourth freezes the lowest-ranked as a printed condition with its measured swing. More than three that matter after his rulings is a kill criterion: the inputs are the question.

## 9. Strongest objection

The use-or-hold tree may outgrow the machine; stage 3 is unsized. Timing then stays on path 4, where a clean test shows only that no flip was found. The objection wins there: for opponent timing the design may deliver a capped, labelled bracket, not a bound.

## 10. Nobody has asked

What a session's turn may end on. A harness hook ends every turn on a question (D7), and one session re-put the same two questions because of it. Until he rules whether the R5 sheet satisfies it, the harness keeps manufacturing the one-off questions he rejected.
