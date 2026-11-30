"""Built-in sample waves (owner: Member 1).

NOTE: in the proposal, "S1..S4" are SURVIVOR IDs inside the example dataset,
so the sample *waves* here are named WAVE_1..WAVE_4 to avoid confusion.
"""
from data_contract import Survivor

SAMPLES = {
    # WAVE_1 = the proposal's worked example (staggered arrivals).
    # Priorities are NOT in the proposal; the values below are our own choice and
    # do not affect the FCFS / SJF numbers.
    # Verified by hand: FCFS Gantt S1(0-5) S2(5-8) S3(8-15) S4(15-17), avg WT 4.5, avg TAT 8.75
    #                   SJF  Gantt S1(0-5) S4(5-7) S2(7-10) S3(10-17), avg WT 3.0, avg TAT 7.25
    "WAVE_1": [
        Survivor("S1", 0, 5, 3), Survivor("S2", 2, 3, 2),
        Survivor("S3", 3, 7, 4), Survivor("S4", 5, 2, 1),
    ],
    # WAVE_2: idle CPU (gap before first arrival and between jobs)
    "WAVE_2": [
        Survivor("S1", 2, 3, 1), Survivor("S2", 10, 2, 2),
    ],
    # WAVE_3: priority ties (same priority -> tie-break rule matters)
    "WAVE_3": [
        Survivor("S1", 0, 4, 2), Survivor("S2", 0, 3, 2), Survivor("S3", 1, 2, 1),
    ],
    # WAVE_4: intended to force SRTF + Priority preemption.
    # TODO (Member 1): hand-trace it and confirm BOTH algorithms actually preempt.
    "WAVE_4": [
        Survivor("S1", 0, 7, 3), Survivor("S2", 2, 4, 1),
        Survivor("S3", 4, 1, 2), Survivor("S4", 5, 4, 1),
    ],
}
