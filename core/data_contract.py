"""SHARED DATA CONTRACT (owner: Member 1). Plain dicts, no classes.
Do NOT rename keys without telling the whole team.

Survivor (input, one per rescue mission)
    {"id": "P1", "at": 0, "bt": 5, "priority": 2}
    at = arrival time (>= 0), bt = burst time (> 0), priority: LOWER number = MORE urgent

Timeline (output of every algorithm): list of contiguous Gantt blocks, idle included
    {"id": "P1", "start": 0, "end": 2, "preempted": True, "preempted_by": "P2"}
    id == "IDLE" for idle CPU gaps. "preempted" is True when the survivor was paused at `end`
    because another survivor took the CPU; "preempted_by" (only then) says which one.
    A survivor that appears in more than one block was paused and later resumed.

Metrics row (from metrics.compute_metrics)
    {"id", "at", "bt", "priority", "ct", "tat", "wt", "rt"}
"""
IDLE = "IDLE"
ALGORITHMS = ["FCFS", "SJF", "SRTF", "PRIORITY", "PRIORITY_NP", "RR"]
# Names shown on screen. PRIORITY is the preemptive one; PRIORITY_NP never interrupts a running survivor.
LABELS = {"FCFS": "FCFS", "SJF": "SJF", "SRTF": "SRTF",
          "PRIORITY": "Priority (P)", "PRIORITY_NP": "Priority (NP)", "RR": "Round Robin"}
# Round Robin time quantum: survivors run at most this long before the next one in the queue gets a turn.
DEFAULT_QUANTUM = 2
MIN_QUANTUM = 1
MAX_QUANTUM = 5