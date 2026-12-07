**Structure of value: Toon Chimera list optimisation (analysis on paper, nothing run)**

Card facts are from `cards.cdb` unless a README line is cited. Arithmetic is my own throwaway computation.

**1. Hand value (Q1)**
- 1.1 PROVEN. Without draws, v(h, D) is the best score over lines whose hand-need fits h and whose Deck-need fits D = list − h. Every pool effect reads "You can", so v is a monotone max over finite "footprints". The list enters as step thresholds on copies left, at most 3 per name.
- 1.2 PROVEN. v is monotone in the hand only with the Deck held fixed. Within a list, a card in hand is a copy missing from the Deck. Mirror Swordknight summons "from your Deck" only; Berfomet the Mythical King and Mask Master send "from your Deck". A drawn one-of Big-Winged Berfomet (Level 5) or Mask Master (Level 8) is worse than the same card in the Deck.
- 1.3 PROVEN. v is not monotone in the Deck multiset. Guardian Chimera draws per hand material and Rahamu redraws at End Phase. There the whole composition matters, including the non-engine count.
- 1.4 PROVEN. Non-engine cards are not blank in the one-sided game:
  - One for One costs "1 monster from your hand"; Apprentice and A Bao A Qu "discard 1 card".
  - Chimera Fusion needs a Beast or Fiend; Skull Meister qualifies (README 785–789).
  - Guardian Chimera takes any three names; the Links take "2 Effect Monsters".
  - Ash, Ghost Ogre and Veiler carry the Tuner flag (0x1000), and the Extra Deck holds two Synchros.
  - Proxy F summons a monster of 1000 ATK or less from hand; all nine non-engine monsters qualify.
  - Infinite Impermanence, a Trap, does none of this.
  - README 298 and 806 record such uses. Pooling them as one card (the 36,164 count) is unsound; at least four functional classes are needed.

**2. Saturation (Q2)**
- 2.1 PROVEN. A ceiling C* exists: 15 single Extra Deck copies, name-locked once-per-turn on nearly every engine effect, Toon World "thrice". The exception is Rabbit's search, a per-copy "Once per turn", which is why a second Rabbit matters.
- 2.2 ARGUED. One-card hands sit near it. With no hand trap a starter alone scores 238 against 260 for the best pairs (README 1563–1575). Four-engine hands beat their sub-hands by 2.9 on average, five-engine by 0 (README 727–732).
- 2.3 PROVEN arithmetic, given 2.2. V₁ ≈ C*(1 − β) + w·kept, where β is the dead-hand rate and convex in the count s of live-alone cards.
  - At C* = 250 the s-th live card is worth 5.7 at s = 14, 3.4 at 17, 1.5 at 21.
  - A kept slot is worth w·5/40: 3.1 at w = 25, 6.25 at 50.
  - The one-sided optimum is their crossing: s ≈ 17 at 25, s ≈ 13 at 50.
- 2.4 PROVEN. The one-sided game can discriminate: exact dead rate, ceiling differences by starter class, the 1.2 and threshold effects. It cannot: redundancy, a second starter (README 1593), any insurance value. It is the declared game's empty-holding cell, weight C(22,5)/C(40,5) = 4.0%.

**3. Decomposition (Q3)**
- 3.1 PROVEN. Lower bound: a sub-hand's line replays if its footprint fits. Upper bound: v(h, D) ≤ v(h, D_max) absent draws.
- 3.2 PROVEN. Footprint certificate: solve h once on D_max. That value is exact for every list whose Deck covers the optimal line's footprint; otherwise re-solve on the reduced Deck. This replaces the `deck_copies` assumption.
- 3.3 PROVEN. v is neither sub- nor supermodular. Two starters substitute (one Normal Summon); Chimera Fusion plus two monsters complement. A sub-hand determines the value only when the sandwich closes: best sub-hand below, min(C*, super-hand) above.
- 3.4 CONJECTURE. One-sided interaction order is at most 3. Test: 20 exact four-engine hands against their triples.
- 3.5 ARGUED. In the declared game the order is higher: 64% of holdings have two or more hand traps, and a third card moved 115 to 240 (README 2369).
- Proof obligations: optionality; footprint fit counting copies in hand; draws bounded separately (best draw above, null draw below); non-engine class.

**4. Bounds and precision (Q4)**
- 4.1 PROVEN by coupling. V(L + b − a) − V(L) = (1/8)·E[v(H₄ + b) − v(H₄ + a)] + (7/8)·E[Deck term]. The Deck term is nonzero only at a threshold crossing or a draw. A 1-point list difference needs about 8-point accuracy on paired four-card contexts.
- 4.2 PROVEN arithmetic. Hands with three or fewer engine cards are 1,460 of 36,164 types (README 503). They carry 72% of deals at 17 non-engine, 58% at 14, 20% at 7.
- 4.3 ARGUED. Exact solves belong on those hands. The four- and five-engine hands need a sandwich gap of about 2.4–3.6 points for a 1-point resolution, which is borderline against 2.2.

**5. List level (Q5)**
- 5.1 PROVEN. With a Deck-free v, V is a polynomial of degree at most 5 in the copy counts. Footprints add higher orders. It is not concave (3.3), so an exchange-local optimum is not guaranteed global.
- 5.2 PROVEN by recount. The 3,062,672,917 forty-card lists are 19,025,093 engine cores times non-engine fills. Fills matter only by functional class.
- 5.3 ARGUED. Enumerating every core by table lookup with one-swap increments is feasible. The hand table is the bottleneck, not the list search.
- 5.4 ARGUED. "Best" is the undominated set under intervals on paired differences (shared hands cancel), above a declared threshold.

**6. One-sided to declared (Q6)**
- 6.1 PROVEN. The opponent has no decisions; the rule is a function of holding and public history. The declared game is single-agent expectimax, with a chance node at the first event of each class.
- 6.2 PROVEN from README 2207–2219. An unused hand trap at a passed chance proves that kind absent. Exceptions: Ash when Veiler or Impermanence took the same activation; Ghost Ogre until a Field Spell effect activates.
- 6.3 ARGUED. Knowledge is per kind {untested, absent, used j}, capped at 3¹¹ = 177,147. It is a function of the public position (their Graveyard, which classes have occurred), so it adds little state. Our lever is choosing which effect is first of each class.
- 6.4 PROVEN text, engine behaviour unchecked. Mind Scan: the opponent "must keep their hand revealed" while we have a Toon card on field or in Graveyard. Information is purchasable.
- 6.5 The no-opponent solve gives exactly this:
  - The exact value of the 4% cell, and the tree prefix before the first intervention.
  - A lower bound, only by replaying a line against holdings.
  - No sound upper bound. Dharc triggers when destroyed by an opponent's effect, Nibiru hands us a token, and the score may credit their spent cards.
  - No closed substrate. A negation leaves cost-paid, no-effect positions outside the one-sided reachable set.
- 6.6 ARGUED. If the tree is stored with chance branches and leaf features, hand-trap count and odds re-price without the engine. Timing does not; it changes the tree.

**7. Sensitivity (Q7)**
- PROVEN. The one-sided game cannot see opponent count, timing or odds. It sees score sizes only through the argmax, and the kept-card value only as a linear term.
- Input-free: hand odds; the dead-hand set and rate; each hand's set of reachable end positions; footprints.
- ARGUED. Card dominance is input-free: Terraforming's text is Bifrost's without the Extra Deck cost or the per-turn limit.
- "Bifrost and Terraforming each cost a slot" is measured against a w-valued slot, so it is not input-free.

**8. Non-engine count (Q8)**
- PROVEN. In-model non-engine value is w·kept (an input), plus the 1.4 uses, plus our Ash against Fuwalos (README 1552). So ∂V/∂n = −price(n) + w·(5/40)·(share kept), and n*(w) is a step function of w. README 2354–2358 shows it.
- Honest bounds:
  - Structural: 7 ≤ n ≤ 23 at 40 cards (minimum engine 17).
  - The price curve is convex (2.3), so its knee is reportable.
  - ARGUED symmetry cap: w is at most what one hand trap takes from us. Boards keep 0.61, 0.36, 0.23 against one, two, three (README 2304). The marginal value of a kept card is therefore concave, not linear, and holds only if their deck is as fragile as ours.

**What would change this analysis**
- Any mandatory or hand-size-dependent effect in the pool breaks 1.1.
- Draw lines (1.3) being common among optimal lines weakens the footprint certificate.
- Exact four-engine solves beating their triples by more than about 3 points refutes 3.4.
- A score not monotone in kept cards or Extra Deck contents breaks the bounds in 3.
- The engine not implementing Mind Scan's reveal changes 6.4.
- Dominus rules or a holding-timing opponent add opponent decisions, and 6.1 fails.
- A played opponent turn would make w endogenous and dissolve 8.