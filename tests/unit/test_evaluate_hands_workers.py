"""Unit tests for how scripts/evaluate_hands.py runs hands in several processes.

A long run must not be lost to one hand: a process that dies or hangs costs the
hand it was on and nothing else. The engine is replaced here by a loop that
misbehaves on chosen hands.
"""

import os
import time

import evaluate_hands

DIES_ON = 3
HANGS_ON = 5


def misbehaving_loop(conn, setup):
    """Answers each task with this process's id; dies on one hand and hangs on another."""
    while True:
        try:
            task = conn.recv()
        except EOFError:
            return
        if task is None:
            return
        number = task[0]
        if number == DIES_ON and "die" in setup:
            os._exit(7)
        if number == HANGS_ON and "hang" in setup:
            time.sleep(600)
        conn.send((number, {"pid": os.getpid()}))


def run(numbers, workers, setup=(), timeout=None, recycle=0):
    tasks = [(number, [], None, 0) for number in numbers]
    finished = list(evaluate_hands.score_in_processes(
        tasks, workers, tuple(setup), timeout, recycle, loop=misbehaving_loop))
    return {number: (record, error) for number, record, error in finished}


def test_every_hand_comes_back_once():
    finished = run(range(1, 9), workers=3)

    assert sorted(finished) == list(range(1, 9))
    assert all(error is None and record["pid"] for record, error in finished.values())


def test_a_process_that_dies_costs_only_the_hand_it_was_on():
    finished = run(range(1, 9), workers=2, setup=["die"])

    assert sorted(finished) == list(range(1, 9))
    record, error = finished[DIES_ON]
    assert record is None
    assert "died (exit code 7)" in error
    assert all(error is None for number, (_, error) in finished.items() if number != DIES_ON)


def test_a_process_that_hangs_is_given_up_on_and_replaced():
    finished = run(range(1, 8), workers=2, setup=["hang"], timeout=2)

    assert sorted(finished) == list(range(1, 8))
    assert finished[HANGS_ON] == (None, "no result after 2 s")
    assert all(error is None for number, (_, error) in finished.items() if number != HANGS_ON)


def test_a_process_is_replaced_after_its_share_of_hands():
    finished = run(range(1, 7), workers=1, recycle=2)

    pids = [finished[number][0]["pid"] for number in range(1, 7)]
    assert pids[0] == pids[1] and pids[2] == pids[3] and pids[4] == pids[5]
    assert len(set(pids)) == 3


def test_three_lost_hands_in_a_row_stop_the_lane():
    """Losing every hand is the setup failing, so the rest are left for a later run."""
    tasks = [(DIES_ON, [], None, 0)] * 5
    finished = list(evaluate_hands.score_in_processes(tasks, 1, ("die",), None, 0, loop=misbehaving_loop))

    assert len(finished) == 3
    assert all(record is None and error for _, record, error in finished)
