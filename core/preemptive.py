"""Preemptive algorithms (owner: Member 2).

run_SRTF / run_Priority / run_Priority_non_preemptive
        -> (processes, gantt, events)   full detail, input keys: id, arrival, burst, priority
srtf / priority_preemptive / priority_non_preemptive
        -> gantt only, input keys: id, at, bt, priority (the team contract)
           (thin wrappers; metrics.run_all and the UI use srtf and priority_preemptive.
            priority_non_preemptive is an extra, NOT one of the four algorithms in the proposal)
"""


def run_SRTF(survivors):
    processes= [
    {
    'id' : s['id'],
    'arrival':int(s['arrival']),
    'burst' :int(s['burst']),
    'remaining':int(s['burst']),
    'first_start':None, # for time response calculations
    'ct':0
    }
    for s in survivors
]
    n=len(processes) # Total number of survivors
    if n==0:
       return [], [], []
    completed=0 # counter for finished rescues
    time=0 # simulation clock
    gantt=[]
    events=[] # list for (preemption events)
    current_process=None
    while completed <n:
        available=[p for p in processes if p['arrival']<=time and p['remaining']>0]
        if not available:
            current_process=None
            if gantt and gantt[-1]['id']=='IDLE':
                gantt[-1]['end']+=1
            else:
                gantt.append({'id':'IDLE', 'start':time,'end':time+1})
            time+=1
            continue
        #select the survivor with the SRT
        chosen=min(available,key=lambda x:(x['remaining'],x['arrival']))
        # check preemption
        if current_process is not None and current_process['id']!=chosen['id'] and current_process['remaining']>0:
            events.append({
                'time':time,
                'event':'PREEMPT',
                'paused_id':current_process['id'],
                'paused_remaining':current_process['remaining'],
                'started_id':chosen['id']

            })
        current_process=chosen
        if chosen['first_start'] is None:
            chosen['first_start']=time
        if gantt and gantt[-1]['id']==chosen['id']:
            gantt[-1]['end']+=1
        else:
            gantt.append({'id':chosen['id'], 'start':time,'end':time+1})
        chosen['remaining']-=1
        time+=1

        #check if the rescue mission is finished
        if chosen['remaining']==0:
            chosen['ct']=time
            completed+=1
            current_process=None
    return processes,gantt,events


def make_processes(survivors):
    processes = []
    for s in survivors:
        one = {
            'id': s['id'],
            'arrival': int(s['arrival']),
            'burst': int(s['burst']),
            'priority': int(s['priority']),
            'remaining': int(s['burst']),
            'first_start': None,
            'ct': 0
        }
        processes.append(one)
    return processes


def pick_most_urgent(available):
    chosen = available[0]
    for p in available:
        if p['priority'] < chosen['priority']:
            chosen = p
        elif p['priority'] == chosen['priority'] and p['arrival'] < chosen['arrival']:
            chosen = p
    return chosen


def get_available_processes(processes, time):
    return [p for p in processes if p['arrival'] <= time and p['remaining'] > 0]


def append_gantt_unit(gantt, block_id, time):
    if gantt and gantt[-1]['id'] == block_id:
        gantt[-1]['end'] += 1
    else:
        gantt.append({'id': block_id, 'start': time, 'end': time + 1})


# ------------------------------------------------------------
# Preemptive version
# ------------------------------------------------------------
def run_Priority(survivors):
    processes = make_processes(survivors)
    n = len(processes)
    if n == 0:
        return [], [], []

    completed = 0
    time = 0
    gantt = []
    events = []
    current_process = None

    while completed < n:
        available = get_available_processes(processes, time)

        if not available:
            current_process = None
            append_gantt_unit(gantt, 'IDLE', time)
            time += 1
            continue

        chosen = pick_most_urgent(available)

        if current_process is not None and current_process['id'] != chosen['id'] and current_process['remaining'] > 0:
            events.append({
                'time': time,
                'event': 'PREEMPT',
                'paused_id': current_process['id'],
                'paused_remaining': current_process['remaining'],
                'started_id': chosen['id']
            })

        current_process = chosen
        if chosen['first_start'] is None:
            chosen['first_start'] = time

        append_gantt_unit(gantt, chosen['id'], time)
        chosen['remaining'] -= 1
        time += 1

        if chosen['remaining'] == 0:
            chosen['ct'] = time
            completed += 1
            current_process = None

    return processes, gantt, events

# ------------------------------------------------------------
# Non-preemptive version
# ------------------------------------------------------------
def run_Priority_non_preemptive(survivors):
    processes = make_processes(survivors)
    n = len(processes)
    if n == 0:
        return [], [], []

    completed = 0
    time = 0
    gantt = []
    events = []

    while completed < n:
        available = get_available_processes(processes, time)

        if not available:
            append_gantt_unit(gantt, 'IDLE', time)
            time += 1
            continue

        chosen = pick_most_urgent(available)
        chosen['first_start'] = time
        gantt.append({'id': chosen['id'], 'start': time, 'end': time + chosen['burst']})
        time += chosen['burst']
        chosen['remaining'] = 0
        chosen['ct'] = time
        completed += 1

    return processes, gantt, events


# ---------------------------------------------------------------------------
# Adapters to the team contract (at / bt / preempted flags). They do NOT touch the
# algorithms above; they only translate the input keys and mark preempted blocks.
# ---------------------------------------------------------------------------
def _to_team_timeline(gantt, events):
    timeline = [dict(b, preempted=False) for b in gantt]
    for e in events:                                   # PREEMPT at time t ends the paused
        for b in timeline:                             # survivor's block that finishes at t
            if b['id'] == e['paused_id'] and b['end'] == e['time']:
                b['preempted'] = True
                b['preempted_by'] = e['started_id']
    return timeline


def srtf(processes):
    survivors = [{'id': p['id'], 'arrival': p['at'], 'burst': p['bt']} for p in processes]
    _, gantt, events = run_SRTF(survivors)
    return _to_team_timeline(gantt, events)


def priority_preemptive(processes):
    survivors = [{'id': p['id'], 'arrival': p['at'], 'burst': p['bt'],
                  'priority': p.get('priority', 0)} for p in processes]
    _, gantt, events = run_Priority(survivors)
    return _to_team_timeline(gantt, events)


def priority_non_preemptive(processes):
    survivors = [{'id': p['id'], 'arrival': p['at'], 'burst': p['bt'],
                  'priority': p.get('priority', 0)} for p in processes]
    _, gantt, events = run_Priority_non_preemptive(survivors)
    return _to_team_timeline(gantt, events)


def round_robin(processes, quantum=2):
    """Round Robin with a time quantum (team timeline format).

    Ready queue is FIFO. The front survivor runs for min(quantum, remaining). Survivors that
    ARRIVE while it runs (or exactly when its quantum ends) join the queue BEFORE the survivor
    that was just paused, which then goes to the back. If nobody else is waiting the same
    survivor simply keeps the CPU (blocks are merged and nothing is marked preempted).
    A block is marked preempted only when its survivor still has time left AND another
    survivor takes the CPU next; preempted_by is that survivor.
    """
    if not processes:
        return []
    quantum = max(1, int(quantum))
    order = sorted(range(len(processes)), key=lambda i: (processes[i]['at'], i))
    remaining = {p['id']: p['bt'] for p in processes}
    waiting = [processes[i] for i in order]          # not arrived yet, in arrival order
    queue, timeline, time, done = [], [], 0, 0
    n = len(processes)

    def admit(upto):
        while waiting and waiting[0]['at'] <= upto:
            queue.append(waiting.pop(0))

    def add_block(block_id, start, end):
        if timeline and timeline[-1]['id'] == block_id and timeline[-1]['end'] == start:
            timeline[-1]['end'] = end                 # same survivor continues: one block
        else:
            timeline.append({'id': block_id, 'start': start, 'end': end, 'preempted': False})

    admit(time)
    while done < n:
        if not queue:                                 # CPU idle until the next arrival
            nxt = waiting[0]['at']
            add_block('IDLE', time, nxt)
            time = nxt
            admit(time)
            continue
        p = queue.pop(0)
        run = min(quantum, remaining[p['id']])
        add_block(p['id'], time, time + run)
        time += run
        remaining[p['id']] -= run
        admit(time)                                   # new arrivals go before the paused survivor
        if remaining[p['id']] == 0:
            done += 1
        else:
            queue.append(p)
            if queue[0]['id'] != p['id']:             # someone else is next: this one is preempted
                timeline[-1]['preempted'] = True
                timeline[-1]['preempted_by'] = queue[0]['id']
    return timeline


# ======================= tests (run:  python -m core.preemptive) =======================
# Expected values are hand-traced, not copied from program output.
from core.datasets import get_sample_processes


def _blocks(tl):
    return [(b["id"], b["start"], b["end"]) for b in tl]


def _to_orig(survivors):
    return [{"id": p["id"], "arrival": p["at"], "burst": p["bt"],
             "priority": p["priority"]} for p in survivors]


# ---- SRTF wave: P1(0,8) P2(1,4) P3(2,9) P4(3,5) ----
def test_srtf_timeline_and_flags():
    tl = srtf(get_sample_processes("SRTF"))
    assert _blocks(tl) == [("P1", 0, 1), ("P2", 1, 5), ("P4", 5, 10),
                           ("P1", 10, 17), ("P3", 17, 26)]
    assert tl[0]["preempted"] is True and tl[0]["preempted_by"] == "P2"
    assert [b["preempted"] for b in tl[1:]] == [False] * 4


def test_srtf_metrics():
    from core.metrics import compute_metrics
    s = get_sample_processes("SRTF")
    m = compute_metrics(s, srtf(s))
    assert [r["wt"] for r in m["rows"]] == [9, 0, 15, 2]
    assert [r["rt"] for r in m["rows"]] == [0, 0, 15, 2]     # P1 responded at once
    assert m["avg_wt"] == 6.5 and m["avg_tat"] == 13.0


def test_srtf_with_idle_gap_and_resume():
    assert _blocks(srtf(get_sample_processes("CPU Idle Gaps"))) == [
        ("P1", 0, 2), ("IDLE", 2, 5), ("P2", 5, 6), ("P3", 6, 7), ("P2", 7, 9)]


# ---- Priority wave: P1(0,6,p3) P2(2,4,p1) P3(3,2,p2) P4(4,2,p2) ----
def test_priority_timeline_and_tie():
    tl = priority_preemptive(get_sample_processes("Priority Preemption & Ties"))
    # P2 (p1) preempts P1 at 2; P3/P4 (p2) never preempt P2; then P3 before P4 (earlier arrival)
    assert _blocks(tl) == [("P1", 0, 2), ("P2", 2, 6), ("P3", 6, 8),
                           ("P4", 8, 10), ("P1", 10, 14)]
    assert tl[0]["preempted"] and tl[0]["preempted_by"] == "P2"


def test_priority_metrics():
    from core.metrics import compute_metrics
    s = get_sample_processes("Priority Preemption & Ties")
    m = compute_metrics(s, priority_preemptive(s))
    assert [r["wt"] for r in m["rows"]] == [8, 0, 3, 4]
    assert m["avg_wt"] == 3.75 and m["avg_tat"] == 7.25


# ---- full detail of run_SRTF / run_Priority (events, first_start, ct) ----
def test_run_srtf_events_first_start_and_ct():
    procs, gantt, events = run_SRTF(_to_orig(get_sample_processes("SRTF")))
    assert events == [{"time": 1, "event": "PREEMPT", "paused_id": "P1",
                       "paused_remaining": 7, "started_id": "P2"}]
    assert {p["id"]: (p["first_start"], p["ct"]) for p in procs} == {
        "P1": (0, 17), "P2": (1, 5), "P3": (17, 26), "P4": (5, 10)}
    assert _blocks(gantt) == [("P1", 0, 1), ("P2", 1, 5), ("P4", 5, 10),
                              ("P1", 10, 17), ("P3", 17, 26)]


def test_run_srtf_idle_interval():
    _, gantt, events = run_SRTF(_to_orig(get_sample_processes("CPU Idle Gaps")))
    assert _blocks(gantt) == [("P1", 0, 2), ("IDLE", 2, 5), ("P2", 5, 6),
                              ("P3", 6, 7), ("P2", 7, 9)]
    assert events == [{"time": 6, "event": "PREEMPT", "paused_id": "P2",
                       "paused_remaining": 2, "started_id": "P3"}]


def test_run_Priority_events():
    _, _, events = run_Priority(_to_orig(get_sample_processes("Priority Preemption & Ties")))
    assert events == [{"time": 2, "event": "PREEMPT", "paused_id": "P1",
                       "paused_remaining": 4, "started_id": "P2"}]   # P3/P4 never preempt P2


def test_run_functions_handle_empty():
    assert run_SRTF([]) == ([], [], []) and run_Priority([]) == ([], [], [])


# ---- Priority, non-preemptive version (extra, not part of run_all) ----
def test_priority_non_preemptive_timeline_and_metrics():
    from core.metrics import compute_metrics
    # P1 (p3) is alone at t=0 and cannot be interrupted: P1 0-6, then P2 (p1) 6-10,
    # then P3/P4 tie on priority 2 -> earlier arrival P3 10-12, P4 12-14
    s = get_sample_processes("Priority Preemption & Ties")
    tl = priority_non_preemptive(s)
    assert _blocks(tl) == [("P1", 0, 6), ("P2", 6, 10), ("P3", 10, 12), ("P4", 12, 14)]
    assert not any(b["preempted"] for b in tl)
    m = compute_metrics(s, tl)
    assert [r["wt"] for r in m["rows"]] == [0, 4, 7, 8]
    assert m["avg_wt"] == 4.75 and m["avg_tat"] == 8.25


def test_priority_non_preemptive_idle_and_empty():
    assert _blocks(priority_non_preemptive(get_sample_processes("CPU Idle Gaps"))) == [
        ("P1", 0, 2), ("IDLE", 2, 5), ("P2", 5, 8), ("P3", 8, 9)]
    assert priority_non_preemptive([]) == []
    assert run_Priority_non_preemptive([]) == ([], [], [])


def test_run_Priority_non_preemptive_first_start_and_ct():
    procs, gantt, events = run_Priority_non_preemptive(
        _to_orig(get_sample_processes("Priority Preemption & Ties")))
    assert events == []
    assert {p["id"]: (p["first_start"], p["ct"]) for p in procs} == {
        "P1": (0, 6), "P2": (6, 10), "P3": (10, 12), "P4": (12, 14)}

# ---- Round Robin (hand-traced) ----
# Proposal Default P1(0,5) P2(2,3) P3(3,7) P4(5,2), quantum 2:
#   t0 queue[P1]: P1 0-2 (P2 arrives at 2 -> queue [P2,P1])   P2 2-4 (P3 arrives at 3 -> [P1,P3,P2])
#   P1 4-6 (P4 arrives at 5 -> [P3,P2,P4,P1])   P3 6-8   P2 8-9 done   P4 9-11 done   P1 11-12 done
#   P3 12-14 14-16 16-17 alone in the queue -> one merged block, no preemption
def test_round_robin_proposal_default_quantum_2():
    tl = round_robin(get_sample_processes("Proposal Default"), 2)
    assert _blocks(tl) == [("P1", 0, 2), ("P2", 2, 4), ("P1", 4, 6), ("P3", 6, 8),
                           ("P2", 8, 9), ("P4", 9, 11), ("P1", 11, 12), ("P3", 12, 17)]
    assert [b.get("preempted_by") for b in tl] == ["P2", "P1", "P3", "P2", None, None, None, None]
    assert [b["preempted"] for b in tl] == [True, True, True, True, False, False, False, False]


def test_round_robin_metrics():
    from core.metrics import compute_metrics
    s = get_sample_processes("Proposal Default")
    m = compute_metrics(s, round_robin(s, 2))
    assert [r["ct"] for r in m["rows"]] == [12, 9, 17, 11]
    assert [r["wt"] for r in m["rows"]] == [7, 4, 7, 4]
    assert [r["rt"] for r in m["rows"]] == [0, 0, 3, 4]
    assert m["avg_wt"] == 5.5 and m["avg_tat"] == 9.75


def test_round_robin_arrival_at_quantum_end_goes_before_the_paused_survivor():
    # P2 arrives at exactly t=2, when P1's quantum ends: P2 runs next, P1 goes behind it
    s = [{"id": "P1", "at": 0, "bt": 4, "priority": 1}, {"id": "P2", "at": 2, "bt": 1, "priority": 1}]
    assert _blocks(round_robin(s, 2)) == [("P1", 0, 2), ("P2", 2, 3), ("P1", 3, 5)]


def test_round_robin_idle_gap_and_resume():
    tl = round_robin(get_sample_processes("CPU Idle Gaps"), 2)
    assert _blocks(tl) == [("P1", 0, 2), ("IDLE", 2, 5), ("P2", 5, 7), ("P3", 7, 8), ("P2", 8, 9)]
    assert tl[2]["preempted"] and tl[2]["preempted_by"] == "P3"
    assert not tl[0]["preempted"]                      # P1 finished exactly at its quantum


def test_round_robin_big_quantum_is_fcfs_and_quantum_1_rotates():
    from core.non_preemptive import fcfs
    for wave in ("Proposal Default", "CPU Idle Gaps", "SJF at Tie-Break", "SRTF"):
        s = get_sample_processes(wave)
        assert _blocks(round_robin(s, 100)) == _blocks(fcfs(s)), wave
    a = [{"id": "A", "at": 0, "bt": 2, "priority": 1}, {"id": "B", "at": 0, "bt": 2, "priority": 1}]
    assert _blocks(round_robin(a, 1)) == [("A", 0, 1), ("B", 1, 2), ("A", 2, 3), ("B", 3, 4)]


def test_round_robin_edge_cases():
    assert round_robin([], 2) == []
    one = [{"id": "A", "at": 0, "bt": 5, "priority": 1}]
    assert round_robin(one, 2) == [{"id": "A", "start": 0, "end": 5, "preempted": False}]
    assert _blocks(round_robin(one, 0)) == [("A", 0, 5)]      # quantum below 1 is treated as 1
    s = get_sample_processes("Proposal Default")
    import copy
    before = copy.deepcopy(s)
    round_robin(s, 2)
    assert s == before


if __name__ == "__main__":
    _tests = [f for n, f in sorted(globals().items()) if n.startswith("test_") and callable(f)]
    for _t in _tests:
        _t()
    print("All %d tests passed!" % len(_tests))