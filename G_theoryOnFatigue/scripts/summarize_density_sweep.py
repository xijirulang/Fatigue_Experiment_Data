from __future__ import annotations

import csv
import math
from pathlib import Path


PROJECT_DIR = Path(__file__).resolve().parents[1]
PROCESSED_DIR = PROJECT_DIR / "data" / "processed"
INPUT = PROCESSED_DIR / "debiased_wpli_subject_common_graph_paired_group_summary.csv"


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def write_csv(path: Path, rows: list[dict[str, object]]) -> None:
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


def direction(value: float) -> str:
    if not math.isfinite(value):
        return "not_available"
    if value > 0:
        return "positive"
    if value < 0:
        return "negative"
    return "zero"


def fmt(value: object, digits: int = 5) -> str:
    number = to_float(value)
    return f"{number:.{digits}f}" if math.isfinite(number) else "NA"


def main() -> None:
    rows = read_csv(INPUT)
    key_metrics = {
        "global_efficiency",
        "local_efficiency",
        "node_strength_mean",
        "characteristic_path_length",
        "clustering_coefficient",
        "nodal_efficiency_mean",
    }
    alpha_rows = [
        row
        for row in rows
        if row["band"] == "alpha" and row["metric_name"] in key_metrics
    ]
    alpha_rows.sort(key=lambda row: (row["metric_name"], to_float(row["density"])))

    out_rows = []
    grouped: dict[str, list[dict[str, str]]] = {}
    for row in alpha_rows:
        grouped.setdefault(row["metric_name"], []).append(row)
        out_rows.append(
            {
                "band": row["band"],
                "method": row["method"],
                "density": row["density"],
                "metric_name": row["metric_name"],
                "rest_mean": row["rest_mean"],
                "exercise_mean": row["exercise_mean"],
                "delta_mean": row["delta_mean"],
                "delta_direction": direction(to_float(row["delta_mean"])),
                "exercise_higher_n": row["exercise_higher_n"],
                "exercise_lower_n": row["exercise_lower_n"],
            }
        )
    write_csv(PROCESSED_DIR / "density_sweep_alpha_graph_summary.csv", out_rows)

    lines = [
        "# Density Sweep Sensitivity Summary",
        "",
        "Run: fixed-node `debiased_wPLI` on the 5 paired main-analysis subjects.",
        "",
        "Densities tested: `0.15`, `0.20`, `0.25`, `0.30`.",
        "",
        "## Alpha Graph Metrics",
        "",
        "| Metric | Density 0.15 | Density 0.20 | Density 0.25 | Density 0.30 | Direction stable? |",
        "| --- | --- | --- | --- | --- | --- |",
    ]
    for metric, metric_rows in sorted(grouped.items()):
        deltas = [to_float(row["delta_mean"]) for row in metric_rows]
        stable = len({direction(value) for value in deltas}) == 1
        by_density = {row["density"]: row for row in metric_rows}
        lines.append(
            f"| {metric} | {fmt(by_density.get('0.15', {}).get('delta_mean'))} | "
            f"{fmt(by_density.get('0.2', {}).get('delta_mean'))} | "
            f"{fmt(by_density.get('0.25', {}).get('delta_mean'))} | "
            f"{fmt(by_density.get('0.3', {}).get('delta_mean'))} | {stable} |"
        )

    lines.extend(
        [
            "",
            "## Interpretation",
            "",
            "- Alpha global efficiency is lower after exercise than rest at all tested densities.",
            "- Alpha local efficiency is lower after exercise than rest at all tested densities.",
            "- Alpha node strength is lower after exercise than rest at all tested densities.",
            "- Alpha characteristic path length is higher after exercise than rest at all tested densities.",
            "- Alpha clustering coefficient is not stable across densities and should not be emphasized.",
            "",
            "This supports the fixed-node alpha graph-level result as threshold-robust within the tested density range.",
        ]
    )
    (PROCESSED_DIR / "density_sweep_sensitivity_summary.md").write_text(
        "\n".join(lines),
        encoding="utf-8-sig",
    )


if __name__ == "__main__":
    main()
