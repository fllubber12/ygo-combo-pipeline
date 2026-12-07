# U5, built into the tool: unknowns as declared data the pipeline cannot run without

## 1. What an unknown is, and its kinds

An unknown is anything a reported number depends on that the pipeline did not compute and the owner did not rule in a form shown back to him. In the tool: every parameter a solve or report reads, and every prompt not answered by exploring all its options. Each must point at an entry in one assumptions file (deck data). No entry, no run.

Entries are sorted by handling, not by subject (B3, E3):

|Path|Property|Handling|
|---|---|---|
|Fact|a scripted duel or computation settles it within budget|run once; the test id is the evidence|
|Bound|settleable, beyond budget|an interval, carried into every difference|
|Price|readings only re-weigh a stored tree|swept everywhere, no engine|
|Tree|readings change which positions exist|closed list of readings; touched units re-solved|
|Condition|no computable output differs|printed on the claim; never an axis|
|Fault|a solve met something undeclared|the unit becomes an interval; a defect is logged|

Price against Tree is not an opinion: each parameter is tagged as read at solve time or report time, and the tag is tested (re-pricing must equal a fresh solve on small hands). Nothing fits no path: an unknown binds a parameter and the tag sorts it, or binds none and is a Condition.

Entry schema (generic): id; parameter; readings (two or more, or one plus the test that settled it); reading in force; author (owner; model's reading of the owner; model; inherited from the tool; outside world); evidence (ruling id, test id, "none"); shown-back record; status; core-hours resting on it (computed). A default is the in-force reading of an entry the owner did not author, and every number resting on one prints its id.

## 2. What a solve stores (B4)

- A fingerprint: hashes of engine binary, scripts, database and solver code, plus the id and reading of every solve-time entry. A stored solve that does not match the current file is refused, naming the entry that changed.
- End positions as features from the full digest (copies, face-down, negated, counters), never scores, taken at each declared cut point of the turn (before and after the End Phase). Exact chance nodes. No cut by score.
- Every window where a held opponent card could legally be used, as a use-or-pass branch found by the engine. Any timing rule over public information becomes a re-pricing, and "sees their hand" is searched exactly, so it truly bounds (B5c). This changes section 10's statement that timing cannot be re-priced.
- A prompt ledger: per message type, options offered and explored, addressee, and the entry id behind every non-exhaustive answer.
- Every line's end reason. An unknown prompt, refused answer, cap or exception is an open node, and the unit's value becomes an interval (principle 2). Nothing unknown becomes zero, or our best case.
- Touch sets per unit, which give each entry's footprint (B7) without a run: Deck cards referenced, effects activated, entries exercised.

## 3. The life of an unknown

|Step|Done by; artifact|Test that fails|
|---|---|---|
|Surface|config loader and prompt registry; an entry, author "inherited" if nobody chose|a parameter, or a message type in the engine's header, with neither an entry nor "explore all"|
|Attribute|schema check; author and evidence|author "owner" with no ruling id, or a value not verbatim in the ruling: forced to "model's reading"|
|Show back|runner; one example from his deck, his reply|over one machine-day of solves resting on an unshown reading: the runner refuses|
|Test|report compiler; verdict table|an open entry with neither footprint nor sweep|
|Close, axis or owner|report compiler; status, flip line, batch item|the compiler has no output path without the in-force and flip tables|

## 4. The test for "matters"

Conclusions are a declared list of differences between two lists. For each conclusion and entry (jointly where footprints overlap, B8) the compiler gives, per reading, an interval for the difference and a verdict: first ahead, second ahead, tied, undecided. An entry matters when two readings give different verdicts.

- Price: from stored trees, every unit, minutes, no engine. Breakpoints between readings are enumerated, not assumed monotone.
- Tree: first the footprint bound, at no cost: weight of touched units times score range. Below the distance to the nearest verdict boundary it closes untested. Otherwise touched units are re-solved, heaviest first, capped at a machine-day. A partial test is recorded "no flip found on N units", never "closed".
- Margin unknown: per conclusion, whether the sign is constant, and the smallest and largest absolute difference: "flips if your margin is under X". Score unfitted: only sign change, and swing over gap.

## 5. What reaches the owner

Reaches him, batched in the daily output, as boards, lines or lists-as-counts from his deck, as a choice where possible:

1. a model's reading of his words that binds a solve-time parameter, before a machine-day rests on it;
2. an entry only he can author (opponent, worth, edge of the game) whose readings give different verdicts;
3. the decisions section 10 already names.

Printed, never asked: Conditions; the share of weight in open nodes; the lists the rule chose, as card counts, so his naming stays a detector (E2).

Read-back: his answer becomes a ruling with an id; the next output prints it applied to each of his cards and every verdict it moved.

Never: Facts; our play (derived); engineering where no reading moves a number; entries with no flip; any question without an example.

## 6. Detectors for what nobody listed

|Detector|Fires when|Cannot see|
|---|---|---|
|Prompt registry, ledger|unknown type; offered exceeds explored; an opponent's prompt answered by us|a prompt the engine never raises|
|Loader, fingerprint|card with no script, database row or opponent rule; config key with no entry; anything a solve rests on changed|a wrong script or wrong pinned version; a constant written in code|
|Invariants|merged differs from unmerged; fixed line above plan; plan above sees-their-hand; a text dominance (deck data) broken|a fault both routes share|
|Untested effects|an answer used an effect no scripted duel covers|a test encoding the model's misreading|
|Predictions; printed lists and rates|he disagrees|a wrong number that looks plausible|

Not detectable inside (B9), carried as standing Conditions: an engine wrong everywhere, the database against the printed card, real opponents, whether his judgment tracks wins.

## 7. Worked through the record

|Unknown (row)|Caught by|Without him|He sees|
|---|---|---|---|
|Margin (58)|Price|flips stated as thresholds|ties at several margins|
|First two lists (59)|the comparison set is an entry|a rule picks|the lists as counts|
|Mind Scan sequencing|binds no parameter: cannot be asked|solver derives; a declaration with nothing to choose is an open node|exploit list|
|End Phase (10; silent 3 days)|loader: the cut point is a reading of "end of our first turn"|both cut points stored, re-priced|two boards, on a flip|
|Engine patch (57)|no reading moves a number|model decides; hash in fingerprint|nothing|
|Dominus rules (56)|new kinds: a re-solve; loader checks scripts and rules|windows stored: rules are Price|two boards, on a flip|
|Sees our hand (20; 52 hours)|value not in his words|machine-day cap|his line beside the number, within a day|
|Opponent's deck as fillers (11; 4 days)|config key with no entry|footprint: units touching their Deck or hand|only a flip|
|Kept-card weight 25 (8)|value not in his words|swept|"best count 7 to 19", day one|
|TCG flags (C2)|duel flags have no entry|no footprint before a run; stage 2 hands re-solved|"no flip found on four hands"|
|Chimera Fusion "one hand in 17" (43)|not the tool|nothing|his prior against the printed rate. Conceded.|

## 8. What changes, and the cost

- Stage 0: file, loader and compiler first, seeded with every config key and analysis 3's 22 points as "inherited"; the recount is the test's first run. About one added day.
- Stage 1: registry over every waiting message type (R3 needs it anyway), ledger, fingerprint, loader checks. One to two added days.
- Stage 2: stored format with reasons and touch sets. Done-when adds: zero answers without an entry.
- Stage 3: use-or-pass branches, the heaviest cost: the tree multiplies by windows per holding, unmeasured. Done-when adds: re-pricing to a second timing rule equals a fresh solve. If it outgrows the machine, the rule returns to the solve and timing is a Tree entry again.
- Stages 4 to 6: section 4's grid is generated from the file. At most six swept axes, ranked by verdicts flipped; the rest frozen and printed "not swept". Entries are bounded by parameters plus message types.
- Section 17 shrinks to the schema and path table. A new session reads the assumptions file and the last report first.

## 9. The strongest objection

A forced declaration is a filled-in form, not a true one; the owed list caught nothing (A7), and this is a longer one. But entries are computed against, not read, and attention goes only where a verdict flips. The objection wins three times. A session that sees one reading writes one, and no schema knows better (E1): the quote check and the day cap bound that damage without preventing it. Conditions are words on a page, and telling is what failed (D3). And a session can edit the tests.

## 10. One thing nobody asked

Where his rulings live. Every ruling went by chat (D6), and four asked up front still reversed because the answer was "for now" (A2). The quote check needs a rulings file: verbatim words, id, date, scope, and a "for now" flag that keeps the entry open.
