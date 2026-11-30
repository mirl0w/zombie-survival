"""Metrics engine + 'Run All 4' controller (owner: Member 2)."""
from typing import Dict, List, Tuple
from data_contract import (Survivor, ScheduleResult, MetricsReport,
                           SurvivorMetrics, ALGORITHMS, IDLE)
from schedulers_nonpreemptive import fcfs, sjf
from schedulers_preemptive import srtf, priority_preemptive

RUNNERS = {
    "FCFS": fcfs,
    "SJF": sjf,
    "SRTF": srtf,
    "PRIORITY": priority_preemptive,
}


def compute_metrics(survivors: List[Survivor], result: ScheduleResult) -> MetricsReport:
    """
    From the timeline derive for each survivor:
        CT  = end of its LAST block
        TAT = CT - AT
        WT  = TAT - BT
        RT  = start of its FIRST block - AT
    Then avg_wt, avg_tat (keep full float; round only when DISPLAYING).
    Ignore IDLE blocks.
    """
    # TODO
    raise NotImplementedError


def run_all(survivors: List[Survivor]) -> Tuple[Dict[str, ScheduleResult],
                                                 Dict[str, MetricsReport],
                                                 Dict[str, str]]:
    """
    Run all 4 algorithms on the IDENTICAL dataset.
    Returns (results, reports, best) where best = {"avg_wt": "SJF", "avg_tat": "SRTF"}
    Decide & document tie behaviour (e.g. several algorithms tie -> list all / pick first).
    """
    # TODO
    raise NotImplementedError
