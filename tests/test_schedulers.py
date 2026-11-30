"""Unit tests (owner: Member 1). Run from project root:  python -m pytest -q
Every expected number must be HAND-CALCULATED, not copied from program output.
These tests FAIL until the algorithms are implemented -- that is the to-do list.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pytest
from data_contract import Survivor, IDLE
from datasets import SAMPLES
from schedulers_nonpreemptive import fcfs, sjf
from schedulers_preemptive import srtf, priority_preemptive
from metrics import compute_metrics, run_all


def blocks(result):
    return [(b.pid, b.start, b.end) for b in result.timeline]


# ---- Proposal worked example (WAVE_1): numbers come from Proposal_T8.pdf ----

def test_proposal_fcfs():
    s = SAMPLES["WAVE_1"]
    r = fcfs(s)
    assert blocks(r) == [("S1", 0, 5), ("S2", 5, 8), ("S3", 8, 15), ("S4", 15, 17)]
    m = compute_metrics(s, r)
    assert [x.ct for x in m.per_survivor] == [5, 8, 15, 17]
    assert [x.tat for x in m.per_survivor] == [5, 6, 12, 12]
    assert [x.wt for x in m.per_survivor] == [0, 3, 5, 10]
    assert m.avg_tat == 8.75 and m.avg_wt == 4.5


def test_proposal_sjf():
    s = SAMPLES["WAVE_1"]
    r = sjf(s)
    assert blocks(r) == [("S1", 0, 5), ("S4", 5, 7), ("S2", 7, 10), ("S3", 10, 17)]
    m = compute_metrics(s, r)
    assert m.avg_wt == 3.0 and m.avg_tat == 7.25


# ---- Edge cases ----

def test_fcfs_simple():
    s = [Survivor("A", 0, 3), Survivor("B", 1, 2)]
    assert blocks(fcfs(s)) == [("A", 0, 3), ("B", 3, 5)]


def test_fcfs_idle_gap():
    s = [Survivor("A", 2, 3)]
    assert blocks(fcfs(s)) == [(IDLE, 0, 2), ("A", 2, 5)]


# TODO (hand-calculate each): SRTF preemption + resume events, Priority preemption,
#   priority tie rule, response time of a preempted job, run_all winner,
#   single survivor, unsorted input, same arrival times, timeline has no gaps/overlaps.
