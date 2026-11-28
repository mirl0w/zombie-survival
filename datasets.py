SAMPLE_PROCESSES = {
    "Proposal Default": [
        {"id": "P1", "at": 0, "bt": 5, "priority": 2},
        {"id": "P2", "at": 2, "bt": 3, "priority": 1},
        {"id": "P3", "at": 3, "bt": 7, "priority": 3},
        {"id": "P4", "at": 5, "bt": 2, "priority": 1},
    ],
    "CPU Idle Gaps": [
        {"id": "P1", "at": 0, "bt": 2, "priority": 2},
        {"id": "P2", "at": 5, "bt": 3, "priority": 1},
        {"id": "P3", "at": 6, "bt": 1, "priority": 3},
    ],
    "SJF at Tie-Break": [
        {"id": "P1", "at": 0, "bt": 6, "priority": 2},
        {"id": "P2", "at": 2, "bt": 3, "priority": 1},
        {"id": "P3", "at": 1, "bt": 3, "priority": 1},
    ],
    "SRTF": [
        {"id": "P1", "at": 0, "bt": 8, "priority": 2},
        {"id": "P2", "at": 1, "bt": 4, "priority": 3},
        {"id": "P3", "at": 2, "bt": 9, "priority": 1},
        {"id": "P4", "at": 3, "bt": 5, "priority": 4},
    ],
    "Priority Preemption & Ties": [
        {"id": "P1", "at": 0, "bt": 6, "priority": 3},
        {"id": "P2", "at": 2, "bt": 4, "priority": 1},
        {"id": "P3", "at": 3, "bt": 2, "priority": 2},
        {"id": "P4", "at": 4, "bt": 2, "priority": 2},
    ],
}

#return a copy of requested wave so algorithms never alter the original
def get_sample_processes(name: str) -> list[dict]:
    return [dict(survivor) for survivor in SAMPLE_PROCESSES[name]]

#test
if __name__ == "__main__":
    print("Available waves:", list(SAMPLE_PROCESSES.keys()))
    print("\nDefault wave:")
    for s in get_sample_processes("Proposal Default"):
        print(" ", s)