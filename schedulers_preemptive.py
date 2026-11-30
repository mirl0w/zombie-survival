"""Preemptive algorithms (owner: Member 2)."""
from typing import List
from data_contract import Survivor, ScheduleResult


def srtf(survivors: List[Survivor]) -> ScheduleResult:
    """
    Shortest Remaining Time First.
    Suggested approach: simulate unit-by-unit (t = 0,1,2,...) OR event-by-event.
    - remaining = {pid: bt}
    - each tick: ready = arrived & remaining > 0; pick min remaining
      (tie-break: earlier AT, then input order; keep running process on exact tie
       to avoid pointless context switches)
    - if running pid changes and old one still has remaining -> Event("pause", old, by=new)
      when old comes back -> Event("resume", old)
    - no ready process -> IDLE
    - at the end, MERGE consecutive ticks of same pid into single Blocks.
    """
    # TODO
    raise NotImplementedError


def priority_preemptive(survivors: List[Survivor]) -> ScheduleResult:
    """
    Preemptive Priority (lower number = higher priority).
    Same skeleton as SRTF but pick min (priority, at, input order).
    Log pause/resume events exactly like SRTF.
    """
    # TODO
    raise NotImplementedError
