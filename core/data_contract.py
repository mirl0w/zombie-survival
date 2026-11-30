"""
SHARED DATA CONTRACT  (owner: Member 1)
Every module imports from here. Do NOT change field names without telling the team.

Mapping to OS terms:
    Survivor  = Process        AT = arrival time     BT = burst time
    Rescue team = CPU          Priority: LOWER number = HIGHER priority
"""
from dataclasses import dataclass
from typing import List, Optional

IDLE = "IDLE"  # pid used for idle CPU gaps in the timeline


@dataclass(frozen=True)
class Survivor:
    pid: str          # unique id, e.g. "S1"
    at: int           # arrival time  (>= 0)
    bt: int           # burst time    (> 0)
    priority: int = 0  # lower = more urgent (only used by Priority algorithm)


@dataclass(frozen=True)
class Block:
    """One contiguous Gantt block. pid == IDLE for idle CPU gaps."""
    pid: str
    start: int
    end: int


@dataclass(frozen=True)
class Event:
    """Optional log of pause/resume so the UI can highlight preemption."""
    time: int
    kind: str          # "start" | "pause" | "resume" | "finish" | "idle"
    pid: Optional[str] = None
    by: Optional[str] = None   # pid that preempted (for "pause")


@dataclass
class ScheduleResult:
    algorithm: str                      # "FCFS" | "SJF" | "SRTF" | "PRIORITY"
    timeline: List[Block]               # ordered, non-overlapping, gap-free (idle included)
    events: List[Event]                 # pause/resume/finish log


@dataclass
class SurvivorMetrics:
    pid: str
    at: int
    bt: int
    priority: int
    ct: int     # completion time
    tat: int    # turnaround = CT - AT
    wt: int     # waiting    = TAT - BT
    rt: int     # response   = first_start - AT


@dataclass
class MetricsReport:
    algorithm: str
    per_survivor: List[SurvivorMetrics]
    avg_wt: float
    avg_tat: float


ALGORITHMS = ["FCFS", "SJF", "SRTF", "PRIORITY"]
