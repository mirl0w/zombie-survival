def fcfs(processes: list[dict]) -> list[dict]:
    if not processes:
        return []

    ordered = sorted(processes, key=lambda p: p["at"])
    timeline = []
    time = 0

    for p in ordered:
        # Check for CPU idle gap
        if time < p["at"]:
            timeline.append({
                "id": "IDLE",
                "start": time,
                "end": p["at"],
                "preempted": False,
            })
            time = p["at"]

        start = time
        end = time + p["bt"]
        timeline.append({
            "id": p["id"],
            "start": start,
            "end": end,
            "preempted": False,
        })
        time = end
    return timeline



def sjf(processes: list[dict]) -> list[dict]:
    if not processes:
        return []

    n = len(processes)
    finished = [False] * n  
    done = 0
    time = 0
    timeline = []

    while done < n:
        ready= [
            i for i in range(n)
            if not finished[i] and processes[i]["at"] <= time
        ]

        if not ready:
            next_at = min(
                processes[i]["at"] for i in range(n) if not finished[i]
            )
            timeline.append({
                "id": "IDLE",
                "start": time,
                "end": next_at,
                "preempted": False,
            })
            time = next_at
            continue

        #Pick shortest bt, earliest at & original order
        best = min(
            ready,
            key=lambda i: (processes[i]["bt"], processes[i]["at"], i),
        )

        start = time
        end = time + processes[best]["bt"]
        timeline.append({
            "id": processes[best]["id"],
            "start": start,
            "end": end,
            "preempted": False,
        })
        time = end
        finished[best] = True
        done += 1

    return timeline

#test 
if __name__ == "__main__":
    from datasets import get_sample_processes
   
    print(" FCFS for Proposal Default Case ")
    for block in fcfs(get_sample_processes("Proposal Default")):
        print(" ", block)

    print("\n  FCFS for CPU Idle Gaps Case ")
    for block in fcfs(get_sample_processes("CPU Idle Gaps")):
        print(" ", block)

    print("\n SJF for Proposal Default Case ")
    for block in sjf(get_sample_processes("Proposal Default")):
        print(" ", block)

    print("\n SJF for at Tie-Break ")
    for block in sjf(get_sample_processes("SJF at Tie-Break")):
        print(" ", block)



