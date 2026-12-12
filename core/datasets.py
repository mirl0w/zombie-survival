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


# ======================= tests (run:  python -m core.datasets) =======================
def test_get_sample_processes_returns_copies():
    a = get_sample_processes("Proposal Default")
    a[0]["bt"] = 999
    a.pop()
    b = get_sample_processes("Proposal Default")
    assert b[0]["bt"] == 5 and len(b) == 4


def test_every_wave_has_valid_unique_survivors():
    for name, wave in SAMPLE_PROCESSES.items():
        ids = [p["id"] for p in wave]
        assert len(ids) == len(set(ids)), name
        for p in wave:
            assert set(p) == {"id", "at", "bt", "priority"}, name
            assert p["at"] >= 0 and p["bt"] > 0 and p["priority"] >= 1, name


def test_proposal_default_matches_the_proposal_example():
    w = get_sample_processes("Proposal Default")
    assert [(p["at"], p["bt"]) for p in w] == [(0, 5), (2, 3), (3, 7), (5, 2)]

if __name__ == "__main__":
    _tests = [f for n, f in sorted(globals().items()) if n.startswith("test_") and callable(f)]
    for _t in _tests:
        _t()
    print("All %d tests passed!" % len(_tests))
    print("\nAvailable waves:", list(SAMPLE_PROCESSES.keys()))
    print("\nDefault wave:")
    for s in get_sample_processes("Proposal Default"):
        print(" ", s)