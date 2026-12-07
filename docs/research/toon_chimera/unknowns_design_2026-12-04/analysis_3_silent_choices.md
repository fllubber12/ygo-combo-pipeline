# Analysis 3: where the tool decides silently

Analyst 3 of 4, 2026-12-04. Source reading only; the only commands run were read-only lookups (`sqlite3 -readonly` on `cards.cdb`, `git rev-parse`, grep).

**Marks.** R = RECORD, read at the file and line given. A = ARGUED from those lines. C = CONJECTURE. A table cell with no mark is R.

**Short names** (under `src/ygo_combo/` unless a path is given):

- CE: `combo_enumeration.py`
- H: `enumeration/handlers.py`
- P: `enumeration/parsers.py`
- PS: `search/policy_search.py`
- FC: `search/first_chance.py`
- DF: `engine/duel_factory.py`
- ST: `engine/state.py`
- BC: `engine/board_capture.py`
- IF: `engine/interface.py`
- BS: `build_search.py`
- SHT: `scripts/score_hand_traps.py`
- EH: `scripts/evaluate_hands.py`
- **core**: the engine source at `~/Code/ygopro-core`, commit `e7f3e9b`, the version `docs/guides/UPDATING_ENGINE.md` names.

**On the angle.** It is the right question, with one correction. The spec's six defects describe the enumerator. The record's numbers came from the learning search (`LinePlayer` in PS), which reuses the enumerator's handlers and turns merging off (PS:305-306). So the narrowing of choices reached every number, the merge key and hash keys reached none, and the set-of-codes signature reached them through the score (ledger row 15). R.

## 1. The six defects of spec section 10

| # | Claim | Verdict | What the code does |
|---|---|---|---|
| 1 | Signature is sets of codes | CONFIRMED | ST:93-99, 110-111 build a frozenset per zone. It also holds no Deck, no opponent zone, no position; its equip pairs are always empty, because BC:216-224 never writes the field ST:116 reads. |
| 2a | First copy only | CONFIRMED, wider | H:311-320, 353-366, 391-396, 546-551, 603-609, 647-655, 237-242 merge by passcode alone. Location and controller are parsed (P:93-98) and ignored. A multi-select cannot take two copies of one name. Activations and summons from an open state are not merged (H:173, 197, 217). |
| 2b | One zone of each kind | CONFIRMED | H:96-115: one linked and one unlinked Main Monster Zone. H:446-447: the first free Spell & Trap Zone. |
| 2c | Attack Position always | CONFIRMED | H:466-480 answers 0x1. The allowed positions are never parsed (CE:573-575). |
| 2d | Our Quick Effect windows declined | CONFIRMED for the enumerator (CE:413-418); PARTLY for the search | PS:574-579 declines unless the opponent's hand trap is on the Chain. |
| 2e | Declarations dropped | CONFIRMED for the enumerator (CE:154-156, 420-425); PARTLY for the search | PS:330-343, 596-603: a card name is chosen from the hand traps the opponent still holds; Type, Attribute and number end the line. |
| 3 | Opponent is 40 fillers, hand traps on top | CONFIRMED | DF:313-335. They also draw five fillers (DF:239), so they hold 5+n cards. Every card they can draw is the filler (`config/constants.json`:7). |
| 4 | Deck shuffled by one fixed seed | PARTLY | Seed fixed at DF:225-228. But the engine's start-up does not shuffle (core `processor.cpp`:5010-5025): the Deck sits in decklist-file order (DF:286-299) until a card effect shuffles it. A. |
| 5 | Hash keys use the per-process string hash | CONFIRMED, narrow reach | `utils/hashing.py`:265, 273 hash strings. Card keys (257) hash integers and are stable. Keys are saved to disk by `checkpoint.py`:284. |
| 6 | Engine API has no copy or state query | PARTLY | No copy or save call exists (core `ocgapi.h`:28-45). Queries exist: per card (status, counters, materials, equip, target) and per field with the open Chain (core `ocgapi.cpp`:250-295). None exposes count limits, flags or activity counters. The code asks only for code, position, ATK, DEF, Link (BC:199, 283). |

## 2. Ledger of silent decision points, by consequence

| # | Where | What is decided | Visible anywhere? | What it could change |
|---|---|---|---|---|
| 1 | DF:230; `engine/bindings.py`:219-221 | Rules are Master Rule 5 flags only. The engine defines three TCG-only flags (core `ocgapi_constants.h`:411-413) that change simultaneous-trigger ordering and fast-effect timing (core `processor.cpp`:646-826). They are not in the bindings. | No. `tests/unit/test_chain_and_zones.py`:75 pins the constant. | Which triggers and response windows exist. A that it matters for a TCG player; C whether EDOPro sets them for TCG. |
| 2 | IF:433-434, 330-338 | A card with no script loads with no effects. A card absent from `cards.cdb` gets all-zero data. | No log. | A new card plays as a blank. The three Dominus cards appear in no source, config or test file; their scripts and rows exist today (checked). |
| 3 | IF:444-447 | An engine error goes to the Python log. The line continues and is scored. | Printed; not counted, not tied to a hand. | A broken effect scored as if it worked. |
| 4 | PS:529; CE:555-558, 573-575 | A prompt is the opponent's only if its parsed body says player 1. Position, yes/no and declaration prompts are not parsed, so one addressed to the opponent is answered by our policy and counted as our step. | No. | Nibiru's script summons with a choice of face-up position made by its controller (`~/ygopro-scripts/official/c27204311.lua`). A that this is such a prompt. |
| 5 | PS:553-571 | The opponent's other prompts take the first option, except their hand trap's target. | No. | Where their card lands; optional parts of their effects. |
| 6 | PS:535, 543; FC:118-121 | The opponent uses only listed hand traps, one per window. A card with no rule in `config/hand_trap_first_chance.json` is never used. | Pinned by `tests/unit/test_first_chance.py`:60. | A new opponent card silently does nothing: the best case for us. |
| 7 | PS:729-737, 780-782; SHT:192-204 | If no continuation after a hand trap can be played out, the turn ends there. If that fails too the offer is skipped, and with no later chance the hand scores as never hit. | `offers` is stored; no flag. | Scores after a hand trap too high. PS:730-733 records that the engine "refused a response" in practice. |
| 8 | H:472; core `playerop.cpp`:624-634 | ATK is answered even where not allowed. The engine then sends RETRY and the line ends. | Row 11. | Lines that must summon in Defense or face-down vanish. A. |
| 9 | H:138-271 | From an open state: no Monster Set, no position change, no Battle Phase. A card is Set only if Trap or Quick-Play, one copy. | Pinned (`tests/unit/test_handlers.py`:596). | End boards with a Set monster are unreachable. |
| 10 | P:86; H:273-379 | "Cancelable" is read and never offered. | No. | "Choose not to" outcomes. |
| 11 | CE:427-445; PS:557, 594-622 | RETRY, an unknown prompt, no possible response, or over 400 decisions end the line. Enumerator: nothing recorded. Search: a reason code and a score of −1 (PS:81). | Only `scripts/find_line.py`:45 prints the reason. | A hand whose good lines all die looks weak. |
| 12 | PS:330-343 | With no hand trap held there is nothing to declare; the line ends. | Pinned (`tests/integration/test_hand_trap_search.py`:208). | In a no-opponent solve every Mind Scan declaration is a dead line. A. |
| 13 | DF:286-299, with defect 4 | Draws before any shuffle read the file's order; after one, the fixed seed. | No. | Any line that draws (Guardian Chimera's draw: `tests/integration/test_chimera_cards.py`:440). A. |
| 14 | DF:239, 326-335 | The opponent's hand is five fillers plus the holding. | No. | A random discard from their hand (same file, 407) mostly hits fillers. A. |
| 15 | ST:498-535 on ST:110-111 | The score counts distinct passcodes: two copies of a boss, an interaction piece or any monster score once. | No. | Every board score. A. |
| 16 | BC:216-224 | The board keeps code, name, ATK, DEF. Face-down, negated, counters and materials are not seen. The opponent's side is not scored. | No. | A negated or face-down piece scores in full. |
| 17 | `config/toon_chimera_evaluation.json`:9-38, 83-94 | Weights 50, 30, 5, 10, 25 and hand-written card lists. | README 2418-2421: first guesses, unreviewed. | Every ranking. |
| 18 | SHT:69-71, 171-186, 281 | Fuwalos is special-cased by name. Draw prices 0 and 25; `scripts/count_hand_kinds.py`:402 uses 50. | Arguments. | The worth of their draws. |
| 19 | BS:257-276, 294-324 | An unscored hand is valued from another deck's score, from smaller hands inside it, or as zero and a brick. The best of all runs is kept (BS:231-249). | Yes: every build carries the shares measured, other_deck, from_part, unknown. | List values. |
| 20 | `build_test.py`:164-168 | A hand trap never offered leaves the hand unchanged. | Pinned (`tests/unit/test_read_hand_trap_run.py`:40). | Cannot be told from row 7. |
| 21 | CE:127-129; PS:86, 376; `enumeration/sum_utils.py`:23 | Caps: depth 50, 100,000 paths, 1,000 engine steps, 400 decisions, 400,000 remembered points, 20 cards in a sum. | Depth is a terminal reason; the rest silent. | A truncated tree read as complete. |
| 22 | CE:757-761, 805; `search/parallel.py`:384 | Exceptions are caught; the hand returns empty or scores 0. | A warning at most. | An error reads as a brick. |

Lower consequence, not tabled:

- The Deck-copies caps (`config/toon_chimera_build_space.json`:8-15, declared there as assumptions).
- Hand cards not in the Deck are dealt anyway (DF:175-192, pinned by `tests/unit/test_deck_plumbing.py`:35).
- Hands are filled with two Ash Blossom and two Ghost Ogre (EH:303-305).
- Numbers are rounded before builds are compared (`scripts/climb_builds.py`:160-164).
- The board is taken when the opponent's turn begins, so End Phase effects are inside (PS:517-518).

## 3. The prompt surface

The engine header (core `ocgapi_constants.h`) has 21 message types that wait for an answer:

- 10 battle command, 11 idle command
- 12 effect yes/no, 13 yes/no, 14 option
- 15 card, 16 chain, 18 place, 19 position, 20 tribute
- 21 sort chain, 22 counter, 23 sum, 24 disable field, 25 sort card, 26 select/unselect
- 132 rock-paper-scissors
- 140 to 143 declare Type, Attribute, card name, number

R for 20 of them (`engine/scripted_duel.py`:77-83); A for 132 (core `playerop.cpp`:1134).

How the current code answers them:

- **Every option, copies merged by name:** 12, 13, 14, 20, 23, 26, and 16 when it is a choice among our simultaneous triggers.
- **Some options:** 11 (row 9), 15 (no cancel), 18 (two zones at most).
- **Fixed default:** 19 (ATK); 16 as a response window (decline, or the first effect if one is forced, H:88-93).
- **Search only:** 142, from the opponent's held hand traps.
- **Not at all:** 10, 21, 22, 24, 25, 140, 141, 143, and 132, which CE:146 lists as informational.

**An unknown message today.**

- The enumerator logs only in verbose mode, then returns with no terminal and no counter (CE:434-445).
- The search ends the line as UNHANDLED or STUCK at −1 and prefers other lines. Neither SHT nor EH writes the reason to its result file.
- If every line of a hand dies, EH lists the hand in a `.failed.json` beside the results (EH:406-416) and SHT returns it with no lines (SHT:141-142).
- Only the test harness fails hard (`UnexpectedPrompt`, `engine/scripted_duel.py`:369, 454). It also answers sort prompts and reads the allowed positions (392-408), which the solver does not.

## 4. The authority chain for card behaviour

What a card does in a solve is its Lua script (looked up in `official/`, then `pre-release/`, then the top folder, IF:396), run by the engine binary, with stats from `cards.cdb` (IF:335). The engine never reads card text. `config/verified_cards.json` is outside the chain for this deck: 5 of the deck's 40 distinct passcodes are in it, and no Toon Chimera script imports the validator. R.

**What pins the three together:** a prose table, `UPDATING_ENGINE.md`:19-23. Today the checkouts match it (scripts `270da5be`, core `e7f3e9b`, by `git rev-parse`). Nothing in code checks: binary and database are gitignored, there is no checksum, no version call outside self-tests (IF:699), and no result file records a version. R.

**What changes silently on an update:** any card's behaviour (scripts); stats and new passcodes (database); rule processing and message layouts (engine). The parsers are hand-written from the engine source; only the sum parser reports a failed parse (P:396-409). A.

**Tests that would notice (R):**

- The scripted duels per card: `tests/integration/test_toon_cards.py`, `test_chimera_cards.py`, `test_toon_chimera_extra_deck.py`, `test_toon_chimera_candidates.py`, `test_hand_trap_interactions.py`.
- The stored lines replayed to their end boards: `test_toon_chimera_combo.py`; `test_policy_search.py` TestRabbitLine and TestSwordknightLine.
- `tests/regression/` and `tests/unit/test_data_integrity.py` guard the other deck, not this one.

**Where engine and printed text or rulings could differ unnoticed (A):**

- Any effect with no scripted duel, the three Dominus cards first.
- The TCG flags of row 1.
- Any ruling: the repo stores no official rulings, so nothing compares against them.
- The tests record the model's reading of the text when they were written, not a ruling.

## 5. Instrumentation that exists, and the gaps

**Exists (R).**

- A counter of lines dropped at a declaration (CE:198, 422), never printed or exported.
- Line reason codes (PS:143).
- A warning when a remembered line fails to repeat, a determinism detector (PS:585-589).
- Per-seed scores and waypoints passed (SHT:131-139; EH:138-142).
- Offer counts, lines and duels played, seconds.
- The failed-hands file and the "given up on" count in the climb log.
- The four shares of row 19.
- Hard failures on: an unknown "when" or duplicate card in the rule file (FC:64-66, 97-98); a card outside the build space (BS:100-102); a kind with no scored column (`hand_kinds.py`:291-294); mixed opponents (`scripts/count_hand_kinds.py`:440); a missing scoring file (ST:417-422).
- `tests/unit/test_first_chance.py`:123 ties the rule file to SHT's card list.

**Gaps (observations).**

- No count, by prompt type, of answers given by default: position, zone, declined window, forced first effect, opponent's first option.
- No count of copies merged.
- Reason codes do not reach the result files.
- Engine errors are not attached to a hand.
- A missing script or database row is not reported.
- No result carries the versions of engine, scripts, database or config.
- An unknown message is a hard failure in the test harness and a quiet end in the solver.
- Nothing checks who a prompt is addressed to.
- Nothing records which Deck cards a solve touched, or that the Deck was never shuffled.

## 6. Tests

**Pinned (R).**

- Card behaviours (section 4).
- Handler branching, with several silent choices pinned as intended: `test_always_returns_attack_position`, `test_deduplication_same_code_one_branch`, `test_uses_first_index_for_duplicates`, `test_spells_are_not_set` (`tests/unit/test_handlers.py`).
- Rows 6, 12 and 20, as marked in the ledger.
- The end-the-turn half of row 7 (`tests/integration/test_policy_search.py`:186).

**No test (A):** rows 1 (the choice; the constant is pinned), 2, 3, 4, 5, the skip in 7, 8, 10, 11, 13, 14, 15, 16, 21, 22.

**The handoffs' claim is confirmed (R).**

- No test imports `score_hand_traps.py`; only its reader is tested (`tests/unit/test_read_hand_trap_run.py`).
- No test mentions `climb_information.py`.
- Also untested: `compare_builds.py`, `find_line.py`.
- `climb_builds.py` has four tests, all through `--report` (`tests/integration/test_climb_builds.py`).

## 7. What reading could not determine

- How often rows 4, 7, 8 and 11 fired in the four-day runs: the reason codes were not saved.
- Whether Nibiru's summon really raises a position prompt (row 4), and whether any Toon Chimera effect offers only Defense or face-down positions (row 8).
- Whether the three TCG flags change any line of this deck (row 1).
- Whether the installed binary was built from `e7f3e9b`: the source checkout is at that commit; the binary carries no stamp I could read.
- Whether any line draws before the Deck is first shuffled (row 13).
