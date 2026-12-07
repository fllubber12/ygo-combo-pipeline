# Analysis 1: the empirical inventory of unknowns

Analyst 1 of 4, 2026-12-04. Read: README.md in full, MISSION_SPEC.md, BREAKDOWN_DESIGN.md, facts_sheet.md, sections 1 to 5 of the twelve handoffs; commit times from `git log`. No card fact is from memory; each is quoted from the record at its reference. The angle was the right question. One caution: the 60 rows are merged from about 75 instances, so the counts depend on my granularity (ARGUED).

**Marks.** Table columns 1 to 9 are RECORD, reference in each row. The Kind and §17 columns are ARGUED. Prose is marked by paragraph.

## 1. The inventory

**Refs:** R README line; S spec line; H handoff (time):line; F facts-sheet item; B BREAKDOWN_DESIGN line.
**Surfaced:** UP asked or ruled before building; OC owner corrected after seeing output; CK a check or measurement failed; RV reviewer or analyst; AC by accident; MF the model flagged its own choice and nothing followed; LT still latent.
**Changed** a reported conclusion: Y, N, U (never tested).
**Settler:** T card text; E engine; S computation over stored results; N new engine solve; Z owner's judgment; D the model's engineering decision; X nobody inside this model.

|#|Unknown|Day|Surfaced|Live; built on it|Changed|Settler|Outcome|Ref|Kind|§17|
|---|---|---|---|---|---|---|---|---|---|---|
|1|"Engine sends wrong levels" was our parser; five more pipeline bugs|01|CK|pre-existing; a draft upstream bug report|U|E|Fixed|H1209:32-34|INSTR|–|
|2|Enumerator: wrong rule flags, triggers declined, declaration prompts dying silently|01|CK (card tests)|pre-existing|U|E|Fixed|H1256:33|INSTR|–|
|3|Facts only he holds: a passcode; his "22 targets"|01, 03|UP; asked|–|N|Z|Answered|H1256:52; R1970|COMP|–|
|4|Copies the banlist allows|01|UP|–|U|X|Looked up|R92|WORLD|–|
|5|End-board tiers; what a brick is|01|UP|–|U|Z|No tiers; brick unruled|R82; H1438:19|PRICE|E|
|6|Which hands combo|01|UP; he declined|–|N|N|"Pipeline determines"|R90|COMP|C|
|7|Disruption: one Ash "for now"|01|UP; he widened it 02|1 day; Ash run, climb|Y: "reverses the climb"|Z|Eleven kinds|R83,865,1614|WORLD|–|
|8|Kept-card weight (15, 25, 50, 25)|01|UP in words, number the model's; OC 03|2 days; every ranking|Y: best non-engine count 7 to 19|Z; X its real worth|25 stays|R628,754,1741,1755|PRICE|E|
|9|Other board weights; Mind Scan's conditions|01|MF; LT|4 days; every score|U|Z|Open|R2418|PRICE|E|
|10|Board taken after the End Phase|01|MF; asked 04|3 days; every score|U|Z, E|Open|H1438:19; B184|TREE|B|
|11|Our deck without filler; opponent's deck built as fillers|01|MF; RV 04|4 days|U|D|Open|H1209:19; S285|APPROX|B/G|
|12|Policy carried between hands|01|CK (his stored line)|hours; first run|Y: Rabbit 265 to 290, nine hands worse|N|Higher kept|R174,208,234|INSTR|G|
|13|Search scatter by seed (5 to 225)|01|CK|4 days|Y: a point or two unreadable|N|Search retired|R144,740; S297|INSTR|–|
|14|Score exploits (hand traps fused for points)|01|AC|hours|Y, those hands|D, Z|One open|R132,296,2406|INSTR|E/G|
|15|Lines dropped at unanswerable prompts (2 to 10%)|01|AC|1 day to part fix|U|D|More reported 04|R897,2500; S282|INSTR|G|
|16|A hand is worth its best two cards|01|MF ("never put to Zach")|3 days; climb, count|Y: second Gazelle −1.5 counted, 115 to 240 played|N|Open|H1438:20; R2369|APPROX|–|
|17|Pairs below their better card (108 of 175)|01|CK|–|Y: pair scores unusable|N|Rerun declined|R269,2399|INSTR|–|
|18|Deck copies that matter, "from the card texts"|01|MF; OC 03 (his line)|2 days; climb, counts|Y: 90, then 195 to 205 with a second Gazelle|N|Retired|R606,2172; F A11|APPROX|–|
|19|Does the player play around hand traps|01|UP, deferred; ruled 03|2.5 days|Y: 44 of 130 hands change line|Z, N|Part built|H2201:19; R2227,2329|TREE|C|
|20|Opponent sees our hand, waits for the worst point|01|OC 03 (his line)|52 hours; every hand-trap number|Y: imported list rank 50 to 674|Z|First chance|R2140,2185,2345|READ|D|
|21|Deck sizes compared per deck|01|CK|one night|Y: larger decks led|S|Value rule|R577|APPROX|F|
|22|Five-measure frontier never narrows|01|CK|one night|Y: no list named|Z|One number|R596; S113|FRAME|–|
|23|One number per build|02|MF|2 days|U|Z|"Never asked directly"|R636; H0925:85|FRAME|E|
|24|Would more scoring inform|02|OC (refused 21 hours)|–|Y: run dropped|S|About a point|R701-722|SIZE|–|
|25|Non-engine cards interchangeable|01|OC 02; RV 04|3 days|N on 60 hands, else U|T, N|"Unsound"|R85,785; F A4|APPROX|–|
|26|Second Chimera Fusion worth nothing in Deck|02|OC|1 day|Y: −2.1 to −0.4|N|Tested|R831-861|COVER|F|
|27|A hand's value from two different lines|02|AC|since the climb|U|S|Superseded|R777|APPROX|–|
|28|What the opponent holds (17, "roughly 18", 18 of 40; Nibiru copies "not to be asked about")|02|UP; what-if after OC 03|1 day|Y: 17 one core, 11 the other|Z; S re-prices|Draw model unconfirmed|R865,1776,1813; S91; H1212:19|WORLD|–|
|29|Eight hand traps against our cards|02|UP (23 tests)|–|N|T, E|Agree|R877|CARD|A|
|30|Veiler and Impermanence as one|02|MF; pilot agreed|–|U|N|Stands|R926|APPROX|D|
|31|Fuwalos: "50% a draw", price a placeholder|02|UP; MF|2.5 days|U|Z, S|Open|R870,1095; S422|PRICE|D/E|
|32|Second hand trap leaves 0.68|03|MF, bracketed|1 day|Y at 15 and 20|N|Sets scored|R1546,1639,2306|APPROX|–|
|33|Answer search too short; "lower bounds"|02|MF, then CK|5 hours|Y: One for One 60 to 99|N|Measured|R1104,1264,1403|INSTR|–|
|34|Rabbit beside Apprentice "unused"|02|CK (replay)|5 hours|Y: withdrawn|T, E|Discard cost|R1112,1273|CARD|A|
|35|The weight picks which card pays a cost|02|AC|since 01|U|D|Never cut by score|R1501; S265|TREE|E|
|36|Openings change with the opponent's card list|02|CK|2 days|Y: cross-file comparisons void|E|Open|R1289,2378|INSTR|–|
|37|Starters share the Normal Summon|02|CK|–|N|T, E|Stands|R1011|CARD|A|
|38|A hand behaves the same in any list|02|MF; RV 04|2 days; the count|Y (row 18)|N|Contradicted|R1053,1681; F A5|APPROX|–|
|39|Extenders; outside cards|02|OC|–|Y: cuts "not findings"|Z|"None for now"|R1151,1169|COVER|F|
|40|"Five hand traps" built as 50|03|OC ("18-25 engine cards")|hours|Y, withdrawn|Z|25 stays|R1695,1755|READ|E|
|41|Best list on the build-space cap|03|CK|–|Y: "not a list to play"|Z|Opened, unruled|R1611,1762|COVER|F|
|42|Every list kept three Rabbit|03|OC ("We're certain?")|hours|Y: "does not earn its slots" corrected|S|Recounted|R1864,1907|COVER|F|
|43|Chimera Fusion live "one hand in 17"|02|OC (his odds)|1 day|Y: worst slot to level|T, S, N|A stored hand contradicted it|R1922,1943,2077|COVER|A/F|
|44|Is a known line calculated correctly|03|OC|–|Y: exposed 18, 20|E|Replayed|R2103|INSTR|C|
|45|Two questions he could not parse|03, 04|asked|–|N|N|Withdrawn|R2126,2166; S351|COMP|C|
|46|First chance, card by card|03|UP; corrected before the build|none|N|Z|Built|R2200|TREE|D|
|47|"Wait on the ash" alone; Ghost Ogre's other habit|03|MF|1 day|U|Z|Open|R2221,2385|READ|D|
|48|Third Gazelle adds nothing|03|MF|1 day|U|N|Open|R2265|APPROX|F|
|49|Apprentice, second Gazelle: sign flips by reading|03|CK|–|U|N|Open|R2359|TREE|C|
|50|Run time and size|01-04|CK; RV|–|N|E|Open|R589,1298; F E3|SIZE|–|
|51|Noise or inputs|04|RV|4 days|Y: diagnosis rejected|S|Inputs|S47|FRAME|–|
|52|"No uncertainty", exact, whole space|04|RV|–|Y: claim narrowed|Z|Accepted|S372|FRAME|–|
|53|Vacuum-first built as knockouts|04|RV|hours|Y: deleted|S|Replaced|B38|READ|–|
|54|Position signature; silent narrowing; fixed shuffle|04|RV|pre-existing|U|E, D|Open|S277; F E2|INSTR|G|
|55|Behaviours text cannot settle; Mind Scan's reveal|04|RV|4 days|U|E|Stage 1|F B3,D,E1|CARD|A|
|56|Dominus rules|04|asked|–|U|Z|Open|S392|TREE|D|
|57|Engine patching|04|asked|–|U|D|Open|S391|FRAME|G|
|58|His margin|04|asked|–|U|Z|Open|S358|PRICE|E|
|59|First two lists|04|asked|–|U|S|By rule|S485|COVER|F|
|60|What he authorised|01-02|MF|–|N|Z|Open|H1212:20|FRAME|–|

## 2. Kinds, built from the rows (ARGUED)

Named by what the members need done to them.

- **READ (4).** His sentence was shorter than what got built; the unknown is that a reading exists. Needs the reading shown back as one concrete case before anything rests on it. Row 46 is the one time that happened, and it cost nothing.
- **PRICE (5).** His inputs that only re-weigh stored results. Can be swept without him in minutes (R1526, R1808).
- **TREE (6).** Inputs or rules that change which positions exist. Each reading is a new solve (the first-chance rebuild and run: one evening, R2271).
- **WORLD (3).** Facts about real opponents and formats. Nothing in the model settles them; they can only be declared and swept.
- **APPROX (10).** A shortcut the model chose in place of computing. Its error is checkable without him.
- **COVER (6).** Part of the declared space never varied or sampled.
- **INSTR (11).** The tool does something other than believed. Only a check with a known answer exposes it.
- **CARD (4).** What a card does: text, then engine.
- **COMP (3).** Things asked of him that the tool should compute, or plain facts he holds.
- **SIZE (2).** Whether, and how fast, something can be computed.
- **FRAME (6).** What the question, the deliverable or his authority is.

## 3. Section 17's classes against the rows (ARGUED from the table)

Of 60 rows, 33 fit one class, 4 fit two, 23 fit none. Class H has no rows, by construction. B has two; every other class has five or more.

- **Missing: readings.** Section 17 begins at "classify it", which assumes the unknown was noticed. In rows 20, 40 and 53 the model did not know it was guessing.
- **Missing: what the opponent holds** (rows 7, 28). Class D covers when a card is used, not which cards and how many. These rows reversed the answer twice.
- **Missing: instrument faults and feasibility** (13 rows, 8 unclassed). Class G is "engineering choices"; a fault is not a choice.
- **G's default is the record's failure mode.** "The model decides and records why" is what happened to rows 16, 18 and 32. They sat in the handoffs' owed lists (26 bullets by 12-04, none conducted, H1010:24) until one broke.
- **A is too narrow.** Card facts also entered through hand-written rules (rows 18, 34, 43), where no engine arbitrates. "The engine is the authority" would also have blessed rows 1 and 2, which were our own binding.
- **C's "no bracket needed" is contradicted.** Rows 19 and 49: three readings of our play disagree in sign on two cards.
- **F's default removes a detector.** "Generated by rule, not named by him": his naming caught rows 26, 39, 42 and 43.
- **E leaks.** Row 35: worth changed the tree.
- **B** is silent on the unplayed opponent's turn (R1741).
- **Redundant:** none. Overlaps: B with G (row 11), D with E (31), E with G (14), A with F (43).

## 4. What predicted trouble

RECORD counts from the table. 29 rows changed a reported conclusion. What finally exposed them: the owner after seeing output, 14; a check, measurement or bracket of the model's, 10; reviewers, 4; accident, 1. Four of the 29 (rows 7, 8, 19, 28) had been asked up front: the answer was "for now", deferred, or words the model turned into a number. Six up-front rows (3, 4, 5, 6, 29, 46) never reversed.

ARGUED, in order of weight:

1. **A confident guess, built without being shown.** 13 Y rows were live a day or more. Eleven carried a guess of the model's (7, 8, 16, 18, 19, 20, 26, 28, 32, 38, 43); two were instrument behaviour (13, 36).
2. **Flagged is not tested.** 15 rows were flagged by the model at birth. Three it then checked (30, 32, 33). Four broke later through the owner or a reviewer (8, 16, 18, 38). Eight are untested today.
3. **Tree against price.** Reversals that only re-price (rows 8, 28, 40) were recounted within one morning (commits 10:48 to 11:31 on 12-03). Row 20, which changes the tree, voided 52 hours of runs.
4. **Checked or inferred.** Card facts tested first (row 29, and the 17 candidate-card checks of R101) cost nothing. Card facts inferred from results or written into a rule (18, 34, 43) each produced a wrong statement.
5. **Did it print something he could hold against a prior?** 12 of the 14 owner-exposed rows did. Unknowns that only shaped numbers (9, 10, 11, 27, 35) he never corrected.

## 5. Silent longest, and what exposed each (RECORD)

|Row|Silent|Exposed by|
|---|---|---|
|1, 54|Before the investigation|Rewriting from engine source; reviewers reading code|
|9, 11|4 days|Nothing yet; a reviewer, for the opponent's deck|
|55 (Mind Scan's reveal)|4 days|An analyst reading the card text (F B3)|
|10|3 days|An analyst reading Rahamu's text|
|16|3 days|His three-card line (R2369)|
|20|52 hours|His line replayed: 90 to 100 against 15 to 25 (R2140)|
|18|2 days|His sentence "search a second copy of gazelle" (R2168)|
|8|2 days|His prior, "18-25 engine cards" (R1755)|
|43|1 day|His prior, "greater than 90%" (R1925); a scored pilot hand already contradicted the reading (R1943) and nobody had looked|

ARGUED. Four channels did the catching: his prior against a printed number; his known line replayed; an invariant (rows 12, 17, 21, 33); independent readers of text and code (all on 12-04). The owed list caught nothing.

## 6. Not determinable from the record

- The chat itself. Only quoted sentences survive, so questions asked and ignored are undercounted.
- How long rows 1, 2 and 54 were live before 12-01.
- Whether any U row would change a conclusion: 22 rows.
- Whether the reviewer-reported defects of row 54 are real (one confirmed, S277).
- His time per correction.
- CONJECTURE only: the cause of row 36 (R2380, "not checked further").
