from datasets import get_sample_processes
from non_preemptive import fcfs, sjf

#Cal. CT,TAT,WT,RT,averages & CPU utilization
def evaluate_timeline(processes: list[dict], timeline: list[dict]) -> dict:
    by_id = {p["id"]: p for p in processes}
    first_start = {}
    completion = {}
    busy_time = 0

    for block in timeline:
        pid = block["id"]
        if pid == "IDLE":
            continue
        busy_time += block["end"] - block["start"]
        if pid not in first_start:
            first_start[pid] = block["start"]
        completion[pid] = block["end"]

    per_process = {}
    for pid, p in by_id.items():
        ct = completion[pid]
        tat = ct - p["at"]
        wt = tat - p["bt"]
        rt = first_start[pid] - p["at"]
        per_process[pid] = {"ct": ct, "tat": tat, "wt": wt, "rt": rt}

    total_time = timeline[-1]["end"] if timeline else 0
    n = len(processes)
    avg_tat = sum(m["tat"] for m in per_process.values()) / n if n > 0 else 0.0
    avg_wt = sum(m["wt"] for m in per_process.values()) / n if n > 0 else 0.0
    utilization = (100.0 * busy_time / total_time) if total_time > 0 else 0.0

    return {
        "per_process": per_process,
        "avg_tat": avg_tat,
        "avg_wt": avg_wt,
        "utilization": utilization,
    }


def test_proposal_default():
    procs = get_sample_processes("Proposal Default")

    # FCFS expected: P1(0-5), P2(5-8), P3(8-15), P4(15-17); Avg TAT = 8.75, Avg WT = 4.5
    tl_fcfs = fcfs(procs)
    res_fcfs = evaluate_timeline(procs, tl_fcfs)
    assert [(b["id"], b["start"], b["end"]) for b in tl_fcfs] == [
        ("P1", 0, 5), ("P2", 5, 8), ("P3", 8, 15), ("P4", 15, 17)
    ]
    assert abs(res_fcfs["avg_tat"] - 8.75) < 1e-6
    assert abs(res_fcfs["avg_wt"] - 4.50) < 1e-6

    # SJF expected: P1(0-5), P4(5-7), P2(7-10), P3(10-17); Avg TAT = 7.25, Avg WT = 3.0
    tl_sjf = sjf(procs)
    res_sjf = evaluate_timeline(procs, tl_sjf)
    assert [(b["id"], b["start"], b["end"]) for b in tl_sjf] == [
        ("P1", 0, 5), ("P4", 5, 7), ("P2", 7, 10), ("P3", 10, 17)
    ]
    assert abs(res_sjf["avg_tat"] - 7.25) < 1e-6
    assert abs(res_sjf["avg_wt"] - 3.00) < 1e-6


def test_cpu_idle_gaps():
    #IDLE from 2 to 5, CPU utilization= 6/9 = 66.67%
    procs = get_sample_processes("CPU Idle Gaps")
    tl_fcfs = fcfs(procs)
    res_fcfs = evaluate_timeline(procs, tl_fcfs)
    assert [(b["id"], b["start"], b["end"]) for b in tl_fcfs] == [
        ("P1", 0, 2), ("IDLE", 2, 5), ("P2", 5, 8), ("P3", 8, 9)
    ]
    assert abs(res_fcfs["utilization"] - (600.0 / 9.0)) < 1e-6

    # Edge case: first survivor arrives after t = 0
    delayed = [{"id": "P1", "at": 3, "bt": 4, "priority": 1}]
    assert fcfs(delayed)[0] == {"id": "IDLE", "start": 0, "end": 3, "preempted": False}
    assert sjf(delayed)[0] == {"id": "IDLE", "start": 0, "end": 3, "preempted": False}

    #Edge case: empty input list
    assert fcfs([]) == []
    assert sjf([]) == []


def test_sjf_at_tie_break():
    #P2(AT=2, BT=3) vs P3(AT=1, BT=3), P3 must run before P2
    procs = get_sample_processes("SJF at Tie-Break")
    tl_sjf = sjf(procs)
    res_sjf = evaluate_timeline(procs, tl_sjf)
    assert res_sjf["per_process"]["P3"]["ct"] == 9
    assert res_sjf["per_process"]["P2"]["ct"] == 12


def test_SRTF_dataset():
    procs = get_sample_processes("SRTF")

    res_fcfs = evaluate_timeline(procs, fcfs(procs))
    assert abs(res_fcfs["avg_tat"] - 15.25) < 1e-6
    assert abs(res_fcfs["avg_wt"] - 8.75) < 1e-6

    res_sjf = evaluate_timeline(procs, sjf(procs))
    assert abs(res_sjf["avg_tat"] - 14.25) < 1e-6
    assert abs(res_sjf["avg_wt"] - 7.75) < 1e-6



if __name__ == "__main__":
    test_proposal_default()
    test_cpu_idle_gaps()
    test_sjf_at_tie_break()
    test_SRTF_dataset()
    print("All tests passed!")