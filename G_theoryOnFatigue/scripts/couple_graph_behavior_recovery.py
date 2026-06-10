from __future__ import annotations

import csv
import math
import statistics
from pathlib import Path

import numpy as np
from scipy import stats


PROJECT_DIR = Path(__file__).resolve().parents[1]
ROOT_DIR = PROJECT_DIR.parent
PROCESSED_DIR = PROJECT_DIR / "data" / "processed"
GRAPH_DELTAS = PROCESSED_DIR / "debiased_wpli_subject_common_graph_paired_subject_deltas.csv"
BEHAVIOR_DELTAS = ROOT_DIR / "Analysis" / "01_behavior" / "data" / "behavior_recovery_deltas.csv"


RT_METRICS = [
    "pvt_rt_median_delta_ms",
    "pvt_rt_mean_delta_ms",
    "nback_rt_median_delta_ms",
    "nback_rt_mean_delta_ms",
    "stroop_rt_median_delta_ms",
    "stroop_rt_mean_delta_ms",
]

ACC_METRICS = [
    "pvt_acc_delta_pct",
    "nback_acc_delta_pct",
    "stroop_acc_delta_pct",
]

STABLE_ALPHA_METRICS = {
    "global_efficiency": -1.0,
    "local_efficiency": -1.0,
    "node_strength_mean": -1.0,
    "characteristic_path_length": 1.0,
}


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
        if value is None or str(value).strip() == "":
            return math.nan
        return float(value)
    except (TypeError, ValueError):
        return math.nan


def zscore(values: list[float]) -> list[float]:
    clean = [value for value in values if math.isfinite(value)]
    if len(clean) < 2:
        return [math.nan for _ in values]
    mu = statistics.fmean(clean)
    sd = statistics.stdev(clean)
    if sd == 0:
        return [math.nan for _ in values]
    return [(value - mu) / sd if math.isfinite(value) else math.nan for value in values]


def corr(x: list[float], y: list[float]) -> tuple[int, float, float, float, float]:
    pairs = [(a, b) for a, b in zip(x, y) if math.isfinite(a) and math.isfinite(b)]
    if len(pairs) < 3:
        return len(pairs), math.nan, math.nan, math.nan, math.nan
    xs = [a for a, _ in pairs]
    ys = [b for _, b in pairs]
    pearson = stats.pearsonr(xs, ys)
    spearman = stats.spearmanr(xs, ys)
    return (
        len(pairs),
        float(pearson.statistic),
        float(pearson.pvalue),
        float(spearman.statistic),
        float(spearman.pvalue),
    )


def paired_behavior_advantages(rows: list[dict[str, str]], subjects: list[str]) -> list[dict[str, object]]:
    by_key = {(row["subject"], row["condition"]): row for row in rows}
    out_rows = []
    for subject in subjects:
        rest = by_key.get((subject, "rest"))
        exercise = by_key.get((subject, "exercise"))
        if rest is None or exercise is None:
            continue
        out = {"subject": subject}
        for metric in RT_METRICS:
            rest_delta = to_float(rest.get(metric))
            exercise_delta = to_float(exercise.get(metric))
            out[f"{metric}_exercise_advantage"] = rest_delta - exercise_delta
        for metric in ACC_METRICS:
            rest_delta = to_float(rest.get(metric))
            exercise_delta = to_float(exercise.get(metric))
            out[f"{metric}_exercise_advantage"] = exercise_delta - rest_delta
        out_rows.append(out)

    add_composites(out_rows)
    return out_rows


def add_composites(rows: list[dict[str, object]]) -> None:
    for family, metrics in [
        ("rt", RT_METRICS),
        ("acc", ACC_METRICS),
    ]:
        z_columns = {}
        for metric in metrics:
            column = f"{metric}_exercise_advantage"
            values = [to_float(row.get(column)) for row in rows]
            z_columns[column] = zscore(values)
        for idx, row in enumerate(rows):
            z_values = [values[idx] for values in z_columns.values()]
            z_values = [value for value in z_values if math.isfinite(value)]
            row[f"{family}_composite_exercise_advantage_z"] = (
                statistics.fmean(z_values) if z_values else math.nan
            )


def graph_subject_table(rows: list[dict[str, str]]) -> list[dict[str, object]]:
    subjects = sorted({row["subject"] for row in rows})
    densities = sorted({row["density"] for row in rows}, key=to_float)
    by_key = {
        (row["subject"], row["band"], row["density"], row["metric_name"]): to_float(row["metric_delta"])
        for row in rows
    }
    out_rows = []
    for subject in subjects:
        for density in densities:
            out = {
                "subject": subject,
                "band": "alpha",
                "method": "debiased_wpli",
                "density": density,
            }
            shifted_metrics = {}
            for metric, sign in STABLE_ALPHA_METRICS.items():
                delta = by_key.get((subject, "alpha", density, metric), math.nan)
                out[f"{metric}_delta"] = delta
                shifted_metrics[metric] = sign * delta if math.isfinite(delta) else math.nan
            out.update(build_graph_shift_score(subject, density, shifted_metrics))
            out_rows.append(out)
    return out_rows


def build_graph_shift_score(subject: str, density: str, shifted_metrics: dict[str, float]) -> dict[str, float]:
    return {
        "alpha_graph_shift_score_raw": statistics.fmean(
            [value for value in shifted_metrics.values() if math.isfinite(value)]
        )
        if any(math.isfinite(value) for value in shifted_metrics.values())
        else math.nan
    }


def add_shift_score_z(rows: list[dict[str, object]]) -> None:
    densities = sorted({row["density"] for row in rows}, key=to_float)
    for density in densities:
        subset = [row for row in rows if row["density"] == density]
        metric_z = {}
        for metric, sign in STABLE_ALPHA_METRICS.items():
            column = f"{metric}_delta"
            metric_z[metric] = zscore([sign * to_float(row.get(column)) for row in subset])
        for idx, row in enumerate(subset):
            values = [metric_z[metric][idx] for metric in STABLE_ALPHA_METRICS]
            values = [value for value in values if math.isfinite(value)]
            row["alpha_graph_shift_score_z"] = statistics.fmean(values) if values else math.nan


def build_correlation_rows(
    graph_rows: list[dict[str, object]],
    behavior_rows: list[dict[str, object]],
) -> list[dict[str, object]]:
    behavior_by_subject = {row["subject"]: row for row in behavior_rows}
    behavior_columns = [
        f"{metric}_exercise_advantage" for metric in RT_METRICS + ACC_METRICS
    ] + [
        "rt_composite_exercise_advantage_z",
        "acc_composite_exercise_advantage_z",
    ]
    graph_columns = [
        f"{metric}_delta" for metric in STABLE_ALPHA_METRICS
    ] + [
        "alpha_graph_shift_score_raw",
        "alpha_graph_shift_score_z",
    ]

    rows = []
    densities = sorted({row["density"] for row in graph_rows}, key=to_float)
    for density in densities:
        subset = [row for row in graph_rows if row["density"] == density]
        subjects = [row["subject"] for row in subset]
        for graph_column in graph_columns:
            graph_values = [to_float(row.get(graph_column)) for row in subset]
            for behavior_column in behavior_columns:
                behavior_values = [
                    to_float(behavior_by_subject.get(subject, {}).get(behavior_column))
                    for subject in subjects
                ]
                n, pearson_r, pearson_p, spearman_r, spearman_p = corr(graph_values, behavior_values)
                rows.append(
                    {
                        "density": density,
                        "graph_feature": graph_column,
                        "behavior_feature": behavior_column,
                        "paired_n": n,
                        "pearson_r": pearson_r,
                        "pearson_p": pearson_p,
                        "spearman_r": spearman_r,
                        "spearman_p": spearman_p,
                        "interpretation_note": "Positive behavior values mean exercise recovered more than rest.",
                    }
                )
    rows.sort(key=lambda row: (to_float(row["density"]), -abs(to_float(row["spearman_r"]))))
    return rows


def build_subject_merged(graph_rows: list[dict[str, object]], behavior_rows: list[dict[str, object]]) -> list[dict[str, object]]:
    behavior_by_subject = {row["subject"]: row for row in behavior_rows}
    merged = []
    for graph_row in graph_rows:
        behavior = behavior_by_subject.get(graph_row["subject"], {})
        merged.append({**graph_row, **{k: v for k, v in behavior.items() if k != "subject"}})
    return merged


def fmt(value: object, digits: int = 3) -> str:
    number = to_float(value)
    return f"{number:.{digits}f}" if math.isfinite(number) else "NA"


def write_summary(corr_rows: list[dict[str, object]], merged_rows: list[dict[str, object]]) -> None:
    primary = [
        row
        for row in corr_rows
        if row["density"] == "0.2"
        and row["graph_feature"] == "alpha_graph_shift_score_z"
    ]
    primary.sort(key=lambda row: -abs(to_float(row["spearman_r"])))
    top_any = [
        row
        for row in corr_rows
        if row["graph_feature"] in {
            "alpha_graph_shift_score_z",
            "global_efficiency_delta",
            "local_efficiency_delta",
            "node_strength_mean_delta",
            "characteristic_path_length_delta",
        }
    ]
    top_any.sort(key=lambda row: -abs(to_float(row["spearman_r"])))

    lines = [
        "# Graph-Behavior Coupling Summary",
        "",
        "This analysis links fixed-node `debiased_wPLI` alpha graph deltas with behavioral recovery advantages.",
        "",
        "Behavior definition:",
        "",
        "- RT advantage = rest R3->R4 RT delta minus exercise R3->R4 RT delta.",
        "- Accuracy advantage = exercise R3->R4 accuracy delta minus rest R3->R4 accuracy delta.",
        "- Positive values mean exercise recovered more than rest.",
        "",
        "Graph shift score:",
        "",
        "- Larger score means stronger alpha graph shift in the direction observed in sensitivity analyses: lower global/local efficiency and node strength, higher characteristic path length.",
        "",
        "## Primary Density 0.20: Alpha Graph Shift Score",
        "",
        "| Behavior feature | N | Spearman r | Spearman p | Pearson r |",
        "| --- | --- | --- | --- | --- |",
    ]
    for row in primary:
        lines.append(
            f"| {row['behavior_feature']} | {row['paired_n']} | {fmt(row['spearman_r'])} | "
            f"{fmt(row['spearman_p'])} | {fmt(row['pearson_r'])} |"
        )
    lines.extend(
        [
            "",
            "## Strongest Exploratory Couplings",
            "",
            "| Density | Graph feature | Behavior feature | N | Spearman r | Spearman p | Pearson r |",
            "| --- | --- | --- | --- | --- | --- | --- |",
        ]
    )
    for row in top_any[:16]:
        lines.append(
            f"| {row['density']} | {row['graph_feature']} | {row['behavior_feature']} | "
            f"{row['paired_n']} | {fmt(row['spearman_r'])} | {fmt(row['spearman_p'])} | "
            f"{fmt(row['pearson_r'])} |"
        )
    lines.extend(
        [
            "",
            "## Interpretation Boundary",
            "",
            "The paired sample is only `n=5`, so correlations are descriptive ranking signals, not inferential evidence. Treat large coefficients as hypotheses for the next data collection or sensitivity checks.",
        ]
    )
    (PROCESSED_DIR / "graph_behavior_coupling_summary.md").write_text(
        "\n".join(lines),
        encoding="utf-8-sig",
    )


def main() -> None:
    graph_raw = read_csv(GRAPH_DELTAS)
    subjects = sorted({row["subject"] for row in graph_raw})
    behavior_rows = paired_behavior_advantages(read_csv(BEHAVIOR_DELTAS), subjects)
    graph_rows = graph_subject_table(graph_raw)
    add_shift_score_z(graph_rows)
    merged_rows = build_subject_merged(graph_rows, behavior_rows)
    corr_rows = build_correlation_rows(graph_rows, behavior_rows)

    write_csv(PROCESSED_DIR / "graph_behavior_subject_table.csv", merged_rows)
    write_csv(PROCESSED_DIR / "graph_behavior_correlations.csv", corr_rows)
    write_summary(corr_rows, merged_rows)


if __name__ == "__main__":
    main()

