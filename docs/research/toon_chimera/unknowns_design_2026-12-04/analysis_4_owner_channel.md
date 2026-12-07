# Analysis 4: the channel between the pipeline and its owner

H1 to H12 are the twelve handoffs in time order, cited H:line; RM:n is a README line; MS§ the spec; BD§ the breakdown design. **REC** = read in the record; **ARG** = my reasoning. Table cells are REC at the source cited; times built on and all counts are ARG (commit times from `git log`).

Forms: **A** abstract question; **O** options; **C** concrete rule or line from his deck; **R** result to react to; **P** plan or run to approve; **T** told, no question; **V** volunteered.

## 1. Every exchange found

| # | Date | Put to him (form) | His answer | Model's reading | Verdict; time built on | Changed a conclusion |
|---|---|---|---|---|---|---|
| 1 | 12-01 | V: repo directives | "you can always commit and push no need to confirm with me" (H1:50) | standing authority | unchecked (H12:59) | no |
| 2 | 12-01 | C: a passcode in his export | "Yes its ip masquerena" (H2:52) | — | right | no |
| 3 | 12-01 | A (seven questions, one at a time, H3:29): the opponent | "For now we'll just test against a single ash" | one Ash | right | no |
| 4 | 12-01 | A: non-engine cards | "for now we'll give all nonengine the same value" | one card, played as Ash or Ghost Ogre (RM:487) | too wide; ~20 h | exposed by 11 |
| 5 | 12-01 | A: a kept hand trap | "closer to equal, hand traps are interaction too" | 25 a card | never checked as a size; retired MS§11 | yes (RM:691) |
| 6 | 12-01 | A: which hands combo | "you should be able to figure that out" (H3:61) | pushback | right | no |
| 7 | 12-01 | T: scoring choices, among them the board after the End Phase, twice (H3:19) | none | silence as acceptance | never checked; re-put 12-04 (37) | open |
| 8 | 12-01 | A: play around the Ash? | "Lets wait on that for later" (H4:69) | the player does not (RM:455) | deferred 2 days | later (29) |
| 9 | 12-01 | P: four hand-picked builds; then a narrower night | "everything is on the table" (RM:467, RM:512) | climb over the whole space | did not converge (H5:60) | redirect |
| 10 | 12-01 | O: run picks its own builds? | "unattended, with the log" (RM:471) | — | right | no |
| 11 | 12-02 | V, twice, on seeing lists | Skull Meister "is a fiend" (RM:785); "I find the 1 chimera fusion suspicious" (RM:831) | two tests | no gain; "about even", then 26 | exposed 4; yes |
| 12 | 12-02 | A: how often to assume the Ash, with a one-number rule | "you do the match" (RM:633) | 33.8%; rule taken as unobjected | number right; rule never ruled (RM:636) | no |
| 13 | 12-02 | P: a 21-hour run | "I don't want to waste compute" (RM:703) | pushback | right (H6:75) | run dropped |
| 14 | 12-02 | V | eight hand traps, used "at the best moment" (RM:865) | opponent sees everything, worst moment and target (H6:21) | wrong; ~29 h (c2e7f2a to b68f603) | every number after a hand trap redone |
| 15 | 12-02 | A: copies of Nibiru | not verbatim: "not to be asked about" (H6:19) | pushback | — | no |
| 16 | 12-02 | R: the model's recommended list | "not assume the previous list ... is hte optimal" (RM:963) | withdrawn | right | yes |
| 17 | 12-02 | P: the next run | "handoff before we do the next run"; "max throughput in my absence" (H6:19) | launched before the handoff | never checked | no |
| 18 | 12-02 | R: the 73-hand run | "it looks like we need more extenders" (RM:1151) | steps 1 and 2 | right | yes |
| 19 | 12-02 | V | Droll: "we can't play around it" (RM:1176) | no list judged on Droll | right | scope |
| 20 | 12-01 to 03 | P: six run requests | five go-aheads, one no (RM:1226, RM:2400) | — | right | no |
| 21 | 12-03 | O: three dialogs (RM:1513) | the recommended option each time | — | right | no |
| 22 | 12-03 | R: the count | "roughly as strong as 5 handtraps" (RM:1695) | 50 a card | wrong; 16 min (2ad293d to c462629) | withdrawn |
| 23 | 12-03 | R: the count at 50 | "on average decks tend to have 18-25 engine cards" (RM:1755) | the engine count is his check | right | yes: located the opponent's count |
| 24 | 12-03 | O: 17, lighter, or a mix | "roughly 18 hand traps" (RM:1813) | his copy list plus a third Impermanence | overtaken 12-04: "18 is just to figure out the statistics" | yes |
| 25 | 12-03 | V, on the result | "even if ... cut down on toon cards" (RM:1864) | counted | every list had paid with hand traps | yes |
| 26 | 12-03 | R: "one hand in 17" | "there's no way that's true" (RM:1923) | "both numbers are right", then a run | "Zach was right" (RM:2040); 2.5 h | yes |
| 27 | 12-03 | V then C: his Rahamu line pinned, both readings beside it | "I don't understand the question ... it would search a second copy of gazelle ... at first good chance they see" (RM:2166) | first-chance opponent; a second Gazelle | right | yes, twice |
| 28 | 12-03 | C: a proposed rule for each card | "Typically people imperm or veiler the first monster effect and wait on the ash" (RM:2202) | Ash waits only behind Veiler or Impermanence | never checked (H10:22) | the rule |
| 29 | 12-03 | A: does the player know the rest of their hand? | "make the best plays based on information they don't have ... without minimal loss in ceiling" (RM:2228) | highest expected value | never checked (MS§4) | yes |
| 30 | 12-02 to 04 | A: seven left unanswered (H9:22, H10:22) | none | the model went on | — | no |
| 31 | 12-04 | R: first-chance results | "I think we aren't going about this in the right way" (H10:16) | step-back | — | the approach |
| 32 | 12-04 | conversation; questions not recorded | nine statements (MS§13) | odds as a draw model | never checked (MS§4) | declared game |
| 33 | 12-04 | O: six recommendations, batched | "Yes looks good, although should we perhaps change the order?" (MS§13) | vacuum, knockouts, hand traps | too wide (BD§1); about 1 h | section 10 replaced |
| 34 | 12-04 | A: staging, engine patch, Dominus | "I'm concerned i had to come up with this idea" (H11:56) | a different question answered | — | no |
| 35 | 12-04 | A: when is Mind Scan live, which name | "What do you mean when is it live" (MS§13) | half answered; re-put, unanswered | withdrawn (MS§17) | no |
| 36 | 12-04 | R: the judged order | "yes replace section 10 with this order" | — | right | yes |
| 37 | 12-04 | A: five, one at a time | "I'm highly concerned on points 2-5" | pushback | — | MS§17 |

## 2. Which forms worked

| Form | Rows | What happened |
|---|---|---|
| A | 12 | 1 settled as asked (3). 3 read too wide or never checked (4, 5, 29). 3 answered as a different question (12, 34, 35). 3 pushed back (6, 15, 37). 1 deferred (8). 1 row of seven unanswered (30). |
| O | 4 | All answered in one message; two later overtaken (24, 33). |
| C | 3 | All settled with specifics; 27 and 28 corrected the model. |
| R | 7 | All drew a reply: five corrections by example or by a check (16, 18, 22, 23, 26), one stop (31), one one-line acceptance (36). |
| P | 4 | Two refused or redirected (9, 13); go-aheads given freely (20). |
| T | 1 | No reply. |
| V | 5 | Two came on seeing a list or result (11, 25). |

Corrected by example after seeing output: seven rows (11, 18, 22, 23, 25, 26, 27). Of twelve inputs that changed a conclusion, nine were volunteered or reactions to output; three were answers to questions (5, 24, 29).

## 3. The misreadings

| Reading | Verdict | What exposed it | Earliest exposure, and cost (ARG) |
|---|---|---|---|
| "at the best moment" as an opponent who sees our hand (14) | wrong, ~29 h | his own line pinned: 90 to 100 beside the run's 15 to 25 (RM:2135) | Stated in chat that morning, it drew nothing (H6:21). One pilot hand printed with where each hand trap landed: about 318 s (RM:946). |
| "same value" as "same card" (4) | too wide, ~20 h, one overnight climb | he saw the lists (11) | Chimera Fusion's text asks for "a Beast or Fiend monster" (RM:788): a text check, no engine. |
| "5 handtraps" as 50 a card (22) | wrong, 16 min | the count at 50 (3.5 min, no engine), shown as the deck it implies | Exposed about as early as possible. |
| "roughly 18" as a named copy list (24) | overtaken in a day | the 12-04 conversation | Showing the opponent's 18 cards by name. |
| the vacuum lean as three stages with knockouts (33) | too wide, about 1 h | independent designers and judges | As happened: one agent session. |

Standing and never checked: 25 from "closer to equal" (5); the End Phase by silence (7); the one-number rule by silence (12); "wait on the ash" (28); expected value from "safer lines" (29), which gives up 27 points in 44 of 130 hands (RM:2329); the odds model (32); Fuwalos at 25 a draw against his "50% chance" (RM:944).

## 4. What only he can supply

Distinct items put to him as questions, run requests excluded: 37.

- **(a) His judgment: 19.** Seven on the opponent (3, 14's reading, 24, 28, Nibiru, Ash alone, Dominus); five on worth (4, 5, the one-number rule, 17 or 19 non-engine, margin); six on scope (outside extenders, the narrower night, the recommendations, the declared game, the End Phase, what the player sees); his own "22 targets".
- **(b) Text, engine or computation: 5.** Which hands combo; the Ash share; the passcode; when Mind Scan is face-up (both stored lines end with it, RM:126); whether the Rahamu line "goes further" (RM:2172).
- **(c) Engineering: 9.** Run picks its builds; second pass; what runs next; stop at 07:30; three-card hands; the Ogre comparison; staging; engine patch; the two lists.
- **(d) A habit the solver should derive: 4.** Playing around the Ash; Mind Scan's name; sequencing for it; weighing a further hand trap.
- Outside the bins: nine run requests, which he asked to be put to him (RM:873).

The 12-04 questions against MS§17. On margin (a), the two lists (c), Mind Scan sequencing (d) and the engine patch (c), the sorting agrees. **End Phase (a): differs.** It is the edge of the game he declared; MS§17 settles it by default; it changes the tree (BD§3 item 3); the model had already chosen it on 12-01 (row 7). **Dominus (a): differs in part.** MS§17's default, "the first activation the engine lets it answer", is the rule put to him on 12-03 (RM:2200); he corrected it for Ash and Ghost Ogre and for the order of Ash against Veiler and Impermanence, and accepted the rest.

## 5. What he volunteered

Rows 11, 14, 18, 19, 23, 25, 26, 27, 33 and, on 12-04, pairwise end boards and unknowns as kinds (MS§13). What was on screen when each arrived (ARG): a decklist as card counts (11, 25); one card's rate (26); a value rule followed through to the deck it implies (23); what each hand trap leaves (18). His own line (27) he brought unprompted.

Twelve bundles holding about 63 named model choices were reported in prose and carried as "not objected to" (H10 to H12). No objection to any is recorded, including the one that was wrong for 29 hours.

## 6. His stated preferences about the channel

- Standing rule, a worklist title dated 2026-08-05, in every handoff: "WORK FULLY AUTONOMOUSLY; AGENTS ARE AUTHORISED; ZACH GIVES DECISIONS ONLY AND RUNS /handoff" (H1:57).
- Autonomy and runs: "I'll trust you to direct" (RM:1226); "I don't want to run the full investigation until we sign off" (RM:873).
- Form: "give me numerous end boards we deterministically generate and I'll tell you which ones are better"; "my lines should be checks not guides" (MS§13).
- Altitude: "this all still feels far to small scale" (MS§13).
- A session's reading, not his words: a question reaches him "only when it is shown to matter, as examples from his deck" (H12:58). Earlier sessions carried "one concrete question at a time" (H1 to H5), the form he rejected on 12-04.

Two channel facts. A Stop hook made each turn end on a question (H8:76); on 12-04 "I put the same two detail questions to Zach turn after turn" (H12:51). And "Gates conducted: 0" in all twelve handoffs: every ruling went by chat.

## 7. Decisions recorded as owed

The last three handoffs carry 33 owed lines, 28 on this investigation: 12 are rulings he already gave, owed only as artifacts; 12 are bundles of model choices; 4 are "put to Zach and not ruled". The list is not pruned: "the opponent sees everything" is still carried (H10:34) after being ruled wrong. MS§10 and §17 carry eight [P] marks.

Distinct questions open, with MS§14 items 7 and 8 and BD§7 folded in: 12. **His (a): 5**: margin, 17 or 19, Ash alone, Dominus, End Phase. **The model's (c): 5**: engine patch, three-card hands, Ogre comparison, the two lists, spec corrections. **The solver's (d): 2**: weighing a further hand trap, Mind Scan sequencing. Of the 63 bundled choices about eight touch his judgment.

## 8. Not determinable from the record

The wording of the model's questions (only his answers are quoted). Which of the nine 12-01 rulings were asked and which volunteered. Whether he read the reported choices. Whether "points 2-5" welcomes the margin question or only omits it. Whether "without minimal loss" means "with". How many questions the Stop hook caused.

**On the angle.** It holds, with one change: the dividing line in the record is less "asked or not asked" than "told or shown". Assumptions described in prose failed; output he could check by eye worked.
