"""Compare builds of a deck from what its hands can do.

The engine work is done elsewhere: scripts/evaluate_hands.py scores one-card and
two-card hands and writes them to a file. This module reads those scores and asks
what they mean for a build, which is only a matter of which cards are drawn:

- OutcomeTable: the best known board for a set of cards held together.
- build_metrics: over many sampled opening hands of a build, how often it bricks
  and how good its board is on average, next to its size and non-engine count.
- pareto_front: the builds that no other build beats on every measure.

A hand is valued by the best one-card or two-card combination inside it. That is a
lower bound (three cards together may do more), and it uses the scores as they were
measured, on one decklist: a build with fewer copies of a card that a line fetches
from the Deck may do worse than its hands' scores say.

No engine is needed here.
"""

import json
import random
from dataclasses import dataclass
from itertools import combinations
from pathlib import Path
from typing import Dict, FrozenSet, Iterable, List, Mapping, Optional, Sequence, Tuple

Build = Mapping[str, int]       # card name -> copies


@dataclass(frozen=True)
class HandOutcome:
    """What a set of cards held together was found to do."""
    cards: Tuple[str, ...]      # sorted card names; a card twice means two copies
    score: float                # board score, without the bonus for cards kept in hand
    brick: bool


class OutcomeTable:
    """Best known outcome for one-card and two-card combinations."""

    def __init__(self, outcomes: Iterable[HandOutcome]):
        self.outcomes: Dict[Tuple[str, ...], HandOutcome] = {}
        for outcome in outcomes:
            key = tuple(sorted(outcome.cards))
            known = self.outcomes.get(key)
            if known is None or outcome.score > known.score:
                self.outcomes[key] = HandOutcome(key, outcome.score, outcome.brick)

    @classmethod
    def from_results(cls, paths: Sequence[Path], filler: Iterable[str],
                     kept_card_weight: float = 0.0) -> "OutcomeTable":
        """Read result files written by scripts/evaluate_hands.py.

        Args:
            paths: Result JSON files.
            filler: Names of the cards that filled the hands up to five.
            kept_card_weight: Points each non-engine card kept in hand added to a
                score (the evaluation file's non_engine_in_hand); taken off again
                so that hands with different amounts of filler compare. An entry
                that records the weight it was scored with ("kept_card_weight")
                uses that instead.
        """
        filler_names = set(filler)
        outcomes = []
        for path in paths:
            for entry in json.loads(Path(path).read_text()).values():
                cards = tuple(name for name in entry["hand"] if name not in filler_names)
                kept = entry.get("evaluation", {}).get("non_engine_in_hand", 0)
                weight = entry.get("kept_card_weight", kept_card_weight)
                outcomes.append(HandOutcome(cards, entry["board_score"] - weight * kept,
                                            bool(entry["brick"])))
        return cls(outcomes)

    def engine_cards(self) -> FrozenSet[str]:
        """Every card that appears in the table."""
        return frozenset(name for key in self.outcomes for name in key)

    def value(self, hand: Sequence[str]) -> Tuple[float, bool]:
        """Score and brick flag of a hand: its best known one- or two-card combination.

        Cards the table does not know count for nothing. A hand with no known
        combination is a brick with score 0.
        """
        known = sorted(name for name in hand if (name,) in self.outcomes)
        best: Optional[HandOutcome] = None
        candidates: List[Tuple[str, ...]] = [(name,) for name in set(known)]
        candidates += list(set(combinations(known, 2)))
        for key in candidates:
            outcome = self.outcomes.get(key)
            if outcome is None:
                continue
            if best is None or (not outcome.brick, outcome.score) > (not best.brick, best.score):
                best = outcome
        if best is None:
            return 0.0, True
        return best.score, best.brick


def build_metrics(build: Build, table: OutcomeTable, non_engine: Iterable[str],
                  samples: int = 20000, seed: int = 0, hand_size: int = 5) -> Dict[str, float]:
    """Measures of a build over sampled opening hands.

    Args:
        build: Card name -> copies.
        table: Outcomes of the build's one-card and two-card combinations.
        non_engine: Names of the build's non-engine cards.
        samples: Opening hands to draw.
        seed: Random seed; the same seed draws the same hands.
        hand_size: Cards in an opening hand.

    Returns:
        deck_size, non_engine (copies in the deck), brick_rate (share of hands
        with no working combination), mean_score (average board score, bricks
        included) and mean_score_when_live (average over the other hands).
    """
    deck = [name for name, copies in sorted(build.items()) for _ in range(copies)]
    if len(deck) < hand_size:
        raise ValueError(f"A build of {len(deck)} cards cannot deal a hand of {hand_size}")
    non_engine_names = set(non_engine)
    rng = random.Random(seed)
    bricks, total, live_total = 0, 0.0, 0.0
    cache: Dict[Tuple[str, ...], Tuple[float, bool]] = {}
    for _ in range(samples):
        hand = tuple(sorted(rng.sample(deck, hand_size)))
        if hand not in cache:
            cache[hand] = table.value(hand)
        score, brick = cache[hand]
        if brick:
            bricks += 1
        else:
            live_total += score
        total += score
    live = samples - bricks
    return {
        "deck_size": len(deck),
        "non_engine": sum(copies for name, copies in build.items() if name in non_engine_names),
        "brick_rate": bricks / samples,
        "mean_score": total / samples,
        "mean_score_when_live": live_total / live if live else 0.0,
    }


def pareto_front(rows: Sequence[Mapping[str, float]], maximize: Sequence[str] = (),
                 minimize: Sequence[str] = ()) -> List[Mapping[str, float]]:
    """The rows that no other row beats.

    A row is beaten when another row is at least as good on every measure and
    better on one. Rows equal on every measure are all kept.

    Args:
        rows: One mapping of measures per build.
        maximize: Measures where higher is better.
        minimize: Measures where lower is better.
    """
    def key(row: Mapping[str, float]) -> Tuple[float, ...]:
        return tuple(row[m] for m in maximize) + tuple(-row[m] for m in minimize)

    keys = [key(row) for row in rows]
    front = []
    for index, mine in enumerate(keys):
        beaten = any(
            all(theirs[i] >= mine[i] for i in range(len(mine))) and theirs != mine
            for other, theirs in enumerate(keys) if other != index
        )
        if not beaten:
            front.append(rows[index])
    return front


__all__ = ["Build", "HandOutcome", "OutcomeTable", "build_metrics", "pareto_front"]
