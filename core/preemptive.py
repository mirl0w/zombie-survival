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

if __name__ == "__main__":
    _tests = [f for n, f in sorted(globals().items()) if n.startswith("test_") and callable(f)]
    for _t in _tests:
        _t()
    print("All %d tests passed!" % len(_tests))