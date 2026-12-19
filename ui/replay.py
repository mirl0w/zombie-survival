"""Replay logic for the Simulation screen (owner: Member 4). NO pygame in this file.

Idea: the schedule is precomputed (a timeline of Gantt blocks). The screen keeps a float
`sim_time` and asks these functions what is happening at that moment. Everything is derived
from sim_time only, so restart / replay is always identical (deterministic).

Timeline block: {"id", "start", "end", "preempted", optional "preempted_by"}; id "IDLE" = idle CPU.
Survivor:       {"id", "at", "bt", "priority"}
"""

NOT_ARRIVED = "Not arrived"
WAITING = "Waiting"
RESCUING = "Rescuing"
PAUSED = "Paused"
SAVED = "Saved"


def total_time(timeline):
    return timeline[-1]["end"] if timeline else 0


def is_finished(timeline, t):
    return t >= total_time(timeline)


def current_block(timeline, t):
    """The block running at time t (IDLE blocks included), or None before 0 / after the end."""
    for b in timeline:
        if b["start"] <= t < b["end"]:
            return b
    return None


def survivor_status(survivor, timeline, t):
    """Waiting / Rescuing / Paused / Saved / Not arrived for one survivor at time t."""
    sid = survivor["id"]
    own = [b for b in timeline if b["id"] == sid]
    if not own:
        return NOT_ARRIVED if t < survivor["at"] else WAITING
    if t >= max(b["end"] for b in own):
        return SAVED
    running = current_block(timeline, t)
    if running is not None and running["id"] == sid:
        return RESCUING
    if t < survivor["at"]:
        return NOT_ARRIVED
    if t >= min(b["start"] for b in own):
        return PAUSED          # already started, unfinished, not on the CPU = preempted
    return WAITING


def all_statuses(survivors, timeline, t):
    return {s["id"]: survivor_status(s, timeline, t) for s in survivors}


def ready_queue(survivors, timeline, t):
    """Ids of survivors that have arrived and are waiting for the rescue team (Waiting or
    Paused), ordered by arrival time then input order. Paused ones are the preempted ones."""
    order = {s["id"]: i for i, s in enumerate(survivors)}
    ids = [s["id"] for s in survivors
           if survivor_status(s, timeline, t) in (WAITING, PAUSED)]
    arrival = {s["id"]: s["at"] for s in survivors}
    return sorted(ids, key=lambda i: (arrival[i], order[i]))


def gantt_visible(timeline, t):
    """Blocks drawn so far: blocks that started before t, the running one clipped at t.
    Returns NEW dicts (the timeline is never modified)."""
    out = []
    for b in timeline:
        if b["start"] < t:
            out.append(dict(b, end=min(b["end"], t)))
    return out


def preempt_flash(timeline, t, window=0.8):
    """(paused_id, by_id) if a preemption happened within the last `window` time units,
    otherwise None. Used for the 'PAUSED by X' flash."""
    for b in timeline:
        if b.get("preempted") and 0 <= t - b["end"] < window:
            return b["id"], b.get("preempted_by")
    return None


# ---------------------------------------------------------------------------
# Zombies. One zombie comes with every survivor and its whole life is DERIVED from the
# schedule (nothing is timed by hand):
#   - it appears at the survivor's arrival time (AT)
#   - it advances toward the survivor only while that survivor is waiting (Waiting or Paused)
#   - it freezes while the rescue team is rescuing that survivor
#   - it disappears when the survivor is Saved (at the survivor's completion time, CT)
# Distance is measured in waiting time, scaled by the longest waiting time in the dataset, so the
# survivor who waits longest is the one whose zombie gets all the way to them.
# ---------------------------------------------------------------------------
def waiting_total(survivor, timeline):
    """Final waiting time of a survivor from the schedule: CT - AT - BT (the WT in the results)."""
    own = [b for b in timeline if b["id"] == survivor["id"]]
    if not own:
        return 0
    return max(b["end"] for b in own) - survivor["at"] - survivor["bt"]


def waited_so_far(survivor, timeline, t):
    """Time the survivor has spent waiting (arrived, not being rescued) up to time t."""
    own = [b for b in timeline if b["id"] == survivor["id"]]
    if not own or t <= survivor["at"]:
        return 0
    horizon = min(t, max(b["end"] for b in own))
    served = sum(max(0, min(b["end"], horizon) - b["start"]) for b in own if b["start"] < horizon)
    return max(0, (horizon - survivor["at"]) - served)


def longest_wait(survivors, timeline):
    """The longest final waiting time in this run. A zombie needs exactly this much waiting
    to walk all the way to its survivor, so it is the 'distance' written on every zombie label."""
    return max((waiting_total(s, timeline) for s in survivors), default=0)


def zombie_state(survivor, survivors, timeline, t):
    """{"visible": bool, "moving": bool, "progress": 0..1} for this survivor's zombie at time t.
    progress 0 = zombie just spawned (far away), 1 = zombie has reached the survivor."""
    status = survivor_status(survivor, timeline, t)
    worst = longest_wait(survivors, timeline)
    progress = min(1.0, waited_so_far(survivor, timeline, t) / worst) if worst > 0 else 0.0
    return {"visible": status in (WAITING, RESCUING, PAUSED),
            "moving": status in (WAITING, PAUSED),
            "progress": progress}


# ======================= tests (run:  python -m ui.replay) =======================
# Hand-traced from the SRTF wave:
#     P1(at0,bt8) P2(at1,bt4) P3(at2,bt9) P4(at3,bt5)
#     SRTF timeline: P1 0-1 (preempted by P2), P2 1-5, P4 5-10, P1 10-17, P3 17-26
#     waiting totals: P1 9, P2 0, P3 15, P4 2   (longest wait = 15)
def _setup():
    from core.datasets import get_sample_processes
    from core.preemptive import srtf
    s = get_sample_processes("SRTF")
    return s, srtf(s)


def _near(a, b):
    return abs(a - b) < 1e-9


def test_total_time_and_finished():
    s, tl = _setup()
    assert total_time(tl) == 26 and total_time([]) == 0
    assert not is_finished(tl, 25.9) and is_finished(tl, 26)


def test_longest_wait():
    s, tl = _setup()
    assert longest_wait(s, tl) == 15                   # P3 waits 15 on the SRTF wave
    assert longest_wait([], []) == 0


def test_current_block():
    s, tl = _setup()
    assert current_block(tl, 0)["id"] == "P1"
    assert current_block(tl, 1)["id"] == "P2"            # block end is exclusive
    assert current_block(tl, 10)["id"] == "P1"
    assert current_block(tl, 26) is None and current_block(tl, -0.1) is None


def test_statuses_over_time():
    s, tl = _setup()
    st = lambda t: all_statuses(s, tl, t)
    assert st(0.5) == {"P1": RESCUING, "P2": NOT_ARRIVED, "P3": NOT_ARRIVED, "P4": NOT_ARRIVED}
    assert st(1.5) == {"P1": PAUSED, "P2": RESCUING, "P3": NOT_ARRIVED, "P4": NOT_ARRIVED}
    assert st(3.5) == {"P1": PAUSED, "P2": RESCUING, "P3": WAITING, "P4": WAITING}
    assert st(5.5) == {"P1": PAUSED, "P2": SAVED, "P3": WAITING, "P4": RESCUING}
    assert set(st(26).values()) == {SAVED}


def test_ready_queue():
    s, tl = _setup()
    assert ready_queue(s, tl, 0.5) == []
    assert ready_queue(s, tl, 3.5) == ["P1", "P3", "P4"]   # arrival order; P1 is the preempted one
    assert ready_queue(s, tl, 5.5) == ["P1", "P3"]
    assert ready_queue(s, tl, 26) == []


def test_gantt_visible_clips_running_block_and_keeps_timeline_intact():
    import copy
    s, tl = _setup()
    before = copy.deepcopy(tl)
    vis = gantt_visible(tl, 7)
    assert [(b["id"], b["start"], b["end"]) for b in vis] == [("P1", 0, 1), ("P2", 1, 5), ("P4", 5, 7)]
    assert tl == before
    assert gantt_visible(tl, 0) == []


def test_preempt_flash_window():
    s, tl = _setup()
    assert preempt_flash(tl, 1.2) == ("P1", "P2")
    assert preempt_flash(tl, 0.9) is None                  # not preempted yet
    assert preempt_flash(tl, 2.0) is None                  # flash is over


def test_idle_gap():
    from core.datasets import get_sample_processes
    from core.non_preemptive import fcfs
    s = get_sample_processes("CPU Idle Gaps")              # P1 0-2, IDLE 2-5, P2 5-8, P3 8-9 (fcfs)
    tl = fcfs(s)
    assert current_block(tl, 3)["id"] == "IDLE"
    assert survivor_status(s[0], tl, 3) == SAVED
    assert survivor_status(s[1], tl, 3) == NOT_ARRIVED    # P2 arrives at 5
    assert ready_queue(s, tl, 3) == []


# ---- zombies: everything comes from the schedule ----
def test_waiting_total_matches_the_schedule():
    s, tl = _setup()
    assert [waiting_total(p, tl) for p in s] == [9, 0, 15, 2]


def test_waited_so_far():
    s, tl = _setup()
    p1, p2, p3, p4 = s
    assert waited_so_far(p1, tl, 0.5) == 0              # running, not waiting
    assert waited_so_far(p1, tl, 5) == 4                # waiting since t=1
    assert waited_so_far(p1, tl, 12) == 9               # waited 1..10, rescued 10..12
    assert waited_so_far(p1, tl, 26) == 9               # stops counting once saved
    assert waited_so_far(p3, tl, 10) == 8
    assert waited_so_far(p3, tl, 17) == 15 and waited_so_far(p3, tl, 20) == 15
    assert waited_so_far(p2, tl, 3) == 0                # never waits
    assert waited_so_far(p4, tl, 1) == 0                # has not arrived


def test_zombie_appears_at_arrival_and_leaves_when_saved():
    s, tl = _setup()
    p1, p2, p3, p4 = s
    assert not zombie_state(p2, s, tl, 0.5)["visible"]  # P2 arrives at 1
    assert zombie_state(p2, s, tl, 1.0)["visible"]
    assert not zombie_state(p4, s, tl, 2.9)["visible"]  # P4 arrives at 3
    assert zombie_state(p4, s, tl, 3.0)["visible"]
    assert not zombie_state(p2, s, tl, 5.0)["visible"]  # P2 saved at 5
    assert not any(zombie_state(p, s, tl, 26)["visible"] for p in s)


def test_zombie_moves_only_while_its_survivor_waits():
    s, tl = _setup()
    p1, p2, p3, p4 = s
    z = zombie_state(p1, s, tl, 0.5)                    # being rescued: frozen
    assert z["visible"] and not z["moving"] and _near(z["progress"], 0)
    z = zombie_state(p1, s, tl, 5)                      # preempted: advancing (4 of 15 waited)
    assert z["moving"] and _near(z["progress"], 4 / 15)
    z = zombie_state(p1, s, tl, 12)                     # rescued again: frozen at 9/15
    assert not z["moving"] and _near(z["progress"], 9 / 15)
    z = zombie_state(p4, s, tl, 3.5)                    # just arrived, waiting 0.5
    assert z["moving"] and _near(z["progress"], 0.5 / 15)


def test_longest_waiting_survivor_gets_reached():
    s, tl = _setup()
    p3 = s[2]
    z = zombie_state(p3, s, tl, 17.5)                   # rescue started at 17 after waiting 15
    assert z["visible"] and not z["moving"] and _near(z["progress"], 1.0)


def test_no_waiting_at_all_means_zombies_never_advance():
    from core.datasets import get_sample_processes
    from core.non_preemptive import fcfs
    s = [{"id": "A", "at": 0, "bt": 2, "priority": 1}, {"id": "B", "at": 2, "bt": 2, "priority": 1}]
    tl = fcfs(s)
    assert all(zombie_state(p, s, tl, 1)["progress"] == 0 for p in s)

if __name__ == "__main__":
    _tests = [f for n, f in sorted(globals().items()) if n.startswith("test_") and callable(f)]
    for _t in _tests:
        _t()
    print("All %d tests passed!" % len(_tests))