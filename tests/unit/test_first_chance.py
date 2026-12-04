"""Unit tests for the first-chance opponent's rule (no engine needed)."""

import json

import pytest

from ygo_combo.engine.bindings import LOCATION_GRAVE, LOCATION_HAND, LOCATION_MZONE
from ygo_combo.search import first_chance
from ygo_combo.search.first_chance import EFFECT, FIELD_SPELL, MONSTER, OFFERED, FirstChance, Use
from ygo_combo.search.policy_search import ANSWERED, Interruption, Line

ASH, VEILER, DROLL, MEISTER = 1, 2, 3, 4
APPRENTICE, GAZELLE, FUSION = 10, 11, 12
RULE = FirstChance([Use(ASH, EFFECT), Use(DROLL, OFFERED), Use(MEISTER, EFFECT), Use(VEILER, MONSTER)])


def offer(index, window, card, code=GAZELLE, chained=True, by=0, location=LOCATION_MZONE):
    return Interruption(index, step=window * 2, code=code, card=card, window=window,
                        chained=chained, by=by, location=location)


def line(offers, used=()):
    return Line(steps=[], reason="PASS", offers=list(offers), interruptions=list(used))


class TestGoodChance:
    def test_a_card_used_whenever_offered_needs_nothing_more(self):
        assert RULE.good(offer(0, 0, DROLL, chained=False, by=-1, location=0))

    def test_a_negating_card_needs_an_effect_of_ours_on_the_chain(self):
        assert RULE.good(offer(0, 0, ASH, location=LOCATION_HAND))
        assert not RULE.good(offer(0, 0, ASH, chained=False, by=-1))
        assert not RULE.good(offer(0, 0, ASH, by=1))

    def test_a_card_that_targets_a_monster_waits_for_one_to_activate_on_the_field(self):
        assert RULE.good(offer(0, 0, VEILER))
        assert not RULE.good(offer(0, 0, VEILER, location=LOCATION_HAND))
        assert not RULE.good(offer(0, 0, VEILER, location=LOCATION_GRAVE))
        assert not RULE.good(offer(0, 0, VEILER, chained=False, by=-1, location=0))

    def test_a_card_kept_for_a_field_spell_passes_everything_else(self, monkeypatch):
        monkeypatch.setattr(first_chance, "is_field_spell", lambda code: code == FUSION)
        rule = FirstChance([Use(ASH, FIELD_SPELL)])
        assert not rule.good(offer(0, 0, ASH, code=GAZELLE))
        assert rule.good(offer(1, 1, ASH, code=FUSION, location=8))
        assert not rule.good(offer(1, 1, ASH, code=FUSION, by=1))
        assert rule.choice(offer(1, 1, ASH, code=FUSION)) == 0

    def test_with_no_card_database_nothing_is_a_field_spell(self):
        first_chance.is_field_spell.cache_clear()
        if first_chance.get_card_db() is None:
            assert not first_chance.is_field_spell(GAZELLE)
        first_chance.is_field_spell.cache_clear()

    def test_a_card_of_ours_can_be_let_through(self):
        rule = FirstChance([Use(ASH, EFFECT, frozenset({APPRENTICE}))])
        assert not rule.good(offer(0, 0, ASH, code=APPRENTICE))
        assert rule.good(offer(1, 1, ASH, code=GAZELLE))

    def test_a_card_with_no_rule_is_never_used(self):
        assert not RULE.good(offer(0, 0, 99))

    def test_only_a_card_that_waits_for_a_monster_targets_it(self):
        assert RULE.choice(offer(0, 0, VEILER)) == ANSWERED
        assert RULE.choice(offer(0, 0, ASH)) == 0


class TestFirst:
    def test_the_earliest_good_chance_is_taken(self):
        played = line([offer(0, 0, VEILER, chained=False, by=-1), offer(1, 1, VEILER), offer(2, 2, VEILER)])
        assert RULE.first(played, [VEILER]).index == 1

    def test_two_cards_at_the_same_activation_go_in_the_rules_order(self):
        played = line([offer(0, 3, VEILER), offer(1, 3, ASH)])
        assert RULE.first(played, [VEILER, ASH]).card == ASH
        assert RULE.first(played, [VEILER]).card == VEILER

    def test_the_second_card_waits_for_a_later_activation(self):
        ash = offer(1, 3, ASH)
        played = line([offer(0, 3, VEILER), ash, offer(2, 4, VEILER, chained=False, by=-1), offer(3, 5, VEILER)],
                      used=[ash])
        assert RULE.first(played, [VEILER, ASH]).index == 3

    def test_a_card_not_held_is_not_used(self):
        assert RULE.first(line([offer(0, 0, ASH)]), [VEILER]) is None

    def test_each_copy_is_used_once(self):
        first, second = offer(0, 0, MEISTER, location=LOCATION_GRAVE), offer(1, 1, MEISTER, location=LOCATION_GRAVE)
        third = offer(2, 2, MEISTER, location=LOCATION_GRAVE)
        assert RULE.first(line([first, second, third], used=[first]), [MEISTER, MEISTER]).index == 1
        assert RULE.first(line([first, second, third], used=[first, second]), [MEISTER, MEISTER]) is None
        assert RULE.first(line([first, second, third], used=[first]), [MEISTER]) is None

    def test_an_offer_can_be_passed_over(self):
        played = line([offer(0, 0, ASH), offer(1, 1, ASH)])
        assert RULE.first(played, [ASH], skip={(0, ASH)}).index == 1

    def test_no_good_chance_is_no_hand_trap(self):
        assert RULE.first(line([offer(0, 0, ASH, chained=False, by=-1)]), [ASH]) is None


class TestFile:
    def test_cards_are_read_in_order_with_what_they_let_through(self, tmp_path):
        path = tmp_path / "rule.json"
        path.write_text(json.dumps({"cards": [
            {"name": "Veiler", "when": "monster"},
            {"name": "Ash", "when": "effect", "let_through": ["Apprentice"]}]}))
        codes = {"Veiler": VEILER, "Ash": ASH, "Apprentice": APPRENTICE}

        rule = FirstChance.from_file(path, codes.__getitem__)

        assert rule.order == {VEILER: 0, ASH: 1}
        assert rule.uses[ASH].let_through == {APPRENTICE}

    def test_an_unknown_when_is_refused(self):
        with pytest.raises(ValueError):
            Use(ASH, "sometimes")

    def test_a_card_listed_twice_is_refused(self):
        with pytest.raises(ValueError):
            FirstChance([Use(ASH), Use(ASH)])

    def test_the_projects_file_names_every_hand_trap_scored(self):
        from pathlib import Path
        rows = json.loads((Path(__file__).resolve().parents[2] / "config" / "hand_trap_first_chance.json")
                          .read_text())["cards"]
        assert {row["when"] for row in rows} <= {OFFERED, EFFECT, MONSTER, FIELD_SPELL}
        assert len({row["name"] for row in rows}) == len(rows) == 8
        names = [row["name"] for row in rows]
        assert names.index("Effect Veiler") < names.index("Ash Blossom & Joyous Spring")     # Zach, 2026-12-03
        assert names.index("Infinite Impermanence") < names.index("Ash Blossom & Joyous Spring")
