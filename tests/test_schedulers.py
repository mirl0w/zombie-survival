"""Tests for SRTF / Priority, metrics and run_all (Member 2). Run from project root:  python -m pytest -q
Every expected number was hand-calculated, not copied from program output.
"""
import copy
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pytest
from core.datasets import SAMPLE_PROCESSES, get_sample_processes
from core.non_preemptive import fcfs, sjf
from core.preemptive import srtf, priority_preemptive
from core.metrics import compute_metrics, run_all

ALGOS = [fcfs, sjf, srtf, priority_preemptive]


def blocks(tl):
    return [(b["id"], b["start"], b["end"]) for b in tl]


# ---------- proposal worked example ("Proposal Default") ----------
def test_fcfs_proposal():
    s = get_sample_processes("Proposal Default")
    tl = fcfs(s)
    assert blocks(tl) == [("P1", 0, 5), ("P2", 5, 8), ("P3", 8, 15), ("P4", 15, 17)]
    m = compute_metrics(s, tl)
    assert [r["ct"] for r in m["rows"]] == [5, 8, 15, 17]
    assert [r["tat"] for r in m["rows"]] == [5, 6, 12, 12]
    assert [r["wt"] for r in m["rows"]] == [0, 3, 5, 10]
    assert m["avg_tat"] == 8.75 and m["avg_wt"] == 4.5


def test_sjf_proposal():
    s = get_sample_processes("Proposal Default")
    tl = sjf(s)
    assert blocks(tl) == [("P1", 0, 5), ("P4", 5, 7), ("P2", 7, 10), ("P3", 10, 17)]
    m = compute_metrics(s, tl)
    assert m["avg_wt"] == 3.0 and m["avg_tat"] == 7.25


# ---------- idle CPU ----------
def test_fcfs_idle_gap():
    assert blocks(fcfs(get_sample_processes("CPU Idle Gaps"))) == [
        ("P1", 0, 2), ("IDLE", 2, 5), ("P2", 5, 8), ("P3", 8, 9)]


def test_idle_before_first_arrival():
    s = [{"id": "A", "at": 2, "bt": 3, "priority": 1}]
    for fn in ALGOS:
        assert blocks(fn(s)) == [("IDLE", 0, 2), ("A", 2, 5)]


# ---------- tie-breaking ----------
def test_sjf_tie_goes_to_earlier_arrival():
    # at t=6 P2(at 2, bt 3) and P3(at 1, bt 3) tie on burst -> P3 (earlier arrival)
    assert blocks(sjf(get_sample_processes("SJF at Tie-Break"))) == [
        ("P1", 0, 6), ("P3", 6, 9), ("P2", 9, 12)]


def test_running_survivor_keeps_cpu_on_exact_tie():
    s = [{"id": "A", "at": 0, "bt": 3, "priority": 1},
         {"id": "B", "at": 0, "bt": 3, "priority": 1}]
    for fn in ALGOS:
        tl = fn(s)
        assert blocks(tl) == [("A", 0, 3), ("B", 3, 6)]
        assert not any(b["preempted"] for b in tl)


# ---------- SRTF preemption ("SRTF" wave) ----------
def test_srtf_timeline_and_flags():
    tl = srtf(get_sample_processes("SRTF"))
    assert blocks(tl) == [("P1", 0, 1), ("P2", 1, 5), ("P4", 5, 10),
                          ("P1", 10, 17), ("P3", 17, 26)]
    assert tl[0]["preempted"] is True and tl[0]["preempted_by"] == "P2"
    assert [b["preempted"] for b in tl[1:]] == [False] * 4


def test_srtf_metrics():
    s = get_sample_processes("SRTF")
    m = compute_metrics(s, srtf(s))
    assert [r["wt"] for r in m["rows"]] == [9, 0, 15, 2]
    assert [r["rt"] for r in m["rows"]] == [0, 0, 15, 2]     # P1 responded at once
    assert m["avg_wt"] == 6.5 and m["avg_tat"] == 13.0


def test_srtf_with_idle_gap_and_resume():
    assert blocks(srtf(get_sample_processes("CPU Idle Gaps"))) == [
        ("P1", 0, 2), ("IDLE", 2, 5), ("P2", 5, 6), ("P3", 6, 7), ("P2", 7, 9)]


# ---------- Priority preemption + ties ----------
def test_priority_timeline_and_tie():
    tl = priority_preemptive(get_sample_processes("Priority Preemption & Ties"))
    # P2 (p1) preempts P1 at 2; P3/P4 (p2) never preempt P2; then P3 before P4 (earlier arrival)
    assert blocks(tl) == [("P1", 0, 2), ("P2", 2, 6), ("P3", 6, 8),
                          ("P4", 8, 10), ("P1", 10, 14)]
    assert tl[0]["preempted"] and tl[0]["preempted_by"] == "P2"


def test_priority_metrics():
    s = get_sample_processes("Priority Preemption & Ties")
    m = compute_metrics(s, priority_preemptive(s))
    assert [r["wt"] for r in m["rows"]] == [8, 0, 3, 4]
    assert m["avg_wt"] == 3.75 and m["avg_tat"] == 7.25


# ---------- run_all ----------
def test_run_all_proposal_default():
    t, m, best = run_all(get_sample_processes("Proposal Default"))
    assert m["FCFS"]["avg_wt"] == 4.5 and m["SJF"]["avg_wt"] == 3.0
    assert m["SRTF"]["avg_wt"] == 3.0 and m["PRIORITY"]["avg_wt"] == 3.0
    assert best["avg_wt"] == ["SJF", "SRTF", "PRIORITY"]
    assert best["avg_tat"] == ["SJF", "SRTF", "PRIORITY"]


# ---------- generic safety properties ----------
@pytest.mark.parametrize("fn", ALGOS)
def test_empty_input(fn):
    assert fn([]) == []


@pytest.mark.parametrize("fn", ALGOS)
@pytest.mark.parametrize("wave", list(SAMPLE_PROCESSES))
def test_input_not_modified_and_timeline_valid(fn, wave):
    s = get_sample_processes(wave)
    before = copy.deepcopy(s)
    tl = fn(s)
    assert s == before                                             # inputs untouched
    assert tl[0]["start"] == 0
    assert all(a["end"] == b["start"] for a, b in zip(tl, tl[1:]))  # no gaps / overlaps
    busy = sum(b["end"] - b["start"] for b in tl if b["id"] != "IDLE")
    assert busy == sum(p["bt"] for p in s)                          # all work done exactly


# ---------- original run_SRTF / run_priority (full detail, keys: arrival, burst) ----------
from core.preemptive import run_SRTF, run_priority


def to_orig(survivors):
    return [{"id": p["id"], "arrival": p["at"], "burst": p["bt"],
             "priority": p["priority"]} for p in survivors]


def test_run_srtf_events_first_start_and_ct():
    procs, gantt, events = run_SRTF(to_orig(get_sample_processes("SRTF")))
    assert events == [{"time": 1, "event": "PREEMPT", "paused_id": "P1",
                       "paused_remaining": 7, "started_id": "P2"}]
    assert {p["id"]: (p["first_start"], p["ct"]) for p in procs} == {
        "P1": (0, 17), "P2": (1, 5), "P3": (17, 26), "P4": (5, 10)}
    assert blocks(gantt) == [("P1", 0, 1), ("P2", 1, 5), ("P4", 5, 10),
                             ("P1", 10, 17), ("P3", 17, 26)]


def test_run_srtf_idle_interval():
    _, gantt, events = run_SRTF(to_orig(get_sample_processes("CPU Idle Gaps")))
    assert blocks(gantt) == [("P1", 0, 2), ("IDLE", 2, 5), ("P2", 5, 6),
                             ("P3", 6, 7), ("P2", 7, 9)]
    assert events == [{"time": 6, "event": "PREEMPT", "paused_id": "P2",
                       "paused_remaining": 2, "started_id": "P3"}]


def test_run_priority_events():
    _, _, events = run_priority(to_orig(get_sample_processes("Priority Preemption & Ties")))
    assert events == [{"time": 2, "event": "PREEMPT", "paused_id": "P1",
                       "paused_remaining": 4, "started_id": "P2"}]   # P3/P4 never preempt P2


def test_run_functions_handle_empty():
    assert run_SRTF([]) == ([], [], []) and run_priority([]) == ([], [], [])