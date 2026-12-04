"""When an opponent who cannot see our hand uses a hand trap: at the first good chance.

Zach, 2026-12-03: "hands are supposed to be at first good chance they see". The other
opponent this project has (PolicySearch.worst_interruption) sees our hand and the line
we will take, and holds each card for the point that leaves us worst off.

What a good chance is, card by card, is in a file (config/hand_trap_first_chance.json):

- "offered": the first time the engine lets the card be used at all (Droll & Lock Bird
  after a search, Nibiru after the fifth summon).
- "effect": the first time it is offered in answer to an effect of ours, which is the
  only time the engine offers a card that negates or destroys what was activated (Ash
  Blossom, Ghost Ogre, Skull Meister).
- "monster": the first time it is offered in answer to the effect of a monster of ours
  that activated on the field, and it targets that monster (Effect Veiler, Infinite
  Impermanence). The engine offers these whenever we have a monster to target; the
  opponent waits for one to do something.
- "field spell": the first time it is offered in answer to the effect of a Field Spell
  of ours (Ghost Ogre, which the opponent keeps for Toon World).

Zach, 2026-12-03, on the first proposal: "Typically people imperm or veiler the first
monster effect and wait on the ash, and they typically wait to ghost ogre until there
is a field spell, although sometimes they'll also ghost ogre teh first thing they see
but ther rest of that looks good".

"let_through" names cards of ours the opponent does not spend the hand trap on. The
order of the file decides which card is used when two have a good chance at the same
activation: one card answers one activation, and the other waits for its next chance.

No engine is needed here: the rule reads the offers a played line recorded.
"""

import json
from collections.abc import Callable, Collection, Sequence
from dataclasses import dataclass
from functools import cache
from pathlib import Path

from ..engine.bindings import LOCATION_MZONE, TYPE_FIELD, TYPE_SPELL
from ..engine.interface import get_card_db
from .policy_search import ANSWERED, Interruption, Line

OFFERED, EFFECT, MONSTER, FIELD_SPELL = "offered", "effect", "monster", "field spell"
WHEN = (OFFERED, EFFECT, MONSTER, FIELD_SPELL)
US = 0


@cache
def is_field_spell(code: int) -> bool:
    """Whether the card is a Field Spell, read from cards.cdb (False with no database open)."""
    db = get_card_db()
    row = db.execute("SELECT type FROM datas WHERE id = ?", (code,)).fetchone() if db is not None else None
    card_type = (row["type"] or 0) if row else 0
    return bool(card_type & TYPE_SPELL and card_type & TYPE_FIELD)


@dataclass(frozen=True)
class Use:
    """How the opponent uses one hand trap."""
    card: int
    when: str = EFFECT
    let_through: frozenset[int] = frozenset()

    def __post_init__(self) -> None:
        if self.when not in WHEN:
            raise ValueError(f"when must be one of {WHEN}, not {self.when!r}")

    @property
    def targets_answered(self) -> bool:
        """The card picks a target, and it is the monster whose effect it answers."""
        return self.when == MONSTER

    def good(self, offer: Interruption) -> bool:
        """Whether the opponent uses the card at this offer."""
        if offer.card != self.card:
            return False
        if self.when == OFFERED:
            return True
        if not offer.chained or offer.by != US or offer.code in self.let_through:
            return False
        if self.when == FIELD_SPELL:
            return is_field_spell(offer.code)
        return self.when == EFFECT or offer.location == LOCATION_MZONE


class FirstChance:
    """The opponent's rule for every hand trap they may hold.

    Args:
        uses: One Use per hand trap, in the order that decides which is used when two
            have a good chance at the same activation.
    """

    def __init__(self, uses: Sequence[Use]):
        self.uses: dict[int, Use] = {}
        for use in uses:
            if use.card in self.uses:
                raise ValueError(f"Two rules for card {use.card}")
            self.uses[use.card] = use
        self.order: dict[int, int] = {use.card: rank for rank, use in enumerate(uses)}

    @classmethod
    def from_file(cls, path: Path, resolve: Callable[[str], int]) -> "FirstChance":
        """Read the rule from its JSON file.

        Args:
            path: The file (see config/hand_trap_first_chance.json).
            resolve: Passcode for a card name.

        Raises:
            ValueError: A card is listed twice or its "when" is not known.
        """
        rows = json.loads(Path(path).read_text())["cards"]
        return cls([Use(resolve(row["name"]), row["when"],
                        frozenset(resolve(name) for name in row.get("let_through", [])))
                    for row in rows])

    def good(self, offer: Interruption) -> bool:
        """Whether the opponent uses the card offered. A card with no rule is never used."""
        use = self.uses.get(offer.card)
        return use is not None and use.good(offer)

    def choice(self, offer: Interruption) -> int:
        """The option the opponent takes if the card asks for a target (a plan's second number)."""
        return ANSWERED if self.uses[offer.card].targets_answered else 0

    def left(self, line: Line, held: Sequence[int]) -> list[int]:
        """The cards of `held` the opponent has not used in this line, one per copy."""
        left = list(held)
        for used in line.interruptions:
            if used.card in left:
                left.remove(used.card)
        return left

    def first(self, line: Line, held: Sequence[int],
              skip: Collection[tuple[int, int]] = ()) -> Interruption | None:
        """The next hand trap the opponent uses on this line, or None if they use no more.

        Args:
            line: The line the player is following, with the hand traps already used.
            held: Passcodes of the hand traps the opponent started with, one per copy.
            skip: (window, card) offers to pass over (they turned out not to be usable).

        Returns:
            The earliest offer after the last hand trap used that is a good chance for a
            card still held; between two at the same activation, the card listed first.
        """
        last = max((used.window for used in line.interruptions), default=-1)
        left = self.left(line, held)
        chances = [offer for offer in line.offers
                   if offer.window > last and offer.card in left
                   and (offer.window, offer.card) not in skip and self.good(offer)]
        return min(chances, key=lambda offer: (offer.window, self.order[offer.card]), default=None)


__all__ = ["EFFECT", "FIELD_SPELL", "MONSTER", "OFFERED", "FirstChance", "Use", "is_field_spell"]
