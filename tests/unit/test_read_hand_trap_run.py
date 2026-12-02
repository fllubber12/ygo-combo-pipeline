"""The reader of score_hand_traps.py result files: what "blind", "aware" and "board alone" mean."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))

import read_hand_trap_run as reader

ASH, OGRE = "Ash Blossom & Joyous Spring", "Ghost Ogre & Snow Rabbit"


def line(score: float, kept: int) -> dict:
    return {"board_score": score, "non_engine_in_hand": kept, "each_seed": [score]}


def record() -> dict:
    """A hand with two lines: "a" is the better one unhit, "b" stands up to the Ash better."""
    return {
        "hand": ["Funny Dark Rabbit", ASH, ASH, OGRE],
        "best_line": "a",
        "lines": {"a": line(300, 3), "b": line(250, 3)},
        "cards": {
            ASH: {"against": {"a": {"board_score": 80, "non_engine_in_hand": 3, "before": 300},
                              "b": {"board_score": 150, "non_engine_in_hand": 2, "before": 250}}},
            # Never offered on either line: both stand as they were
            OGRE: {"against": {"a": {"offers": 0, "before": 300}, "b": {"offers": 0, "before": 250}}},
        },
        "pairs": {},
        "seconds": {"lines": 1.0},
    }


def test_blind_is_the_best_line_hit_and_aware_the_best_line_once_hit():
    hand = record()
    assert reader.after(hand, hand["cards"][ASH], "blind", 25) == (80, 5)
    assert reader.after(hand, hand["cards"][ASH], "aware", 25) == (150, 100)


def test_a_card_never_offered_leaves_the_line_as_it_was():
    hand = record()
    assert reader.after(hand, hand["cards"][OGRE], "blind", 25) == (300, 225)
    assert reader.after(hand, hand["cards"][OGRE], "aware", 25) == (300, 225)


def test_board_alone_takes_out_the_kept_cards_at_the_weight_given():
    hand = record()
    assert reader.unhit(hand, 25) == (300, 225)
    assert reader.unhit(hand, 0) == (300, 300)


def test_a_best_line_that_played_the_same_as_another_is_found_by_its_score():
    hand = record()
    hand["best_line"] = "c"
    hand["lines"]["c"] = line(300, 3)       # played the same as "a", so only "a" was hit
    assert reader.after(hand, hand["cards"][ASH], "blind", 25) == (80, 5)


def test_hand_and_column_names():
    assert reader.hand_name(record()["hand"]) == "Rabbit [AAO]"
    assert reader.label(f"{ASH} + {OGRE}") == "Ash+Ogre"
    assert reader.engine(record()["hand"]) == ["Funny Dark Rabbit"]
