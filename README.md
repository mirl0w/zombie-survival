# Zombie Survival (CPU Scheduling Game)

A 2D Pygame game that teaches CPU scheduling. Survivors are **processes**, the rescue team is the **CPU**.
Pick an algorithm, watch the rescue play out step by step, then compare the results.

Algorithms: **FCFS**, **SJF** (non-preemptive), **SRTF**, **Priority (P)** (preemptive), **Priority (NP)** (non-preemptive),
**Round Robin** (time quantum 1-5). For Priority a lower number = more urgent.

## Requirements
- Python 3.10 or newer
- pygame. On Python 3.14 the original `pygame` does not install, use `pygame-ce` (same `import pygame`).

## Install and run
```
pip install -r requirements.txt
python main.py
```
Do not have both `pygame` and `pygame-ce` installed. If you do: `pip uninstall pygame`.

Each screen can also be tried on its own:
```
python -m ui.simulation [FCFS|SJF|SRTF|PRIORITY|PRIORITY_NP|RR]
python -m ui.results    [FCFS|SJF|SRTF|PRIORITY|PRIORITY_NP|RR]
```

## Run the tests
There is no separate tests folder: every file keeps its own tests at the bottom and checks itself.
Run each one from the repo root, it prints `All N tests passed!`:
```
python -m core.datasets
python -m core.non_preemptive          (add "demo" to also print the timelines)
python -m core.preemptive
python -m core.metrics
python -m ui.replay
python -m ui.results_data
```
All at once (PowerShell):
```
foreach ($m in "core.datasets","core.non_preemptive","core.preemptive","core.metrics","ui.replay","ui.results_data") { python -m $m }
```

## How to play
1. **Start** -> **Mission Setup**: add, edit or delete survivors (ID, Arrival Time, Burst Time, Priority) or load a sample wave.
   Invalid input (negative times, burst 0, duplicate IDs, non-numbers) is rejected with a clear message.
2. Choose an algorithm and press **Run**.
3. **Simulation**: the rescue team saves survivors; the Rescue Queue, status badges and Gantt chart update live.
   Preemptions are flagged in red and idle CPU gaps in grey. Play/pause, speed and restart are available.
   **Zombies:** every survivor comes with a zombie. It appears when the survivor arrives (AT), walks toward the
   survivor only while that survivor is waiting, freezes while the rescue team is rescuing them, and disappears
   once they are saved. Nothing is timed by hand: it is all derived from the schedule, so every algorithm
   produces its own zombie movement.
4. **Results**: per-survivor table (CT, TAT, WT, RT), final Gantt chart, and a side-by-side comparison of
   Average WT and Average TAT for all six algorithms (best highlighted). Switch algorithm on the same data.

## Formulas
| Metric | Formula |
|---|---|
| Completion time (CT) | end of the survivor's last Gantt block |
| Turnaround time (TAT) | CT - AT |
| Waiting time (WT) | TAT - BT |
| Response time (RT) | first start - AT |

Averages keep full precision and are rounded to 2 decimals only when displayed.

### Tie-breaking
1. best key: earliest arrival (FCFS), shortest burst (SJF), shortest remaining time (SRTF), lowest priority number (Priority P / NP), front of the ready queue (Round Robin)
2. earlier arrival time
3. earlier position in the input list

(In SRTF and Priority a tie is resolved by the arrival time and input order; a survivor that arrived earlier is never
switched out for a later arrival with an equal key.)

### Round Robin rules
- The ready queue is FIFO. The front survivor runs for `min(quantum, remaining time)`.
- A survivor who arrives while another runs, or exactly when its quantum ends, is queued BEFORE the survivor that was just paused.
- A survivor that still has time left goes to the back of the queue; if it is the only one waiting it keeps the CPU (one merged block, not preempted).
- The quantum (1 to 5, default 2) is chosen on the Setup screen and only affects Round Robin.

## Project structure
```
main.py                      entry point
core/                        backend, no pygame
    data_contract.py         the shared data format (read this first)
    datasets.py              built-in sample waves
    non_preemptive.py        fcfs, sjf
    preemptive.py            run_SRTF, run_Priority, run_Priority_non_preemptive (+ srtf, priority_preemptive,
                             priority_non_preemptive wrappers) and round_robin(processes, quantum)
    metrics.py               compute_metrics, run_all
ui/                          Pygame screens
    app.py                   app shell, screen flow, shared AppState
    mission_setup.py         setup screen
    simulation.py + replay.py   simulation screen, replay logic and zombie timing
    results.py + results_data.py   results screen and its table data
docs/                        report, slides, demo link
```

## Data format
- Survivor: `{"id": "P1", "at": 0, "bt": 5, "priority": 2}`
- Gantt block: `{"id": "P1", "start": 0, "end": 2, "preempted": True, "preempted_by": "P2"}` (`"IDLE"` = idle CPU)
- The UI never schedules; it calls `core.metrics.run_all(survivors)` and replays the timeline.
  `run_all` returns `(timelines, metrics, best)`; screens read them from `AppState.results`, `.reports`, `.best`.

## Team workflow
1. One GitHub Issue per task.
2. `git pull`, then a branch per task (for example `m3-setup-ui`).
3. Run the module checks (see *Run the tests*), they must all pass before pushing.
4. Open a Pull Request (`Closes #<issue>`), another member reviews, then merge into `main`.

## Team
| Member | Part |
|---|---|
| 1 | Non-preemptive logic, datasets, tests |
| 2 | Preemptive logic, metrics engine |
| 3 | App shell, Mission Setup |
| 4 | Simulation screen |
| 5 | Results screen, integration, report, demo |