"""Test builds of a deck directly: deal real opening hands from each build's own deck.

scripts/compare_builds.py values a hand by its best one- or two-card combination,
measured on one decklist. That cannot see what a build changes beyond which cards are
drawn: what is left in the Deck to fetch, a dead second copy, two starters that both
need the Normal Summon, three cards that work together. Dealing hands from a build
and searching each one in the engine measures all of those at once.

- build_deck: a build's decklist, written as changes from a base decklist.
- deal_positions / hand_at: opening hands, dealt so that builds can be compared hand
  for hand.
- check_build: the build against a build-space file (config/*_build_space.json).
- summarize / paired_difference: what the scored hands say about each build.

Builds are compared hand for hand. A build keeps every card it shares with the base
list in the same place in its list, and its new cards take the places of the ones it
cut. Deal number N takes the same five places from every build of the same size, so
two builds get the same hand whenever the deal misses the cards they differ in, and
differ by exactly the swapped cards otherwise. The difference between two builds is
then measured on the deals where they differ, not on the luck of two separate sets
of hands.

No engine is needed here.
"""

import math
import random
from collections import Counter
from typing import Dict, Iterable, List, Mapping, Optional, Sequence, Tuple

from ygo_combo.build_search import Measures

HAND_SIZE = 5


def build_deck(base: Sequence[int], changes: Mapping[int, int]) -> List[int]:
    """A build's main deck: the base list with copies added and cut.

    Cards that stay keep their place in the list. Each added copy takes the place of
    a cut copy while there is one, and goes on the end otherwise; places left empty
    by a build that cuts more than it adds are closed up.

    Args:
        base: Main deck passcodes, one entry per copy.
        changes: Passcode -> copies added (positive) or cut (negative).

    Returns:
        The build's main deck, one entry per copy.

    Raises:
        ValueError: If the build cuts more copies of a card than the base list has.
    """
    deck: List[Optional[int]] = list(base)
    for code, change in sorted(changes.items()):
        if change >= 0:
            continue
        places = [place for place, card in enumerate(deck) if card == code]
        if len(places) < -change:
            raise ValueError(f"Cannot cut {-change} of {code}: the base list has {len(places)}")
        for place in places[change:]:
            deck[place] = None
    # In the order the changes are written, so that two builds that start with the
    # same additions put them in the same places
    added = [code for code, change in changes.items() for _ in range(max(change, 0))]
    for place, card in enumerate(deck):
        if card is None and added:
            deck[place] = added.pop(0)
    return [card for card in deck if card is not None] + added


def deal_positions(deck_size: int, deals: int, seed: int = 0) -> List[Tuple[int, ...]]:
    """The places in a deck list that each deal takes its opening hand from.

    Depends only on the deck size, the number of deals and the seed, so builds of
    the same size are dealt from the same places, and asking for more deals keeps
    the earlier ones unchanged.

    Raises:
        ValueError: If the deck is smaller than an opening hand.
    """
    if deck_size < HAND_SIZE:
        raise ValueError(f"A deck of {deck_size} cards cannot deal a hand of {HAND_SIZE}")
    rng = random.Random(f"{seed}:{deck_size}")
    return [tuple(rng.sample(range(deck_size), HAND_SIZE)) for _ in range(deals)]


def hand_at(deck: Sequence[int], positions: Sequence[int]) -> List[int]:
    """The hand at those places, sorted so that the same cards are always the same hand."""
    return sorted(deck[place] for place in positions)


def dealt_hand_name(card_names: Iterable[str]) -> str:
    """What a dealt hand is called in a result file: all of its cards, in name order.

    A dealt hand can hold any number of any card, so every card is named; the order
    makes the same cards the same name however they were dealt.
    """
    return " + ".join(sorted(card_names))


def check_build(deck: Sequence[int], names: Mapping[int, str], space: Mapping) -> List[str]:
    """Everything about a build that breaks a build-space file's limits.

    Args:
        deck: Main deck passcodes, one entry per copy.
        names: Passcode -> card name, for every card in the deck.
        space: A build-space file: {"deck_size": {"min", "max"}, "cards": {name: {"min", "max"}}}.

    Returns:
        One sentence per broken limit; empty if the build is allowed.
    """
    problems = []
    size = space["deck_size"]
    if not size["min"] <= len(deck) <= size["max"]:
        problems.append(f"{len(deck)} cards, outside {size['min']} to {size['max']}")
    copies = Counter(names[code] for code in deck)
    for name in sorted(set(copies) - set(space["cards"])):
        problems.append(f"{name} is not in the build space")
    for name, limit in space["cards"].items():
        if not limit["min"] <= copies.get(name, 0) <= limit["max"]:
            problems.append(f"{copies.get(name, 0)} {name}, outside {limit['min']} to {limit['max']}")
    return problems


def board_without_kept_cards(record: Mapping) -> float:
    """A scored hand's board alone: its score less the points for cards kept in hand.

    A hand is dealt its non-engine cards, so counting them would credit the deal and
    not the play.
    """
    kept = record.get("evaluation", {}).get("non_engine_in_hand", 0)
    return float(record["board_score"] - record.get("kept_card_weight", 0) * kept)


def _mean_and_error(values: Sequence[float]) -> Tuple[float, float]:
    """Average and its standard error (0 with fewer than two values)."""
    if not values:
        return 0.0, 0.0
    mean = sum(values) / len(values)
    if len(values) < 2:
        return mean, 0.0
    variance = sum((value - mean) ** 2 for value in values) / (len(values) - 1)
    return mean, math.sqrt(variance / len(values))


def hand_measures(record: Mapping) -> Dict[str, float]:
    """The numbers a build is compared on, for one scored hand.

    Args:
        record: One hand's entry in a result file from scripts/evaluate_hands.py.

    Returns:
        brick (1 or 0), board (without the points for cards kept in hand), kept
        (non-engine cards kept in hand) and, if the hand was scored against an
        opponent's hand trap, board_after_hand_trap and brick_after_hand_trap.
    """
    measures = {
        "brick": 1.0 if record["brick"] else 0.0,
        "board": board_without_kept_cards(record),
        "kept": float(record.get("evaluation", {}).get("non_engine_in_hand", 0)),
    }
    if "hand_trap" in record:
        against = record.get("against_hand_trap")
        # Never offered: the hand trap had nothing to stop, so the hand ends as it did
        measures["board_after_hand_trap"] = (measures["board"] if against is None
                                             else board_without_kept_cards({**record, **against}))
        measures["brick_after_hand_trap"] = (measures["brick"] if against is None
                                             else (1.0 if against["brick"] else 0.0))
    return measures


def scored_hand(record: Mapping, kept_weight: float) -> Measures:
    """One scored hand as the climb's table keeps it (build_search.HandTable).

    Its score is its board plus kept_weight for each non-engine card kept in hand,
    whatever weight the hand was scored with, so that hands scored under different
    weights are comparable. After a hand trap, the cards counted are the ones kept
    in that line.

    Args:
        record: One hand's entry in a result file from scripts/evaluate_hands.py.
        kept_weight: Points for each non-engine card kept in hand.
    """
    numbers = hand_measures(record)
    score = numbers["board"] + kept_weight * numbers["kept"]
    if "board_after_hand_trap" not in numbers:
        return Measures(numbers["board"], bool(numbers["brick"]), None, None, score, None)
    against = record.get("against_hand_trap")
    kept_after = numbers["kept"] if against is None else against.get("evaluation", {}).get("non_engine_in_hand", 0)
    after = numbers["board_after_hand_trap"]
    return Measures(numbers["board"], bool(numbers["brick"]), after, bool(numbers["brick_after_hand_trap"]),
                    score, after + kept_weight * kept_after)


def summarize(labels: Sequence[str], results: Mapping[str, Mapping]) -> Dict[str, object]:
    """A build over its dealt hands, counting each deal once (a repeated hand counts twice).

    Args:
        labels: The result-file name of each dealt hand, in deal order.
        results: The build's result file from scripts/evaluate_hands.py.

    Returns:
        deals, scored (deals with a result), and for each measure its average and
        standard error as (mean, error): brick, board, kept, and with an opponent's
        hand trap board_after_hand_trap and brick_after_hand_trap.
    """
    scored = [hand_measures(results[label]) for label in labels if label in results]
    summary: Dict[str, object] = {"deals": len(labels), "scored": len(scored)}
    for measure in sorted({name for row in scored for name in row}):
        summary[measure] = _mean_and_error([row[measure] for row in scored if measure in row])
    return summary


def paired_difference(labels: Sequence[str], results: Mapping[str, Mapping],
                      base_labels: Sequence[str], base_results: Mapping[str, Mapping]
                      ) -> Dict[str, object]:
    """A build less another build, deal by deal, over the deals both have a result for.

    Deal N of one build is set against deal N of the other, so the two must have
    been dealt from the same places (the same deck size and seed).

    Returns:
        deals (compared), differing (deals where the two hands differ), and for each
        measure both builds have, the average difference and its standard error.
    """
    pairs = [(hand_measures(results[mine]), hand_measures(base_results[theirs]), mine != theirs)
             for mine, theirs in zip(labels, base_labels)
             if mine in results and theirs in base_results]
    difference: Dict[str, object] = {"deals": len(pairs), "differing": sum(1 for *_, d in pairs if d)}
    shared = set.intersection(*[set(a) & set(b) for a, b, _ in pairs]) if pairs else set()
    for measure in sorted(shared):
        difference[measure] = _mean_and_error([a[measure] - b[measure] for a, b, _ in pairs])
    return difference


__all__ = ["HAND_SIZE", "board_without_kept_cards", "build_deck", "check_build", "deal_positions",
           "dealt_hand_name", "hand_at", "hand_measures", "paired_difference", "scored_hand", "summarize"]
