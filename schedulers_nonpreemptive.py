"""Non-preemptive algorithms (owner: Member 1)."""
from typing import List
from data_contract import Survivor, ScheduleResult


def fcfs(survivors: List[Survivor]) -> ScheduleResult:
    """
    First-Come-First-Served.
    - Sort by (at, input order). Tie on AT -> keep input order (stable sort).
    - If CPU is free and next AT > clock: add an IDLE block, jump clock to AT.
    - Run each survivor fully (no preemption). Log Events: start, finish.
    - Merge nothing: one Block per run.
    """
    # TODO
    raise NotImplementedError


def sjf(survivors: List[Survivor]) -> ScheduleResult:
    """
    Shortest Job First (non-preemptive).
    - At each decision point, among survivors with at <= clock pick min bt.
    - Tie-break: smaller AT, then input order (document this in the report!).
    - If nobody has arrived: IDLE block until next arrival.
    """
    # TODO
    raise NotImplementedError
