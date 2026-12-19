"""Table data for the Results screen (owner: Member 5). NO pygame in this file.

Input comes from core.metrics.run_all:
    reports[alg] = {"rows": [ {"id","at","bt","priority","ct","tat","wt","rt"}, ... ],
                    "avg_wt": float, "avg_tat": float}
    best = {"avg_wt": [algorithms with the lowest Avg WT], "avg_tat": [... lowest Avg TAT]}
Averages keep full precision in the backend; they are rounded to 2 decimals ONLY here, for display.
"""

from core.data_contract import ALGORITHMS, LABELS

SURVIVOR_HEADER = ["ID", "AT", "BT", "Priority", "CT", "TAT", "WT", "RT"]
COMPARISON_HEADER = ["Algorithm", "Avg WT", "Avg TAT"]


def fmt(value):
    """Two decimals for display, e.g. 4.5 -> '4.50'."""
    return "%.2f" % value


def survivor_table(report):
    """Per-survivor table for ONE algorithm: (header, rows, average_row), all strings."""
    rows = [[r["id"], r["at"], r["bt"], r["priority"], r["ct"], r["tat"], r["wt"], r["rt"]]
            for r in report["rows"]]
    rows = [[str(c) for c in row] for row in rows]
    average = ["Average", "", "", "", "", fmt(report["avg_tat"]), fmt(report["avg_wt"]), ""]
    return SURVIVOR_HEADER, rows, average


def comparison_table(reports, best):
    """One entry per algorithm for the side-by-side comparison:
    [{"algorithm", "label", "avg_wt", "avg_tat", "best_wt": bool, "best_tat": bool}, ...]
    Ties: every tied algorithm is flagged best."""
    out = []
    for name in ALGORITHMS:
        if name not in reports:
            continue
        out.append({
            "algorithm": name,
            "label": LABELS[name],
            "avg_wt": fmt(reports[name]["avg_wt"]),
            "avg_tat": fmt(reports[name]["avg_tat"]),
            "best_wt": name in best.get("avg_wt", []),
            "best_tat": name in best.get("avg_tat", []),
        })
    return out


# ======================= tests (run:  python -m ui.results_data) =======================
# Expected values come from the proposal example ("Proposal Default"), hand-calculated:
#   FCFS avg WT 4.50 / TAT 8.75      SJF avg WT 3.00 / TAT 7.25
#   SJF per survivor: P1 CT5 TAT5 WT0 RT0 | P2 CT10 TAT8 WT5 RT5 | P3 CT17 TAT14 WT7 RT7 | P4 CT7 TAT2 WT0 RT0
def _data():
    from core.datasets import get_sample_processes
    from core.metrics import run_all
    _, reports, best = run_all(get_sample_processes("Proposal Default"))
    return reports, best


def test_fmt_rounds_for_display_only():
    assert fmt(4.5) == "4.50" and fmt(7.25) == "7.25" and fmt(10 / 3) == "3.33"


def test_survivor_table_for_sjf():
    reports, _ = _data()
    header, rows, avg = survivor_table(reports["SJF"])
    assert header == ["ID", "AT", "BT", "Priority", "CT", "TAT", "WT", "RT"]
    assert rows == [["P1", "0", "5", "2", "5", "5", "0", "0"],
                    ["P2", "2", "3", "1", "10", "8", "5", "5"],
                    ["P3", "3", "7", "3", "17", "14", "7", "7"],
                    ["P4", "5", "2", "1", "7", "2", "0", "0"]]
    assert avg[0] == "Average" and avg[5] == "7.25" and avg[6] == "3.00"


def test_comparison_table_values_and_best_flags():
    reports, best = _data()
    rows = comparison_table(reports, best)
    table = {r["algorithm"]: r for r in rows}
    assert [r["algorithm"] for r in rows] == ALGORITHMS
    assert (table["FCFS"]["avg_wt"], table["FCFS"]["avg_tat"]) == ("4.50", "8.75")
    assert (table["SJF"]["avg_wt"], table["SJF"]["avg_tat"]) == ("3.00", "7.25")
    assert not table["FCFS"]["best_wt"] and not table["FCFS"]["best_tat"]
    for name in ("SJF", "SRTF", "PRIORITY"):             # these three tie on this data
        assert table[name]["best_wt"] and table[name]["best_tat"]


def test_all_six_algorithms_are_listed_with_labels():
    reports, best = _data()
    rows = comparison_table(reports, best)
    assert [r["algorithm"] for r in rows] == ["FCFS", "SJF", "SRTF", "PRIORITY", "PRIORITY_NP", "RR"]
    assert [r["label"] for r in rows] == ["FCFS", "SJF", "SRTF", "Priority (P)", "Priority (NP)",
                                          "Round Robin"]
    table = {r["algorithm"]: r for r in rows}
    assert (table["RR"]["avg_wt"], table["RR"]["avg_tat"]) == ("5.50", "9.75")        # hand-traced
    assert (table["PRIORITY_NP"]["avg_wt"], table["PRIORITY_NP"]["avg_tat"]) == ("3.25", "7.50")
    assert not table["RR"]["best_wt"] and not table["PRIORITY_NP"]["best_wt"]


def test_missing_algorithm_and_empty_best_do_not_crash():
    reports, _ = _data()
    table = comparison_table({"FCFS": reports["FCFS"]}, {})
    assert len(table) == 1 and not table[0]["best_wt"]

if __name__ == "__main__":
    _tests = [f for n, f in sorted(globals().items()) if n.startswith("test_") and callable(f)]
    for _t in _tests:
        _t()
    print("All %d tests passed!" % len(_tests))