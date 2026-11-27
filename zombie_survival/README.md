# Zombie Survival (CPU Scheduling Game)

Survivors = processes, Rescue team = CPU. Algorithms: FCFS, SJF, SRTF, Priority (preemptive).

## Run
```
pip install -r requirements.txt
python main.py
python -m pytest -q        # tests
```

## Structure
| File | Owner |
|---|---|
| data_contract.py, schedulers_nonpreemptive.py, datasets.py, tests/ | Member 1 |
| schedulers_preemptive.py, metrics.py | Member 2 |
| ui/app.py, ui/mission_setup.py, ui/validation.py | Member 3 |
| ui/simulation.py | Member 4 |
| ui/results.py, README, report, demo, slides | Member 5 |

## Rules
- UI never computes schedules; it only calls `metrics.run_all` and replays the timeline.
- Change `data_contract.py` only after telling everyone.
