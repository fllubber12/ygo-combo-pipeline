# U2. Sensitivity first: an unknown is sorted by what it does to a verdict

## 1. What an unknown is

Any place where a reported conclusion rests on one value while a second admissible value has not been shown to give the same verdict. No subject classes: they split across handling paths (B3, E3). Two properties sort it, each set by a test:

- **S:** can something the pipeline runs settle it? Yes; yes but over budget; no.
- **T:** against what is stored, does it change the tree, re-price it, or change nothing computable? Set by "re-priced equals freshly solved" on sample units, so T depends on what a solve stores (B4).

| Path | When | Handling |
|---|---|---|
| 0 Surface | No entry yet | Entry, author, value in force |
| 1 Settle | S yes | Run once, record the test |
| 2 Bound | S over budget | An interval only if a registered inequality passes its test; else "unbounded" |
| 3 Sweep | S no, T price | Never a point: a range, tested jointly |
| 4 Branch | S no, T tree | Named, runnable readings; footprint, then re-solve |
| 5 Declare | T nothing | A printed condition; never an axis |

S or T unanswered: a branch touching every unit, so it blocks verdicts.

## 2. Life of an unknown

| Step | By | Artifact | Test |
|---|---|---|---|
| Noticed | Detector (5) or session | Register row | Loader refuses solver input with no register id |
| Sorted | S by trying; T by the re-price test | Test ids on the row | Schema rejects "price" without a passing test |
| Readings written | Session | Runnable config changes; one in force | A ruled entry keeps its ruled reading; none drops an opponent action by omission (E4) |
| Tested | Sensitivity tool (3) | Certificate per conclusion and unknown | Report refuses a conclusion lacking one |
| Outcome | Tool | Inert; axis "flips at X"; undecided; shown (4); declared | Recomputed when a hash beneath changes |

## 3. The test for "matters"

**Conclusions** are a file of list pairs (B6). For a pair, D sums weight times value difference over the deals that differ (stage 0 ledger). Each reading gives D an interval and a verdict: first ahead, second ahead, tied, undecided. An unknown matters when two readings give different verdicts.

**Before the margin exists:** per conclusion and unknown, print the smallest and largest |D| and whether the sign holds. The unknown is live for margins below the largest |D| if the sign changes, between the two if it holds; elsewhere it is inert whatever he later says. Until the score is fitted, only the sign and the ratio of swing to gap are printed.

**What a solve stores:** the position graph per unit, never cut by score; features at the end of the Main Phase and of the End Phase; a divergence log (positions where two readings of a branch would continue differently); a prompt census; why each line ended; a hash of every input.

**Sweeps: the box test.** All price unknowns enter as ranges at once. One pass of interval arithmetic up the stored graph bounds D over the whole box: every combination jointly (B8), no engine. Decided: all are inert for that conclusion. Straddling: split the widest contributor and repeat, up to a cap. Flip points: discrete inputs enumerated; continuous ones bisected until the plan is the same at both ends of a piece (B5b). Sound but loose: the remainder is "undecided", never "holds".

**Branches.** A unit with no divergence point has the same tree under every reading. The unknown moves D by at most the weight reaching divergence points times the score range (B7). Below the distance to the verdict boundary: inert, no engine. Otherwise touched units are re-solved heaviest first, the rest counted as width, until the verdict is decided or the contest's machine-day is spent. Two branches are crossed only on units both touch. The result says "across the readings named"; "bounds every reading" needs a registered relaxation whose inequality passed on every unit used (B5c).

**Too many.** The box test does not grow with the number of axes. Branches: at most three readings each, crossed in order of footprint while budget lasts; the rest stay as width. Growth becomes width and "undecided", never silent closure. Width above the gap on every conclusion is K0, and goes to Zach as that.

**Cost:** unmeasured; stage 2 records bytes per position and seconds per pass. Where a graph cannot be stored, score and odds become branches for that unit (B4).

## 4. What reaches the owner

Batched in the daily output, five items at most, largest footprint first:

1. **A flip:** an S-no unknown with different verdicts inside the live band, as two lists in card counts, the heaviest deal where the readings part, and both end boards. Unanswered, it stays an axis.
2. **A built reading, before four machine-hours rest on it:** every tree-changing reading of his words or of the game's edge, shown as what it does on his own hand, whether or not it matters (see 9).
3. **His judgment:** boards (stage 4); the margin as the band table, not a number.
4. **A missed prediction,** traced to a hand; kill criteria; the stage 3 decision.

Read-back: his reply is stored verbatim beside the runnable reading; the next output replays the same deal under it. "For now" is stored as provisional and stays an axis (A2).

Never: abstract questions; path 1; how we play (derived); which lists to compare (by rule, printed as card counts so his naming still fires, E2); reversible engineering; inert unknowns; a number made from his words (entered as a range).

## 5. Detectors

| Detector | Fires when | Cannot see |
|---|---|---|
| Loader | An input has no register id; an opponent kind has no rule; a card has no script or database row | A choice written into code |
| Prompt census | Fewer options explored than offered; a default answered; our policy answering an opponent prompt. The unit becomes a bound | An option the engine never offers |
| End reasons | A line ends before the end of the turn; an exception (never a brick) | — |
| Re-price against fresh solve | A "price" unknown changes the tree | A fault both routes share |
| Relations | Bound order, text dominance, merged ≠ unmerged | — |
| Unchecked effects | An answer uses an effect no text-against-engine duel covers | A misreading inside the duel |
| Never varied | A build-space dimension no pair differs in | Cards outside the space |
| His predictions; shown readings | His prior disagrees | What looks plausible to him |

Beyond them (B9): engine behaviour wrong everywhere with no text check; scripts behind the printed card; anything past the turn. Printed as standing conditions.

## 6. Enforcement

`unknowns/register.json` and `conclusions.json`, schema-checked; a report generator that refuses a stale hash, a missing certificate or an unlabelled default, and prints readings in force, axes, and the inert and undecided counts. A new session first runs one status command, which rebuilds the open table from these files and fails if they disagree. The register is seeded with the 60 recorded rows and the 22 silent points of C2. Readings are config, never code.

## 7. Worked through the record

| Unknown (row) | Path, where caught | Without him | He sees |
|---|---|---|---|
| Margin (58) | Sweep | Band table at stage 0 | The table |
| First two lists (59) | Settle | Pair with most conclusions in the live band | Card counts |
| Mind Scan sequencing (45) | Not an input: the plan is a maximum | Derived | The line found, beside his |
| End Phase (10; silent 3 days) | Two feature snapshots make it a sweep, if the re-price test passes | Both readings priced | Two boards from one hand |
| Engine patch (57) | Settle: patched equals unpatched on card tests | Decided, recorded | A line under readings in force |
| Dominus (56) | Loader fails; branch | Named readings, never "not used" by omission; no tree yet, so no test | Two boards a card (item 2) |
| Opponent sees our hand (20; silent 52 hours) | Item 2; kept only as the upper relaxation | — | Its behaviour on his hand, day one |
| Kept-card weight with count (8, 28) | Sweep, joint | Box test | Flip card |
| Hand as its best two (16; silent 3 days) | Bound with no inequality | "Unbounded"; no verdict may use it | Nothing |
| Weight picks the cost card (35) | Re-price test fails | Reclassified as tree | Nothing |
| Every list kept three Rabbit (42) | Never varied | Pair added | Card counts |

## 8. Changes to section 10 and the spec

Stage 0: register seeded; band table from the recount. Stage 1: storage schema fixed; tree-changing readings shown as boards. Stage 2: census, end reasons, hashes; size and speed measured. Stage 3: re-price test on every claimed price axis; divergence logs; first footprints. Stage 4: his allowed scores enter as a box. Stage 5: each verdict carries its certificates, inside the machine-day. Stage 6: "never varied" runs; closures re-tested on the new pairs. Spec: section 17 replaced; section 4's grid generated from the register; section 5 prints readings in force; section 16 joins the register.

## 9. Strongest objection

The test sees only readings someone named. Of thirteen unknowns live a day or more, eleven carried a confident guess (A6, E1), and before stage 3 no tree exists, so for tree unknowns the computation says nothing. The objection wins there: for readings of his sentences, the game's edge, and engine behaviour wrong everywhere, showing does the work (D3); my computation only ranks what is shown and forces an entry to exist. It also wins if the box test leaves most conclusions undecided: a correct, empty report.

## 10. Nobody has asked

What becomes of a statement already shown to him when its unknown later flips. A closure is relative to a conclusion set and stored trees, and stage 6 changes both. The register should drive a printed "withdrawn" list; today the owed list still carries an item already ruled wrong (D6).
