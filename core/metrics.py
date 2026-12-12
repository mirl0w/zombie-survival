"""Metrics engine + 'Run All 4' controller (owner: Member 2)."""
from typing import Dict, List, Tuple

from core.data_contract import ALGORITHMS
from core.non_preemptive import fcfs, sjf
from core.preemptive import srtf, priority_preemptive

RUNNERS = {
    "FCFS": fcfs,
    "SJF": sjf,
    "SRTF": srtf,
    "PRIORITY": priority_preemptive,
}


def compute_metrics(processes: List[dict], timeline: List[dict]) -> dict:
    """
    CT  = end of the survivor's LAST block
    TAT = CT - AT
    WT  = TAT - BT
    RT  = start of the survivor's FIRST block - AT
    Returns {"rows": [per-survivor dicts in input order], "avg_wt": float, "avg_tat": float}.
    Averages keep full precision; round only when displaying. IDLE blocks are ignored.
    """
    rows = []
    for p in processes:
        own = [b for b in timeline if b["id"] == p["id"]]
        ct = max(b["end"] for b in own)
        first = min(b["start"] for b in own)
        tat = ct - p["at"]
        rows.append({"id": p["id"], "at": p["at"], "bt": p["bt"],
                     "priority": p.get("priority", 0),
                     "ct": ct, "tat": tat, "wt": tat - p["bt"], "rt": first - p["at"]})
    n = len(rows)
    return {"rows": rows,
            "avg_wt": sum(r["wt"] for r in rows) / n if n else 0.0,
            "avg_tat": sum(r["tat"] for r in rows) / n if n else 0.0}


def run_all(processes: List[dict]) -> Tuple[Dict[str, List[dict]],
                                            Dict[str, dict],
                                            Dict[str, List[str]]]:
    """
    Run all 4 algorithms on the IDENTICAL dataset.
    Returns (timelines, metrics, best):
        timelines = {"FCFS": [...blocks], ...}
        metrics   = {"FCFS": {"rows": [...], "avg_wt": x, "avg_tat": y}, ...}
        best      = {"avg_wt": [algorithms with the lowest Avg WT],
                     "avg_tat": [algorithms with the lowest Avg TAT]}
    Ties: every tied algorithm is listed (the UI highlights all of them).
    """
    timelines, metrics = {}, {}
    for name in ALGORITHMS:
        timelines[name] = RUNNERS[name](processes)
        metrics[name] = compute_metrics(processes, timelines[name])

    def lowest(key: str) -> List[str]:
        low = min(round(m[key], 9) for m in metrics.values())
        return [n for n in ALGORITHMS if round(metrics[n][key], 9) == low]

    return timelines, metrics, {"avg_wt": lowest("avg_wt"), "avg_tat": lowest("avg_tat")}


# ======================= tests (run:  python -m core.metrics) =======================
# Cross-algorithm checks: every algorithm must obey the same rules on the same data.
import copy
from core.datasets import SAMPLE_PROCESSES, get_sample_processes

_ALGOS = [fcfs, sjf, srtf, priority_preemptive]


def _blocks(tl):
    return [(b["id"], b["start"], b["end"]) for b in tl]


def test_fcfs_proposal_metrics():
    s = get_sample_processes("Proposal Default")
    m = compute_metrics(s, fcfs(s))
    assert [r["ct"] for r in m["rows"]] == [5, 8, 15, 17]
    assert [r["tat"] for r in m["rows"]] == [5, 6, 12, 12]
    assert [r["wt"] for r in m["rows"]] == [0, 3, 5, 10]
    assert m["avg_tat"] == 8.75 and m["avg_wt"] == 4.5


def test_sjf_proposal_metrics():
    s = get_sample_processes("Proposal Default")
    m = compute_metrics(s, sjf(s))
    assert m["avg_wt"] == 3.0 and m["avg_tat"] == 7.25


def test_idle_before_first_arrival_all_algorithms():
    s = [{"id": "A", "at": 2, "bt": 3, "priority": 1}]
    for fn in _ALGOS:
        assert _blocks(fn(s)) == [("IDLE", 0, 2), ("A", 2, 5)]


def test_sjf_tie_goes_to_earlier_arrival():
    # at t=6 P2(at 2, bt 3) and P3(at 1, bt 3) tie on burst -> P3 (earlier arrival)
    assert _blocks(sjf(get_sample_processes("SJF at Tie-Break"))) == [
        ("P1", 0, 6), ("P3", 6, 9), ("P2", 9, 12)]


def test_running_survivor_keeps_cpu_on_exact_tie():
    s = [{"id": "A", "at": 0, "bt": 3, "priority": 1},
         {"id": "B", "at": 0, "bt": 3, "priority": 1}]
    for fn in _ALGOS:
        tl = fn(s)
        assert _blocks(tl) == [("A", 0, 3), ("B", 3, 6)]
        assert not any(b["preempted"] for b in tl)


def test_run_all_proposal_default():
    t, m, best = run_all(get_sample_processes("Proposal Default"))
    assert m["FCFS"]["avg_wt"] == 4.5 and m["SJF"]["avg_wt"] == 3.0
    assert m["SRTF"]["avg_wt"] == 3.0 and m["PRIORITY"]["avg_wt"] == 3.0
    assert best["avg_wt"] == ["SJF", "SRTF", "PRIORITY"]
    assert best["avg_tat"] == ["SJF", "SRTF", "PRIORITY"]


def test_metrics_empty_dataset():
    m = compute_metrics([], fcfs([]))
    assert m["rows"] == [] and m["avg_wt"] == 0.0 and m["avg_tat"] == 0.0


def test_empty_input_all_algorithms():
    for fn in _ALGOS:
        assert fn([]) == []


def test_input_not_modified_and_timeline_valid_on_every_wave():
    for fn in _ALGOS:
        for wave in SAMPLE_PROCESSES:
            s = get_sample_processes(wave)
            before = copy.deepcopy(s)
            tl = fn(s)
            assert s == before                                             # inputs untouched
            assert tl[0]["start"] == 0
            assert all(a["end"] == b["start"] for a, b in zip(tl, tl[1:]))  # no gaps / overlaps
            busy = sum(b["end"] - b["start"] for b in tl if b["id"] != "IDLE")
            assert busy == sum(p["bt"] for p in s)                          # all work done exactly

if __name__ == "__main__":
    _tests = [f for n, f in sorted(globals().items()) if n.startswith("test_") and callable(f)]
    for _t in _tests:
        _t()
    print("All %d tests passed!" % len(_tests))