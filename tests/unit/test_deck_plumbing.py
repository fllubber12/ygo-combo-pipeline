"""Unit tests for how decks and hands flow from the pipeline into enumeration.

These run without the engine. They pin four behaviours:
- sampled hands come from the main deck only
- the sampled hands are the hands that get enumerated
- the deck given to the pipeline is the deck used in the duel
- an explicit deck is modelled faithfully (real copies, minus the starting hand)
"""

import sys
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

sys.path.insert(0, str(Path(__file__).parents[2] / "src"))
sys.path.insert(0, str(Path(__file__).parents[2] / "scripts"))


# =============================================================================
# remove_hand_from_deck
# =============================================================================

class TestRemoveHandFromDeck:
    """Test removing the starting hand's copies from a decklist."""

    def test_removes_one_copy_per_hand_card(self):
        from src.ygo_combo.engine.duel_factory import remove_hand_from_deck

        deck = [1, 1, 1, 2, 2, 3]

        assert remove_hand_from_deck(deck, [1, 2]) == [1, 1, 2, 3]

    def test_removes_multiple_copies(self):
        from src.ygo_combo.engine.duel_factory import remove_hand_from_deck

        assert remove_hand_from_deck([1, 1, 1, 2], [1, 1, 1]) == [2]

    def test_ignores_hand_cards_not_in_deck(self):
        from src.ygo_combo.engine.duel_factory import remove_hand_from_deck

        assert remove_hand_from_deck([1, 2], [9, 9]) == [1, 2]

    def test_does_not_remove_more_copies_than_exist(self):
        from src.ygo_combo.engine.duel_factory import remove_hand_from_deck

        assert remove_hand_from_deck([1, 2], [1, 1]) == [2]

    def test_does_not_mutate_inputs(self):
        from src.ygo_combo.engine.duel_factory import remove_hand_from_deck

        deck, hand = [1, 1, 2], [1]
        remove_hand_from_deck(deck, hand)

        assert deck == [1, 1, 2]
        assert hand == [1]


# =============================================================================
# enumerate_from_hand
# =============================================================================

def _run_enumerate_from_hand(**kwargs):
    """Call enumerate_from_hand with the engine mocked; return the engine constructor mock."""
    from src.ygo_combo.combo_enumeration import enumerate_from_hand

    module = "src.ygo_combo.combo_enumeration"
    engine_cls = MagicMock()
    engine_cls.return_value.enumerate_from_hand.return_value = []
    engine_cls.return_value.paths_explored = 0
    engine_cls.return_value.max_depth_seen = 0
    legacy_library = {"cards": {
        "7": {"is_extra_deck": False, "count": 3},
        "8": {"is_extra_deck": True, "count": 1},
    }}
    with patch(f"{module}.init_card_database"), \
            patch(f"{module}.load_library"), \
            patch(f"{module}.set_lib"), \
            patch(f"{module}.load_locked_library", return_value=legacy_library), \
            patch(f"{module}.EnumerationEngine", engine_cls):
        enumerate_from_hand(**kwargs)
    return engine_cls


class TestEnumerateFromHandDeck:
    """Test which deck enumerate_from_hand builds the duel from."""

    def test_explicit_deck_is_used(self):
        engine_cls = _run_enumerate_from_hand(
            hand=(1, 2, 3, 4, 5), deck=[10, 11, 12], extra_deck=[20, 21],
        )

        kwargs = engine_cls.call_args.kwargs
        assert kwargs["main_deck"] == [10, 11, 12]
        assert kwargs["extra_deck"] == [20, 21]

    def test_explicit_deck_has_hand_removed(self):
        engine_cls = _run_enumerate_from_hand(
            hand=(1, 1, 2, 3, 4), deck=[1, 1, 1, 2, 5, 6], extra_deck=[],
        )

        assert engine_cls.call_args.kwargs["main_deck"] == [1, 5, 6]

    def test_explicit_deck_is_not_padded(self):
        engine_cls = _run_enumerate_from_hand(
            hand=(1, 2, 3, 4, 5), deck=[10, 11, 12], extra_deck=[],
        )

        assert engine_cls.call_args.kwargs["pad_main_deck"] is False

    def test_explicit_deck_without_extra_deck_means_no_extra_deck(self):
        engine_cls = _run_enumerate_from_hand(hand=(1, 2, 3, 4, 5), deck=[10, 11, 12])

        assert engine_cls.call_args.kwargs["extra_deck"] == []

    def test_no_deck_falls_back_to_locked_library(self):
        """Without a deck the locked library is used: one copy per card, padded."""
        engine_cls = _run_enumerate_from_hand(hand=(1, 2, 3, 4, 5))

        kwargs = engine_cls.call_args.kwargs
        assert kwargs["main_deck"] == [7]
        assert kwargs["extra_deck"] == [8]
        assert kwargs["pad_main_deck"] is True


# =============================================================================
# Parallel workers
# =============================================================================

class TestWorkerDeck:
    """Test that workers enumerate with the configured main and extra deck."""

    def test_worker_init_stores_extra_deck(self):
        from src.ygo_combo.search import parallel

        parallel._worker_init([1, 2, 3], 10, 10, [50, 51])

        assert parallel._worker_deck == [1, 2, 3]
        assert parallel._worker_extra_deck == [50, 51]

    def test_worker_init_extra_deck_defaults_to_none(self):
        from src.ygo_combo.search import parallel

        parallel._worker_init([1, 2, 3], 10, 10)

        assert parallel._worker_extra_deck is None

    def test_enumerate_hand_passes_both_decks(self):
        from src.ygo_combo.search import parallel

        parallel._worker_init([1, 2, 3], 10, 10, [50, 51])
        fake = MagicMock(return_value={})
        with patch.object(parallel, "_init_worker_engine"), \
                patch("src.ygo_combo.combo_enumeration.enumerate_from_hand", fake):
            parallel._enumerate_hand((1, 2, 3, 4, 5))

        assert fake.call_args.kwargs["deck"] == [1, 2, 3]
        assert fake.call_args.kwargs["extra_deck"] == [50, 51]

    def test_config_accepts_extra_deck(self):
        from src.ygo_combo.search.parallel import ParallelConfig

        config = ParallelConfig(deck=list(range(40)), extra_deck=[50, 51], num_workers=1)

        assert config.extra_deck == [50, 51]
        assert config.total_hands() == 658008  # C(40, 5): the extra deck is never dealt

    def test_config_hash_changes_with_extra_deck(self):
        from src.ygo_combo.search.parallel import ParallelConfig, _config_hash

        base = ParallelConfig(deck=[1, 2, 3, 4, 5], num_workers=1)
        with_extra = ParallelConfig(deck=[1, 2, 3, 4, 5], extra_deck=[50], num_workers=1)
        other_extra = ParallelConfig(deck=[1, 2, 3, 4, 5], extra_deck=[51], num_workers=1)

        assert _config_hash(base) != _config_hash(with_extra)
        assert _config_hash(with_extra) != _config_hash(other_extra)


# =============================================================================
# run_pipeline
# =============================================================================

MAIN_DECK = list(range(1, 21))        # 20 distinct main deck cards
EXTRA_DECK = [901, 902, 903]


@pytest.fixture
def captured_configs():
    """Run the pipeline with enumeration mocked; yield the ParallelConfigs it built."""
    import run_pipeline as rp

    configs = []

    def fake_parallel_enumerate(config):
        configs.append(config)
        result = MagicMock()
        result.total_hands = len(config.fixed_hands or [])
        result.total_terminals = 0
        result.total_paths = 0
        result.duration_seconds = 1.0
        result.best_hand = None
        result.best_score = 0.0
        return result

    with patch.object(rp, "load_deck", return_value=(list(MAIN_DECK), list(EXTRA_DECK))), \
            patch.object(rp, "parallel_enumerate", side_effect=fake_parallel_enumerate):
        yield rp, configs


class TestPipelineDeck:
    """Test the deck and hands the pipeline hands to enumeration."""

    def test_sampled_hands_contain_no_extra_deck_cards(self, captured_configs):
        rp, configs = captured_configs

        rp.run_pipeline(rp.PipelineConfig(total_samples=30, sample_seed=7, num_workers=1))

        hands = configs[0].fixed_hands
        assert hands
        assert all(card in MAIN_DECK for hand in hands for card in hand)

    def test_enumerates_exactly_the_sampled_hands(self, captured_configs):
        rp, configs = captured_configs
        sampled = []
        real_run_sampling = rp.run_sampling

        def spy(*args, **kwargs):
            result = real_run_sampling(*args, **kwargs)
            sampled.extend(result.hands)
            return result

        with patch.object(rp, "run_sampling", side_effect=spy):
            rp.run_pipeline(rp.PipelineConfig(total_samples=30, sample_seed=7, num_workers=1))

        assert [tuple(h) for h in configs[0].fixed_hands] == [tuple(h) for h in sampled]

    def test_enumeration_gets_main_and_extra_deck_separately(self, captured_configs):
        rp, configs = captured_configs

        rp.run_pipeline(rp.PipelineConfig(total_samples=10, sample_seed=7, num_workers=1))

        assert configs[0].deck == MAIN_DECK
        assert configs[0].extra_deck == EXTRA_DECK

    def test_fixed_hand_gets_main_and_extra_deck_separately(self, captured_configs):
        rp, configs = captured_configs

        rp.run_fixed_hand(
            [1, 2, 3, 4, 5], ["a", "b", "c", "d", "e"], list(MAIN_DECK), list(EXTRA_DECK),
            rp.PipelineConfig(num_workers=1),
        )

        assert configs[0].deck == MAIN_DECK
        assert configs[0].extra_deck == EXTRA_DECK
        assert [tuple(h) for h in configs[0].fixed_hands] == [(1, 2, 3, 4, 5)]
