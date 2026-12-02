"""Engine tests: the learning search plays whole lines of the toon_chimera deck.

Requires the ygopro-core engine, cards.cdb and YGOPRO_SCRIPTS_PATH.
"""

import random
from pathlib import Path

import pytest

try:
    from ygo_combo.engine.paths import get_library_path, verify_scripts_path
    verify_scripts_path()
    ENGINE_AVAILABLE = get_library_path().exists()
except (ImportError, OSError):
    ENGINE_AVAILABLE = False

pytestmark = pytest.mark.skipif(not ENGINE_AVAILABLE, reason="ygopro-core engine not available")

from ygo_combo.engine import state  # noqa: E402
from ygo_combo.engine.duel_factory import load_deck_file, remove_hand_from_deck  # noqa: E402
from ygo_combo.search.policy_search import LinePlayer, Policy, PolicySearch  # noqa: E402

CONFIG = Path(__file__).resolve().parents[2] / "config"
RABBIT, PERFECT_WORLD = 45536531, 7293697
ASH_BLOSSOM, FUWALOS, DROLL, GHOST_OGRE = 14558127, 42141493, 94145021, 59438930
HAND = [RABBIT, ASH_BLOSSOM, FUWALOS, DROLL, GHOST_OGRE]
BLANK_HAND = [ASH_BLOSSOM, ASH_BLOSSOM, GHOST_OGRE, GHOST_OGRE, GHOST_OGRE]


@pytest.fixture(scope="module")
def deck():
    from ygo_combo.engine.interface import init_card_database, load_library, set_lib

    if not (CONFIG / "toon_chimera_deck.json").exists():
        pytest.skip("toon_chimera_deck.json not found")
    if not init_card_database():
        pytest.skip("Could not initialize card database")
    lib = load_library()
    set_lib(lib)
    main_deck, extra_deck = load_deck_file(CONFIG / "toon_chimera_deck.json")
    state.use_evaluation_config(CONFIG / "toon_chimera_evaluation.json")
    yield lib, main_deck, extra_deck
    state.use_evaluation_config(None)


def player_for(deck, hand, hand_trap=None):
    lib, main_deck, extra_deck = deck
    return LinePlayer(lib, remove_hand_from_deck(main_deck, hand), extra_deck, hand, hand_trap)


class TestLinePlayer:
    def test_a_line_ends_on_a_scored_board(self, deck):
        line = player_for(deck, HAND).play(Policy(), random.Random(1))

        assert line.valid
        assert "PASS" in [step.action.action_type for step in line.steps]
        assert line.board_score >= 0
        assert line.cards_out >= 5                        # at least the starting hand

    def test_the_same_seed_plays_the_same_line(self, deck):
        first = player_for(deck, HAND).play(Policy(), random.Random(7))
        second = player_for(deck, HAND).play(Policy(), random.Random(7))

        assert first.descriptions() == second.descriptions()

    def test_forced_steps_are_repeated_exactly(self, deck):
        player = player_for(deck, HAND)
        first = player.play(Policy(), random.Random(3))

        again = player.play(Policy(), random.Random(99), forced=first.steps)

        assert again.descriptions() == first.descriptions()
        assert again.board_score == first.board_score

    def test_waypoints_pull_the_line_towards_a_known_play(self, deck):
        waypoints = ["Normal Summon Funny Dark Rabbit", "Activate Funny Dark Rabbit",
                     "Select Toon World the Perfect World"]
        player = player_for(deck, HAND)

        lines = [player.play(Policy(), random.Random(seed), waypoints=waypoints) for seed in range(10)]

        opened_as_asked = [line for line in lines if line.plays()[:3] == [
            "Normal Summon Funny Dark Rabbit", "Activate Funny Dark Rabbit (field eff0)",
            "Select Toon World the Perfect World"]]
        assert len(opened_as_asked) >= 8


class TestPolicySearch:
    def test_search_finds_interaction_from_one_starter(self, deck):
        search = PolicySearch(player_for(deck, HAND), seed=0)

        best = search.best_line(iterations=(15, 6))

        assert best.valid and not best.is_brick
        assert PERFECT_WORLD in [card.code for card in best.board.player0.spells]

    def test_a_hand_of_hand_traps_is_a_brick(self, deck):
        search = PolicySearch(player_for(deck, BLANK_HAND), seed=0)

        best = search.best_line(iterations=(10, 3))

        assert best.valid and best.is_brick

    def test_what_was_learned_is_kept_for_the_next_search(self, deck):
        search = PolicySearch(player_for(deck, HAND), seed=0)
        search.best_line(iterations=(10, 3))

        assert search.policy.weights


class TestLineMemory:
    """A line player follows lines it has played before without the engine."""

    def lines_of(self, deck, remember, hand_trap=None):
        player = player_for(deck, HAND, hand_trap)
        player.remember = remember
        played = []
        play = player.play

        def recording(*args, **kwargs):
            line = play(*args, **kwargs)
            played.append((line.descriptions(), line.reason, line.board_score,
                           [(offer.index, offer.step, offer.code) for offer in line.offers]))
            return line

        player.play = recording
        search = PolicySearch(player, seed=3)
        best = search.best_line(iterations=(12, 8))
        worst = search.worst_interruption(best, iterations=(6, 3)) if hand_trap else None
        return player, played, best, worst

    def test_a_search_plays_exactly_the_same_lines_with_and_without_it(self, deck):
        _, without, best_without, _ = self.lines_of(deck, remember=False)
        player, with_memory, best_with, _ = self.lines_of(deck, remember=True)

        assert with_memory == without
        assert best_with.descriptions() == best_without.descriptions()
        assert player.remember                              # never had to give it up

    def test_lines_played_before_do_not_start_a_duel(self, deck):
        forgetful, _, _, _ = self.lines_of(deck, remember=False)
        player, _, _, _ = self.lines_of(deck, remember=True)

        assert forgetful.duels_played == forgetful.lines_played == 96
        assert player.lines_played == 96
        assert player.duels_played < 96

    def test_the_same_line_twice_is_the_same_line(self, deck):
        player = player_for(deck, HAND)
        first = player.play(Policy(), random.Random(5))

        again = player.play(Policy(), random.Random(5))

        assert again is first
        assert (player.lines_played, player.duels_played) == (2, 1)

    def test_answers_to_the_hand_trap_are_the_same_with_and_without_it(self, deck):
        _, without, _, worst_without = self.lines_of(deck, remember=False, hand_trap=ASH_BLOSSOM)
        _, with_memory, _, worst_with = self.lines_of(deck, remember=True, hand_trap=ASH_BLOSSOM)

        assert with_memory == without
        assert worst_with.descriptions() == worst_without.descriptions()
        assert worst_with.interrupted.step == worst_without.interrupted.step


class TestOpponentHandTrap:
    def test_the_engine_offers_ash_blossom_against_a_search(self, deck):
        search = PolicySearch(player_for(deck, HAND, hand_trap=ASH_BLOSSOM), seed=0)

        best = search.best_line(iterations=(15, 6))

        assert best.interrupted is None                   # never used unless asked
        assert best.offers and best.offers[0].index == 0

    def test_ash_blossom_at_its_worst_point_costs_board(self, deck):
        search = PolicySearch(player_for(deck, HAND, hand_trap=ASH_BLOSSOM), seed=0)
        best = search.best_line(iterations=(15, 6))

        worst = search.worst_interruption(best, iterations=(8, 3))

        assert worst is not None and worst.interrupted is not None
        assert worst.board_score < best.board_score
        assert ASH_BLOSSOM in [card.code for card in worst.board.player1.graveyard]

    def test_an_offer_with_no_playable_answer_is_scored_as_ending_the_turn_there(self, deck, monkeypatch):
        from ygo_combo.search.policy_search import Line

        search = PolicySearch(player_for(deck, HAND, hand_trap=ASH_BLOSSOM), seed=0)
        best = search.best_line(iterations=(15, 6))
        unplayable = Line(steps=[], reason="RETRY", interrupted=best.offers[0], interruptions=[best.offers[0]])
        monkeypatch.setattr(search, "best_line", lambda *args, **kwargs: unplayable)

        worst = search.worst_interruption(best, iterations=(8, 3))

        assert worst is not None and worst.valid            # not the unplayable line
        assert worst.interrupted is not None
        assert ASH_BLOSSOM in [card.code for card in worst.board.player1.graveyard]


@pytest.fixture(scope="module")
def line(deck):
    """The stored Rabbit line, replayed exactly and then passed."""
    from ygo_combo.search.policy_search import load_steps

    steps = load_steps(CONFIG / "lines" / "toon_chimera_rabbit.actions.json")
    return player_for(deck, HAND).play(Policy(), random.Random(0), forced=steps, then_pass=True)


class TestRabbitLine:
    """Zach's one-card Funny Dark Rabbit line (config/lines/toon_chimera_rabbit.txt).

    The search found it from the waypoints; the actions it found are stored next to
    them and replayed here exactly.
    """

    CHIMERA_KING, SWORDKNIGHT, A_BAO_A_QU = 1769875, 28954097, 4731783
    MIND_SCAN, TOON_TERROR, CHIMERA_FUSION = 34298391, 53094821, 63136489

    def test_the_stored_actions_replay_to_the_end(self, line):
        assert line.valid
        assert "PASS" in [step.action.action_type for step in line.steps]

    def test_it_passes_every_waypoint_of_the_line_as_described(self, line):
        from ygo_combo.search.policy_search import waypoints_reached

        text = (CONFIG / "lines" / "toon_chimera_rabbit.txt").read_text().splitlines()
        waypoints = [row.strip() for row in text if row.strip() and not row.startswith("#")]

        assert waypoints_reached(waypoints, line.descriptions()) == len(waypoints)

    def test_end_board(self, line):
        p0 = line.board.player0
        codes = {zone: [card.code for card in getattr(p0, zone)]
                 for zone in ("monsters", "spells", "hand", "banished")}

        assert {self.CHIMERA_KING, self.SWORDKNIGHT, self.A_BAO_A_QU} <= set(codes["monsters"])
        assert {self.MIND_SCAN, self.TOON_TERROR, PERFECT_WORLD} <= set(codes["spells"])
        assert self.CHIMERA_FUSION in codes["hand"]            # recovered from the GY
        assert {ASH_BLOSSOM, DROLL} <= set(codes["hand"])      # hand traps not used up
        assert self.A_BAO_A_QU not in codes["banished"]        # back from its own effect
        assert line.evaluation["non_engine_in_hand"] == 2

    def test_the_board_is_not_a_brick(self, line):
        assert not line.is_brick
        assert line.evaluation["tier"] == "S"


SWORDKNIGHT_HAND = [28954097, ASH_BLOSSOM, ASH_BLOSSOM, GHOST_OGRE, 97268402]


@pytest.fixture(scope="module")
def played(deck):
    """The stored Swordknight line, replayed exactly and then passed."""
    from ygo_combo.search.policy_search import load_steps

    steps = load_steps(CONFIG / "lines" / "toon_chimera_swordknight.actions.json")
    return player_for(deck, SWORDKNIGHT_HAND).play(Policy(), random.Random(0), forced=steps,
                                                   then_pass=True)


class TestSwordknightLine:
    """Zach's one-card Mirror Swordknight line (config/lines/toon_chimera_swordknight.txt),
    found by the search from its waypoints and replayed here exactly."""

    BERFOMET_KING, SWORDKNIGHT, EVIL_BOX = 69601012, 28954097, 8915275
    MIND_SCAN, TOON_TERROR = 34298391, 53094821

    def test_it_passes_every_waypoint_of_the_line_as_described(self, played):
        from ygo_combo.search.policy_search import waypoints_reached

        text = (CONFIG / "lines" / "toon_chimera_swordknight.txt").read_text().splitlines()
        waypoints = [row.strip() for row in text if row.strip() and not row.startswith("#")]

        assert played.valid
        assert waypoints_reached(waypoints, played.descriptions()) == len(waypoints)

    def test_end_board(self, played):
        p0 = played.board.player0
        monsters = {card.code for card in p0.monsters}
        spells = {card.code for card in p0.spells}

        assert {self.BERFOMET_KING, self.SWORDKNIGHT, RABBIT, self.EVIL_BOX} <= monsters
        assert {self.MIND_SCAN, self.TOON_TERROR, PERFECT_WORLD} <= spells
        assert played.evaluation["non_engine_in_hand"] == 4    # no hand trap was spent

    def test_toon_terror_and_swordknight_count_because_their_conditions_are_met(self, played):
        assert not played.is_brick
        assert "Interaction pieces: 4" in played.evaluation["details"]
