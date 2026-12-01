"""Unit tests for choosing the board-scoring config per deck.

Scoring reads config/evaluation_config.json by default. A different deck needs
its own boss monsters and interaction pieces, selected with the
YGO_EVALUATION_CONFIG environment variable (set by --evaluation on the scripts).
"""

import json

import pytest

from ygo_combo.engine import state
from ygo_combo.engine.state import BoardSignature, evaluate_board_quality

BOSS, INTERACTION, GY_PIECE, OTHER = 111, 222, 333, 444


def signature(monsters=(), graveyard=(), spells=()):
    return BoardSignature(
        monsters=frozenset(monsters), spells=frozenset(spells), graveyard=frozenset(graveyard),
        hand=frozenset(), banished=frozenset(), extra_deck=frozenset(), equips=frozenset(),
    )


def write_config(path, **overrides):
    config = {
        "tier_thresholds": {"S": 100, "A": 70, "B": 40, "C": 20},
        "score_weights": {"boss_monster": 50, "interaction_piece": 30, "monster_on_field": 5},
        "boss_monsters": [BOSS],
        "interaction_pieces": [INTERACTION],
    }
    config.update(overrides)
    path.write_text(json.dumps(config))
    return path


@pytest.fixture(autouse=True)
def restore_default_config():
    """Leave the default scoring config in place for other tests."""
    yield
    state.use_evaluation_config(None)


class TestEvaluationConfigSelection:
    """Test which scoring config is loaded."""

    def test_default_config_is_the_repository_file(self):
        state.use_evaluation_config(None)

        assert state.get_boss_monsters()  # config/evaluation_config.json lists some

    def test_use_evaluation_config_switches_file(self, tmp_path):
        state.use_evaluation_config(write_config(tmp_path / "deck_evaluation.json"))

        assert state.get_boss_monsters() == {BOSS}
        assert state.get_interaction_pieces() == {INTERACTION}

    def test_environment_variable_selects_file(self, tmp_path, monkeypatch):
        """Worker processes inherit the environment, so the variable is enough."""
        path = write_config(tmp_path / "deck_evaluation.json")
        state.use_evaluation_config(None)

        monkeypatch.setenv(state.EVALUATION_CONFIG_ENV, str(path))

        assert state.get_boss_monsters() == {BOSS}

    def test_use_evaluation_config_sets_environment_variable(self, tmp_path, monkeypatch):
        import os
        path = write_config(tmp_path / "deck_evaluation.json")

        state.use_evaluation_config(path)

        assert os.environ[state.EVALUATION_CONFIG_ENV] == str(path)

    def test_missing_file_raises(self, tmp_path):
        state.use_evaluation_config(tmp_path / "nope.json")

        with pytest.raises(FileNotFoundError):
            state.get_boss_monsters()


class TestScoringWithDeckConfig:
    """Test scores computed from a deck's own config."""

    def test_boss_and_interaction_pieces_score(self, tmp_path):
        state.use_evaluation_config(write_config(tmp_path / "e.json"))

        result = evaluate_board_quality(signature(monsters=[BOSS, INTERACTION, OTHER]))

        assert result["score"] == 50 + 30 + 3 * 5
        assert result["has_boss"] and result["has_interaction"]

    def test_interaction_piece_in_spell_trap_zone_scores(self, tmp_path):
        state.use_evaluation_config(write_config(tmp_path / "e.json"))

        result = evaluate_board_quality(signature(monsters=[OTHER], spells=[INTERACTION]))

        assert result["score"] == 30 + 1 * 5
        assert result["has_interaction"]

    def test_boss_in_spell_trap_zone_does_not_score(self, tmp_path):
        state.use_evaluation_config(write_config(tmp_path / "e.json"))

        result = evaluate_board_quality(signature(spells=[BOSS]))

        assert result["score"] == 0
        assert not result["has_boss"]

    def test_empty_lists_score_only_monster_count(self, tmp_path):
        path = write_config(tmp_path / "e.json", boss_monsters=[], interaction_pieces=[])
        state.use_evaluation_config(path)

        result = evaluate_board_quality(signature(monsters=[BOSS, OTHER]))

        assert result["score"] == 2 * 5
        assert not result["has_boss"]

    def test_generic_graveyard_targets(self, tmp_path):
        path = write_config(
            tmp_path / "e.json",
            gy_targets=[GY_PIECE],
            score_weights={"monster_on_field": 5, "gy_target": 10},
        )
        state.use_evaluation_config(path)

        result = evaluate_board_quality(signature(graveyard=[GY_PIECE, OTHER]))

        assert result["score"] == 10

    def test_legacy_graveyard_keys_still_work(self, tmp_path):
        path = write_config(
            tmp_path / "e.json",
            fiendsmith_gy_targets=[GY_PIECE],
            score_weights={"monster_on_field": 5, "fiendsmith_in_gy": 10},
        )
        state.use_evaluation_config(path)

        result = evaluate_board_quality(signature(graveyard=[GY_PIECE]))

        assert result["score"] == 10


class TestInteractionRequirements:
    """An interaction piece that needs other cards scores only when they are there."""

    NEEDED_SPELL, NEEDED_MONSTER, OTHER_NEEDED_MONSTER = 7001, 7002, 7003

    def config(self, tmp_path):
        return write_config(tmp_path / "e.json", interaction_requires={str(INTERACTION): [
            {"zone": "spells", "any_of": [self.NEEDED_SPELL]},
            {"zone": "monsters", "any_of": [self.NEEDED_MONSTER, self.OTHER_NEEDED_MONSTER]},
        ]})

    def test_scores_when_every_requirement_is_met(self, tmp_path):
        state.use_evaluation_config(self.config(tmp_path))

        result = evaluate_board_quality(signature(
            monsters=[self.OTHER_NEEDED_MONSTER], spells=[INTERACTION, self.NEEDED_SPELL]))

        assert result["has_interaction"]
        assert result["score"] == 30 + 5

    def test_does_not_score_when_one_requirement_is_missing(self, tmp_path):
        state.use_evaluation_config(self.config(tmp_path))

        result = evaluate_board_quality(signature(spells=[INTERACTION, self.NEEDED_SPELL]))

        assert not result["has_interaction"]
        assert result["score"] == 0

    def test_a_piece_without_requirements_scores_as_before(self, tmp_path):
        state.use_evaluation_config(write_config(tmp_path / "e.json"))

        assert evaluate_board_quality(signature(spells=[INTERACTION]))["has_interaction"]
