Sources: "cdb" = `/Users/zacharyhartley/Code/ygo-combo-pipeline/cards.cdb`; "script" = `/Users/zacharyhartley/ygopro-scripts/official/c<id>.lua`, for engine behaviour only. All 44 texts were read.

**1. State. ARGUED.** Per card: code, zone, zone index, face/position, and instance flags (an unlocked "Once per turn" spent on Rabbit, Evil Box or a Toon World copy; how it was summoned; Mask Master's changed Type; pending return from temporary banish). Per turn: Normal Summons, name-locked limits, Toon World's three uses and banished names, Berfomet's Extra Deck lock. Also phase, open Chain, pending triggers, Deck as a multiset plus known bottom cards, and the opponent's GY and field. Not needed: Deck order above the known bottom, copy identity when flags match, LP.

**2. What the signature drops. PROVEN** (`/Users/zacharyhartley/Code/ygo-combo-pipeline/src/ygo_combo/engine/state.py` lines 43-65, 110-111, 254-264). Copy counts, the Deck, the Extra Deck, zone index, position, all flags, the opponent. The legal-action set shows a spent effect only while it would otherwise be offered: Rabbit with its search spent and Rabbit unspent with no Toon World in the Deck share a key, then diverge once Evil Box returns a Toon World.

**3. The turn is finite. ARGUED.** Cards flow Deck/Extra, hand, field, GY, banished. Effects that move one back: Evil Box (GY to Deck, once per fresh instance), Faceless Mage's second effect, Chimera Fusion's GY effect, Mask Master (once per Duel), Big-Winged Berfomet, A Bao A Qu, Toon World's banish-and-return (once per name), Rahamu's End Phase effect. Extra Normal Summons: Rabbit, Rahamu. All are name-locked except Evil Box's, whose fresh arrivals are themselves bounded, so backward moves number about 20 at most; every unlocked action moves a card forward. Assumed, not card text: recycling a card does not refresh a name lock. PROVEN: Chimera Fusion's "Special Summon both" branch names two cards outside the pool (cdb alias column), so it is dead.

**4. Chance. PROVEN for the Main Phase:** every Deck access there is by content (cdb). Guardian Chimera's draw cannot be activated unless the opponent controls at least as many cards as field materials used (script c11321089; cdb text alone does not settle it). A Bao A Qu's draw is Standby Phase only. Chance exists only in the End Phase: Rahamu's redraw, Chimera King's random discard, and our own Mulcharmy if discarded with over six cards left. Consequence: for a hand and Deck multiset the Main Phase is deterministic reachability. A solve is a set of positions with no policy, expectation or shuffle nodes, plus one optional end lottery (Rahamu) computable from the Deck multiset.

**5. No blank exists. PROVEN** (cdb types). Every non-engine card except Infinite Impermanence is a monster, usable as material or discard. Ash Blossom, Ghost Ogre and Effect Veiler are the pool's only Tuners, and Psychic End Punisher needs one. "Four blanks" must name cards.

**6. Pools. ARGUED.** Toon, Chimera and Extra Deck share the Normal Summon, field bodies and zones, Berfomet's lock and the GY. From Rabbit alone the Chimera pool opens only through Berfomet King's send, so the pools run in series; commutation is inside the Toon pool and in side actions.

**7. Sizes. CONJECTURE.** Lines: about 27 macro-actions (owner's line), 4-8 enabled per idle prompt, plus targets, zones and positions: 10^20 to 10^30. Positions: at most 6x10^7 sets of cards leaving the Deck (five Toon picks from ten names, six Chimera fetches), times 10^-2 to 10^-3 for coupling, times 10^2 to 10^3 for placement and Extra Deck use: 10^7 to 10^9, on or above K3's 10^7. Weakest assumption: the coupling discount. Tighter on paper: write each effect as precondition/add/delete and enumerate the Toon pool alone exactly. Test: A3's count by depth. The measured 86-100% repeats are a sampler redrawing lines; they say nothing about commutation.

**8. Reductions.**
- Merging copies: sound as counts with equal instance flags, unsound as sets. ARGUED.
- Ignoring Deck order: sound through the Main Phase. PROVEN (finding 4).
- Ignoring zone index: unsound. Proxy F Magician and Dharc read "zone this card points to" (cdb). PROVEN.
- Ignoring timing windows: unsound. Toon World offers a banish before every resolution (cdb); the owner's line takes three Rabbit searches from two Rabbits, which that banish explains. ARGUED.
- Declining own Quick Effects: unsound by default; Comic Cat, Swordknight, Evil Box, A Bao A Qu and Rahamu are Quick Effects (cdb). CONJECTURE: outside the End Phase, responding reaches nothing that activating at idle does not. Test: exhaust one small hand both ways.
- Partial-order reduction: variants that preserve only dead ends are unsound, because every idle position can end the turn. Sleep sets are sound but save edges, not positions. ARGUED.
- Dominance: no effect creates a card, so no end position has more without less elsewhere; "undominated" is undefined until zones are ranked per card. PROVEN.

**9. Output. ARGUED.** Keep the position graph with labelled edges, plus one witness line per end position. The end set serves any later score by a plain maximum; a number or best line dies at the first refit.

A negated activation gives a position the no-opponent graph does not contain: cost paid and limit spent with no result, a hand trap in the opponent's GY that Evil Box and Dharc can reach, or a flag that does not exist one-sided (Veiler, Impermanence, Droll). Nor is it bounded by "same position, edge removed": the paid cost is a resource (Mask Master banishes a GY Spell). So spec section 10's "computed from the stored positions of stage A" is false: each cut is a new root needing the engine. Reusable: the solver (after one negate the rest is one-sided) and the graph as the index of cut points. That needs arbitrary roots and a key carrying negation flags and the opponent's GY.

**10. Engine threats. ARGUED.** State outside the board (Toon World's banished-name list is a Lua global, script c7293697); Mind Scan's declaration of any card name (script c34298391); a live End Phase (A Bao A Qu returns; Swordknight and Evil Box can still act); seeded shuffles making End Phase draws depend on Main Phase history.

**11. CONJECTURE.** Evil Box can return Extra Deck monsters from the GY (script filter is "able to return to Deck" only), giving Extra Deck recursion. Test: one ScriptedDuel case.

**What would change this analysis**
- An opponent who controls a card, or an added card that draws in the Main Phase: chance moves mid-turn.
- cdb differing from the printed cards (name treatment of Gazelle/Berfomet): Chimera Fusion's second branch goes live.
- Finding 11 true: sizes grow, finiteness holds.
- A measured count far outside 10^7 to 10^9.