"""
Sum selection rules for MSG_SELECT_SUM.

The engine asks for a set of cards whose values reach a target, for example the
tributes of a Ritual Summon. Each card carries a value, and optionally a second
value it may count as instead. These functions enumerate the selections the
engine accepts; the rules mirror field::process(Processors::SelectSum) and
select_sum_check1 in ygopro-core's playerop.cpp.

There are two modes:
    exact (mode 0): the values must add up to exactly the target, and the number
        of selected cards must be within [min_select, max_select].
    at least (mode 1): the values must reach the target, and no selected card may
        be surplus (dropping the smallest one must fall short of the target).
"""

from collections.abc import Sequence
from itertools import combinations

SumValues = tuple[int, int]

# Selections are enumerated by brute force; this bounds the work for huge groups.
MAX_ENUMERATED_CARDS = 20


def card_sum_values(card: dict) -> SumValues:
    """Return a card's (value, alternative value) for a sum selection.

    The alternative value is 0 when the card has only one value.
    """
    value = card.get("value", 0) or card.get("level", 0)
    alternative = card.get("level2", 0) or 0
    if alternative == value:
        alternative = 0
    return value, alternative


def is_valid_exact_sum(values: Sequence[SumValues], target: int) -> bool:
    """Whether every card can be given one of its values so the total equals target.

    Mirrors select_sum_check1: an empty selection is never valid, and each card
    must contribute a positive amount that leaves room for the remaining cards.
    """
    def check(index: int, remaining: int) -> bool:
        if remaining == 0 or index == len(values):
            return False
        first, second = values[index]
        if index == len(values) - 1:
            return remaining in (first, second)
        return (remaining > first and check(index + 1, remaining - first)) or (
            second > 0 and remaining > second and check(index + 1, remaining - second)
        )

    return check(0, target)


def is_valid_at_least_sum(values: Sequence[SumValues], target: int) -> bool:
    """Whether the cards reach the target with no surplus card.

    Mirrors the engine's check: counting each card at its larger value the total
    must reach the target, and counting each at its smaller value the total
    without the smallest card must fall short of it.
    """
    if not values:
        return False
    smaller = [second if second and second < first else first for first, second in values]
    larger = [max(first, second) for first, second in values]
    return sum(larger) >= target and sum(smaller) - min(smaller) < target


def find_valid_sum_combinations(
    must_select: list[dict],
    can_select: list[dict],
    target_sum: int,
    min_select: int = 1,
    max_select: int = 5,
    mode: int = 0,
) -> list[list[int]]:
    """Find every selection from can_select that the engine accepts.

    Args:
        must_select: Cards that are always part of the sum.
        can_select: Cards that may be selected, in message order.
        target_sum: The value to reach.
        min_select: Fewest cards that may be selected (exact mode only).
        max_select: Most cards that may be selected (exact mode only).
        mode: 0 = exactly equal, 1 = at least equal.

    Returns:
        Lists of indices into can_select. min_select and max_select count the
        selected cards only, not the must_select cards.
    """
    must_values = [card_sum_values(card) for card in must_select]
    can_values = [card_sum_values(card) for card in can_select]
    count = min(len(can_values), MAX_ENUMERATED_CARDS)

    if mode == 0:
        sizes = range(max(0, min_select), min(max_select, count) + 1)
        is_valid = is_valid_exact_sum
    else:
        sizes = range(0, count + 1)
        is_valid = is_valid_at_least_sum

    valid: list[list[int]] = []
    for size in sizes:
        for indices in combinations(range(count), size):
            values = must_values + [can_values[i] for i in indices]
            if is_valid(values, target_sum):
                valid.append(list(indices))
    return valid


def find_sum_combinations_flexible(
    must_select: list[dict],
    can_select: list[dict],
    target_sum: int,
    min_select: int = 1,
    max_select: int = 5,
    exact: bool = True,
) -> list[list[int]]:
    """find_valid_sum_combinations with the mode given as a boolean."""
    return find_valid_sum_combinations(
        must_select, can_select, target_sum,
        min_select=min_select, max_select=max_select, mode=0 if exact else 1,
    )


__all__ = [
    'card_sum_values',
    'is_valid_exact_sum',
    'is_valid_at_least_sum',
    'find_valid_sum_combinations',
    'find_sum_combinations_flexible',
]
