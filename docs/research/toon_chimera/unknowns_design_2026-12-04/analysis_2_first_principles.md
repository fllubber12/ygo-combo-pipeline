# Analysis 2: where an unknown can enter, from first principles

Analyst 2 of 4, 2026-12-04. Marks: RECORD (file, section or line), ARGUED, CONJECTURE. Read: MISSION_SPEC.md v1.3 ("spec"); BREAKDOWN_DESIGN.md ("BD"); facts_sheet.md ("facts"); analysis_1_formal_model.md ("A1"); parts of README.md. Not read: handoffs, code. Card facts are cited to facts or A1, never memory. Nothing was run.

## 1. The claim as a function

A list's value is the sum, over opening hands, of the hand's odds under that list times the best plan's expected score over the opponent's holdings and chance. The plan sees only what we have seen; the engine produces each end position inside the boundary; the opponent acts by its rule. A conclusion is a comparison rule applied to such values over a set of lists and a grid of inputs. ARGUED.

| Part | Takes in | Ways to be wrong, unspecified or silently chosen |
|---|---|---|
| 1. Rules as the engine plays them (core, scripts, cards.cdb, our binding and handlers) | Position, answer | Script or cdb differs from the printed card or a ruling; our parsing is wrong (repo CLAUDE.md "Known Issues"); handlers answer prompts for us (spec s10: first copy only, Attack Position always, own Quick Effects declined); state outside the board (facts E6) |
| 2. Boundary | The full game | Where the turn stops; what the opponent controls (an empty field removes Guardian Chimera's draw and all Main Phase chance, facts E1); costs falling outside (Dominus restrictions, spec s4); going first. Stipulations; what lies beyond has no value inside |
| 3. Our policy | Tree, information, objective | Not an input when the solve is exact: it is the maximum. Unknowns enter through its arguments: action set (narrowed handlers), information set (spec s5.6), objective (expected value is the model's reading of "safer lines", spec s4) |
| 4. Opponent | Kinds, count, weights, rule per kind, what they know | A kind missing; a kind with no rule; a fixed rule we can bait (spec s14.3); "worst moment" exists only relative to a score |
| 5. Valuation | End-position features | A feature not stored cannot be re-priced; order without size (spec s6); judgment may not track real wins |
| 6. Things compared | Build space, candidate rule, hand odds | Best list not in the set (second Gazelle, spec s2.1); single-swap search can stall (facts A10) |
| 7. Computation | All the above | Unsound key; cap hit; a "bound" that is not one; chance as one seeded order (spec s10); Deck dependence assumed (`deck_copies`, spec s11); stored trees stale after an upstream change; bugs |
| 8. Comparison rule | Values, intervals, margin, grid | Margin unset, and in games per hundred (BD s7.2), a unit that exists only once the score is fitted; "holds everywhere" covers only grid points the model chose |
| 9. Process | Every part above | Each part has an author, evidence, a date. A ruling's reading is the model's (spec s2.3); rulings conflict (spec s16.1); a code default has no author |

## 2. Properties that determine handling

Each has a definite answer for a given unknown. ARGUED throughout.

| # | Question |
|---|---|
| P1 | Is it a fact, the owner's preference, or a stipulation with no truth value? |
| P2 | Can something the pipeline can run settle it: yes, yes but beyond budget, no? |
| P3 | Against what is stored, does it change the tree, only re-price it, or change no computable output? |
| P4 | Is there a proven interval, or a closed list of readings, covering every case? |
| P5 | Which units of solve (hand by holding) does it touch, and do the compared lists differ there? |
| P6 | Does its footprint meet another open unknown's inside one unit? |
| P7 | Which stored results and conclusions rest on the present choice? |
| P8 | Does any printed output or failing check carry it, and did anyone choose it? |

**P3 is not intrinsic.** Spec s10 makes score, count and odds re-pricing only because the solver never cuts by score and stores features. A tree branching on "used or not" at every legal window would likewise turn timing into re-pricing, at an unmeasured size (CONJECTURE on feasibility). An asymmetry: removing an opponent kind is re-pricing (weight zero); adding one is a re-solve.

**P4: when a bracket is not a bound.**

- (a) Values against signs. Extremes can bound each list's value and still say nothing about a conclusion, which is the sign of a difference. They settle a sign only when the two intervals do not overlap.
- (b) Re-optimisation. The plan is re-chosen at each reading, so a list's value is a maximum of straight lines in any weight or probability. A difference of two such can change sign more than once: equal signs at both ends prove nothing between. The breakpoints are finite and computable from a stored tree.
- (c) Extremes that are not extreme. "Never uses it" is our best case only if nothing of ours gains from their use. A1 s9 notes a used hand trap in their Graveyard that Evil Box and Dharc can reach. "Worst moment" bounds from below only if the minimum is exact: README 1264-1272 records 270 falling to 95 because the opponent's side was searched short.
- (d) Refinement. A finer model is not guaranteed nearer the truth (section 6).

**P5 gives a bound before any run.** An unknown moves a list's value by at most the weight of the units it touches times the score range. If that, summed over two lists, is less than the distance from their difference to the nearest verdict boundary, the unknown closes untested.

**P6.** Unknowns touching disjoint units add exactly; inside one unit they need not. Score, odds and timing touch every unit. The record shows one coupled pair: kept-card weight with hand-trap count (README 33-36).

**P7.** "Reversible" holds only while no stored tree depends on the choice.

Discarded: subject matter. It predicts none of P1 to P8.

## 3. The paths

P2 and P3 give five live cells; P8 adds a gate.

| Path | Enters when | Handling the structure forces |
|---|---|---|
| 0. Surface (gate) | Silent or unchosen | An entry and an author, before anything else |
| 1. Settle | Fact; inside settler; affordable | Run once, record. No bracket, no owner |
| 2. Bound | Fact; inside settler; beyond budget | A proven interval carried into the comparison; more compute only where it straddles a verdict |
| 3. Sweep | Not settleable inside; re-prices | Never asked first. Conclusions reported as a function of it, with flip points, jointly with other sweeps |
| 4. Branch | Not settleable inside; changes the tree | A closed list of named readings, each a re-solve; footprint bound first; joint with coupled branches; reaches the owner if a verdict differs |
| 5. Declare | No computable output differs between readings | A printed condition on the claim. Only outside evidence moves it. Never a grid axis |

Subject cuts across the paths.

| s17 class | Paths | What the class hides |
|---|---|---|
| A. Card behaviour | 1; 5 where engine differs from the real game with no text row; 0 for effects nobody listed | "The engine is the authority" turns 5 into silence |
| B. Edge | 4 if the engine can play both sides (End Phase); 5 if not (their turn) | "With and without" exists only for the first |
| C. Our play | Not an unknown. Its objective is 3, its action set 0 or 1, his execution 5 | "None needed" is wrong; spec s5.6 already brackets it |
| D. Opponent's play | Policy 4; count and odds 3; kinds 3 downward, 4 upward | The bracket fails P4 (a) and (c) |
| E. Worth | Score 3; margin belongs to the comparison rule; non-engine count 5 (facts C2) | Three different things |
| F. What is compared | 2 (proven out by bound) or 5 ("best among those named") | |
| G. Tool | 1 if the choice provably changes no output; 2 or 4 if it does (caps, merging keys, narrowed prompts) | "Reversible" is P7, not a class |
| H. Not yet met | Gate 0 | Not a class |

In the structure, not in the eight: our own deal odds and chance; the computation's correctness and stale stored results; grid spacing and the tie rule; the process; the data (cdb against the printed card, version drift); coupling between unknowns; whether stored features suffice; misclassification itself (an unknown filed as re-pricing that changes the tree).

## 4. What "a conclusion changes" means

Every conclusion reduces to differences between two lists. ARGUED. A sign or tie is one difference; a card-count statement is a set of differences between lists matched except for that count; a slot price is a difference of two best values.

For one pair the computation gives an interval for the difference at each reading. Four verdicts: first ahead (interval wholly above the margin), second ahead, tied (wholly within the margin), undecided. An unknown changes a conclusion when two of its readings give different verdicts. The test needs the stage 0 ledger of differing deals, stored trees on those deals, the reading set and the margin.

Before the margin: for each conclusion and unknown, report the smallest and largest absolute difference across readings and whether the sign is constant. Below the smallest, sign constant, the verdict is stable; at or above the largest it is a stable tie; between, it depends on the unknown. One limit: until stage 4 differences are in placeholder points, so only the zero-margin test (does the sign change) and the ratio of swing to gap mean anything.

Cost: a sweep is arithmetic on stored trees, everywhere. A branch costs a re-solve per reading per touched unit. Testing "on the stage 3 hands first" (s17 step 4) can show a flip exists, never that none does.

One-at-a-time testing is unsound whenever two unknowns share a unit, because the plan is re-chosen there. For sweeps the joint test is free; for branches it is needed only on the intersection of footprints, which a stored tree can list.

## 5. Unknown unknowns

Principle, ARGUED: an internal check compares two things the pipeline computes, and sees an error only if the two routes do not share it. Whatever is upstream of every fork is invisible.

Detectable inside:

- Unsound key: merged equals unmerged (K2), where unmerged can run.
- Narrowed choices: options the engine offered against options explored.
- False bounds: fixed line ≤ plan ≤ sees-their-hand; the no-hand-trap cell equals stage 2.
- Staleness: each stored tree carries a hash of engine, scripts, cdb, config.
- Conservation: the card count per position is constant (facts E4).
- Relations true whatever the answer: text dominance (Terraforming never below Bifrost); more information never lowers our value.
- Coverage, not correctness: the stored tree lists every effect the answer used; those never checked against text are countable.
- Gross errors: his predictions, where he has a firm prior. A wrong answer matching his expectation passes.

Not detectable inside:

1. An engine behaviour wrong wherever used, where no text row was written. Brute force, solver and scripted duel share the engine.
2. cards.cdb or scripts out of step with the printed card or current rulings.
3. Anything past the boundary: their turn, their engine, going second, cards outside the build space.
4. Whether his judgment of boards tracks real wins. K4 measures consistency only.
5. Whether real opponents hold and play what is declared.
6. A misread ruling whose output looks plausible to him.
7. A narrowing, key or cap fault shared by the solver and its brute-force check, or appearing only above brute-force size.
8. Whether he would execute the plan at a table.

These need the owner (6, 8), logged games (4, 5, part of 1; spec s15 names 50), rulings or a second implementation (1, 2, 7). For 3, only a declared limit.

## 6. Established practice that changes the answer

- **Global sensitivity analysis.** Saltelli and Annoni (2010): one-at-a-time designs fail on non-additive models (search-verified, abstract level). Change: s17 step 4 tests jointly.
- **Value of information** (Howard 1966; memory, not verified). Change: what reaches the owner is ranked by the flip's weight times its size beyond the margin; a flip between two ties is never asked.
- **Model risk management** (Federal Reserve SR 11-7; search-verified; possibly superseded, unchecked): an inventory of assumptions and limits, challenge by a party independent of the builder, comparison with real outcomes. Change: each register entry carries author, evidence, date, dependents; the model is not sole reviewer of its own reading of a ruling; the register gains an outside-evidence column.
- **Abstraction pathologies** (Waugh, Schnizlein, Bowling, Szafron, AAMAS 2009; search-verified): refining an abstraction can give a weaker strategy. Change: "coarse reading against fine reading" is never a bracket; only a replayed line and a true relaxation are bounds.
- **Scenario discovery** (Bryant and Lempert 2010; citation verified). Change: when conclusions flip, describe the joint region of inputs where each list fails, and offer a rule needing no chosen cell.

## 7. Not settled

- Whether "never uses" bounds from above in this card pool. It needs engine runs.
- The size of a tree branching at every hand-trap window, hence whether timing can move from path 4 to 3.
- How often footprints are disjoint. If most open unknowns are global, joint testing is the normal case.
- Whether the fitted score is linear in its parameters. If not, flip points come from sampling.
- The angle was the right question, with one correction: whether an unknown is cheap or dear to test is a property of the unknown and the stored tree together, so handling unknowns and designing what a solve stores cannot be done apart.

---

Sources:
- [Waugh et al., Abstraction Pathologies in Extensive Games](https://webdocs.cs.ualberta.ca/~bowling/publications/b2hd-09aamas-abstraction.html)
- [Federal Reserve SR 11-7](https://www.federalreserve.gov/supervisionreg/srletters/sr1107.htm)
- [Saltelli and Annoni, How to avoid a perfunctory sensitivity analysis](https://publications.jrc.ec.europa.eu/repository/handle/JRC60144)
- [RAND, Making Good Decisions Without Predictions](https://www.rand.org/pubs/research_briefs/RB9701.html)
