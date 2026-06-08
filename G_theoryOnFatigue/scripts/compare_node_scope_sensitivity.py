from __future__ import annotations

import csv
import math
from pathlib import Path


PROJECT_DIR = Path(__file__).resolve().parents[1]
PROCESSED_DIR = PROJECT_DIR / "data" / "processed"


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def write_csv(path: Path, rows: list[dict[str, object]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = list(rows[0].keys()) if rows else []
    with path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def to_float(value: object) -> float:
    try:
        return float(value)
    except (TypeError, ValueError):
        return math.nan


def sign(value: float) -> str:
    if not math.isfinite(value):
        return "not_available"
    if value > 0:
        return "positive"
    if value < 0:
        return "negative"
    return "zero"


def compare_graph(method: str) -> list[dict[str, object]]:
    variable = read_csv(PROCESSED_DIR / f"{method}_graph_paired_group_summary.csv")
    fixed = read_csv(PROCESSED_DIR / f"{method}_subject_common_graph_paired_group_summary.csv")
    fixed_by_key = {
        (row["band"], row["density"], row["metric_name"]): row
        for row in fixed
    }
    rows = []
    for var in variable:
        key = (var["band"], var["density"], var["metric_name"])
        fix = fixed_by_key.get(key)
        if fix is None:
            continue
        variable_delta = to_float(var["delta_mean"])
        fixed_delta = to_float(fix["delta_mean"])
        rows.append(
            {
                "method": method,
                "band": var["band"],
                "density": var["density"],
                "metric_name": var["metric_name"],
                "variable_delta_mean": variable_delta,
                "fixed_delta_mean": fixed_delta,
                "delta_difference_fixed_minus_variable": fixed_delta - variable_delta,
                "same_direction": sign(variable_delta) == sign(fixed_delta),
                "variable_higher_n": var["exercise_higher_n"],
                "variable_lower_n": var["exercise_lower_n"],
                "fixed_higher_n": fix["exercise_higher_n"],
                "fixed_lower_n": fix["exercise_lower_n"],
            }
        )
    return rows


def compare_roi(method: str) -> list[dict[str, object]]:
    variable = read_csv(PROCESSED_DIR / f"{method}_roi_paired_group_summary.csv")
    fixed = read_csv(PROCESSED_DIR / f"{method}_subject_common_roi_paired_group_summary.csv")
    fixed_by_key = {
        (row["band"], row["roi_i"], row["roi_j"]): row
        for row in fixed
    }
    rows = []
    for var in variable:
        key = (var["band"], var["roi_i"], var["roi_j"])
        fix = fixed_by_key.get(key)
        if fix is None:
            continue
        variable_delta = to_float(var["delta_mean"])
        fixed_delta = to_float(fix["delta_mean"])
        rows.append(
            {
                "method": method,
                "band": var["band"],
                "roi_i": var["roi_i"],
                "roi_j": var["roi_j"],
                "variable_delta_mean": variable_delta,
                "fixed_delta_mean": fixed_delta,
                "delta_difference_fixed_minus_variable": fixed_delta - variable_delta,
                "same_direction": sign(variable_delta) == sign(fixed_delta),
                "variable_higher_n": var["exercise_higher_n"],
                "variable_lower_n": var["exercise_lower_n"],
                "fixed_higher_n": fix["exercise_higher_n"],
                "fixed_lower_n": fix["exercise_lower_n"],
            }
        )
    return rows


def fmt(value: object, digits: int = 5) -> str:
    number = to_float(value)
    return f"{number:.{digits}f}" if math.isfinite(number) else "NA"


def write_summary(graph_rows: list[dict[str, object]], roi_rows: list[dict[str, object]]) -> None:
    key_graph = [
        row
        for row in graph_rows
        if row["band"] == "alpha"
        and row["metric_name"]
        in {
            "global_efficiency",
            "local_efficiency",
            "node_strength_mean",
            "characteristic_path_length",
            "clustering_coefficient",
        }
    ]
    key_graph.sort(key=lambda row: (row["method"], row["metric_name"]))

    key_roi = [
        row
        for row in roi_rows
        if (row["band"], row["roi_i"], row["roi_j"])
        in {
            ("alpha", "frontal", "parieto_occipital"),
            ("alpha", "central", "parieto_occipital"),
            ("alpha", "frontal", "central"),
            ("theta", "frontal", "parieto_occipital"),
            ("theta", "central", "parieto_occipital"),
        }
    ]
    key_roi.sort(key=lambda row: (row["method"], row["band"], row["roi_i"], row["roi_j"]))

    lines = [
        "# Node-Scope Sensitivity Summary",
        "",
        "This compares the first variable-node graph run with the subject-common fixed-node sensitivity run.",
        "",
        "## Fixed-Node Rule",
        "",
        "For each paired subject, the fixed-node run used the common channel list across exercise/rest and removed every channel that was marked bad in any clean epoch for that subject.",
        "",
        "## Alpha Graph Metric Comparison",
        "",
        "| Method | Metric | Variable delta | Fixed delta | Same direction | Variable H/L | Fixed H/L |",
        "| --- | --- | --- | --- | --- | --- | --- |",
    ]
    for row in key_graph:
        lines.append(
            f"| {row['method']} | {row['metric_name']} | {fmt(row['variable_delta_mean'])} | "
            f"{fmt(row['fixed_delta_mean'])} | {row['same_direction']} | "
            f"{row['variable_higher_n']}/{row['variable_lower_n']} | "
            f"{row['fixed_higher_n']}/{row['fixed_lower_n']} |"
        )
    lines.extend(
        [
            "",
            "## Key ROI Edge Comparison",
            "",
            "| Method | Band | ROI edge | Variable delta | Fixed delta | Same direction | Variable H/L | Fixed H/L |",
            "| --- | --- | --- | --- | --- | --- | --- | --- |",
        ]
    )
    for row in key_roi:
        lines.append(
            f"| {row['method']} | {row['band']} | {row['roi_i']} - {row['roi_j']} | "
            f"{fmt(row['variable_delta_mean'])} | {fmt(row['fixed_delta_mean'])} | "
            f"{row['same_direction']} | {row['variable_higher_n']}/{row['variable_lower_n']} | "
            f"{row['fixed_higher_n']}/{row['fixed_lower_n']} |"
        )
    lines.extend(
        [
            "",
            "## Interpretation",
            "",
            "- Alpha global efficiency, local efficiency, node strength, and characteristic path length keep the same direction after fixing the node set.",
            "- Alpha ROI edge deltas weaken under the conservative fixed-node rule, so ROI-edge claims should be made cautiously.",
            "- Theta frontal-parieto-occipital connectivity remains lower after exercise in ordinary wPLI, but is less stable in debiased wPLI fixed-node output.",
            "- The graph-level alpha result is more robust than the individual ROI-edge result.",
        ]
    )
    (PROCESSED_DIR / "node_scope_sensitivity_summary.md").write_text("\n".join(lines), encoding="utf-8-sig")


def main() -> None:
    graph_rows = []
    roi_rows = []
    for method in ["debiased_wpli", "wpli"]:
        graph_rows.extend(compare_graph(method))
        roi_rows.extend(compare_roi(method))
    write_csv(PROCESSED_DIR / "node_scope_sensitivity_graph_comparison.csv", graph_rows)
    write_csv(PROCESSED_DIR / "node_scope_sensitivity_roi_comparison.csv", roi_rows)
    write_summary(graph_rows, roi_rows)


if __name__ == "__main__":
    main()
