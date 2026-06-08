from __future__ import annotations

import csv
import math
import statistics
import tomllib
from collections import defaultdict
from pathlib import Path


CONFIG_PATH = Path(__file__).resolve().parents[1] / "configs" / "graph_theory_v1_config.toml"


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def write_csv(path: Path, rows: list[dict[str, object]], fieldnames: list[str] | None = None) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if fieldnames is None:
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
    except ValueError:
        return math.nan


def mean(values: list[float]) -> float:
    clean = [v for v in values if math.isfinite(v)]
    return statistics.fmean(clean) if clean else math.nan


def stdev(values: list[float]) -> float:
    clean = [v for v in values if math.isfinite(v)]
    return statistics.stdev(clean) if len(clean) > 1 else math.nan


def linear_slope(x: list[float], y: list[float]) -> float:
    pairs = [(a, b) for a, b in zip(x, y) if math.isfinite(a) and math.isfinite(b)]
    if len(pairs) < 2:
        return math.nan
    xs = [p[0] for p in pairs]
    ys = [p[1] for p in pairs]
    x_mean = statistics.fmean(xs)
    y_mean = statistics.fmean(ys)
    denom = sum((v - x_mean) ** 2 for v in xs)
    if denom == 0:
        return math.nan
    return sum((a - x_mean) * (b - y_mean) for a, b in pairs) / denom


def pearson(x: list[float], y: list[float]) -> float:
    pairs = [(a, b) for a, b in zip(x, y) if math.isfinite(a) and math.isfinite(b)]
    if len(pairs) < 3:
        return math.nan
    xs = [p[0] for p in pairs]
    ys = [p[1] for p in pairs]
    x_mean = statistics.fmean(xs)
    y_mean = statistics.fmean(ys)
    x_ss = sum((v - x_mean) ** 2 for v in xs)
    y_ss = sum((v - y_mean) ** 2 for v in ys)
    if x_ss == 0 or y_ss == 0:
        return math.nan
    return sum((a - x_mean) * (b - y_mean) for a, b in pairs) / math.sqrt(x_ss * y_ss)


def rankdata(values: list[float]) -> list[float]:
    indexed = sorted((value, idx) for idx, value in enumerate(values))
    ranks = [math.nan] * len(values)
    start = 0
    while start < len(indexed):
        end = start + 1
        while end < len(indexed) and indexed[end][0] == indexed[start][0]:
            end += 1
        rank = (start + 1 + end) / 2.0
        for _, idx in indexed[start:end]:
            ranks[idx] = rank
        start = end
    return ranks


def spearman(x: list[float], y: list[float]) -> float:
    pairs = [(a, b) for a, b in zip(x, y) if math.isfinite(a) and math.isfinite(b)]
    if len(pairs) < 3:
        return math.nan
    return pearson(rankdata([p[0] for p in pairs]), rankdata([p[1] for p in pairs]))


def load_config() -> dict:
    with CONFIG_PATH.open("rb") as handle:
        return tomllib.load(handle)


def main() -> None:
    config = load_config()
    source = config["source"]
    out_dir = Path(config["output"]["processed_dir"])
    main_statuses = set(config["inclusion"]["main_statuses"])
    epoch_length_min = float(config["epoch"]["length_seconds"]) / 60.0

    session_rows = read_csv(Path(source["session_plan"]))
    ready_sessions = {
        (row["subject"], row["condition"])
        for row in session_rows
        if row["session_status"] in main_statuses
    }

    paired_subjects = sorted(
        {
            subject
            for subject, condition in ready_sessions
            if condition == "rest" and (subject, "exercise") in ready_sessions
        }
    )

    feature_rows = []
    for row in read_csv(Path(source["frequency_epoch_features"])):
        if row.get("artifact_status") != "clean":
            continue
        if row.get("filter_profile") not in ("", "main"):
            continue
        if (row["subject"], row["condition"]) not in ready_sessions:
            continue
        if row["feature_name"] not in set(config["dynamic_roi"]["features"]):
            continue
        feature_rows.append(row)

    for row in read_csv(Path(source["entropy_epoch_features"])):
        if row.get("artifact_status") != "clean":
            continue
        if (row["subject"], row["condition"]) not in ready_sessions:
            continue
        if row["feature_name"] not in set(config["dynamic_roi"]["features"]):
            continue
        feature_rows.append(row)

    buckets: dict[tuple[str, str, str, str], list[tuple[int, float]]] = defaultdict(list)
    for row in feature_rows:
        key = (row["subject"], row["condition"], row["roi_name"], row["feature_name"])
        buckets[key].append((int(float(row["epoch_index"])), to_float(row["feature_value"])))

    trajectory_rows: list[dict[str, object]] = []
    for (subject, condition, roi, feature), items in sorted(buckets.items()):
        items = sorted(items)
        values = [value for _, value in items if math.isfinite(value)]
        if len(values) < int(config["inclusion"]["min_clean_epochs"]):
            continue
        epoch_indices = [idx for idx, value in items if math.isfinite(value)]
        times_min = [order * epoch_length_min for order in range(len(values))]
        half = len(values) // 2
        first_half = values[:half]
        second_half = values[half:]
        feature_mean = mean(values)
        feature_std = stdev(values)
        trajectory_rows.append(
            {
                "subject": subject,
                "condition": condition,
                "roi_name": roi,
                "feature_name": feature,
                "clean_epoch_count": len(values),
                "first_epoch_index": min(epoch_indices),
                "last_epoch_index": max(epoch_indices),
                "feature_mean": feature_mean,
                "feature_std": feature_std,
                "feature_cv": feature_std / abs(feature_mean) if math.isfinite(feature_std) and feature_mean != 0 else math.nan,
                "feature_min": min(values),
                "feature_max": max(values),
                "feature_range": max(values) - min(values),
                "slope_per_min": linear_slope(times_min, values),
                "first_half_mean": mean(first_half),
                "second_half_mean": mean(second_half),
                "second_minus_first": mean(second_half) - mean(first_half),
            }
        )

    trajectory_path = out_dir / "dynamic_roi_trajectory_features.csv"
    write_csv(trajectory_path, trajectory_rows)

    metric_columns = [
        "feature_mean",
        "feature_std",
        "feature_cv",
        "feature_range",
        "slope_per_min",
        "second_minus_first",
    ]

    by_key = {
        (row["subject"], row["condition"], row["roi_name"], row["feature_name"]): row
        for row in trajectory_rows
    }
    paired_rows: list[dict[str, object]] = []
    for subject in paired_subjects:
        subject_keys = sorted(
            {
                (roi, feature)
                for s, condition, roi, feature in by_key
                if s == subject and condition in {"rest", "exercise"}
            }
        )
        for roi, feature in subject_keys:
            rest = by_key.get((subject, "rest", roi, feature))
            exercise = by_key.get((subject, "exercise", roi, feature))
            if rest is None or exercise is None:
                continue
            base = {
                "subject": subject,
                "roi_name": roi,
                "feature_name": feature,
                "clean_epoch_count_rest": rest["clean_epoch_count"],
                "clean_epoch_count_exercise": exercise["clean_epoch_count"],
            }
            for metric in metric_columns:
                delta = to_float(exercise[metric]) - to_float(rest[metric])
                base[f"{metric}_rest"] = rest[metric]
                base[f"{metric}_exercise"] = exercise[metric]
                base[f"{metric}_exercise_minus_rest"] = delta
                base[f"{metric}_direction"] = (
                    "exercise_higher" if math.isfinite(delta) and delta > 0 else "exercise_lower"
                )
            paired_rows.append(base)

    paired_path = out_dir / "dynamic_roi_paired_deltas.csv"
    write_csv(paired_path, paired_rows)

    group_rows: list[dict[str, object]] = []
    grouped: dict[tuple[str, str, str], list[float]] = defaultdict(list)
    for row in paired_rows:
        for metric in metric_columns:
            grouped[(row["roi_name"], row["feature_name"], metric)].append(
                to_float(row[f"{metric}_exercise_minus_rest"])
            )
    for (roi, feature, metric), values in sorted(grouped.items()):
        clean = [v for v in values if math.isfinite(v)]
        if not clean:
            continue
        higher = sum(1 for v in clean if v > 0)
        lower = sum(1 for v in clean if v < 0)
        group_rows.append(
            {
                "roi_name": roi,
                "feature_name": feature,
                "trajectory_metric": metric,
                "paired_n": len(clean),
                "delta_mean": mean(clean),
                "delta_std": stdev(clean),
                "exercise_higher_n": higher,
                "exercise_lower_n": lower,
                "direction_consistency_n": max(higher, lower),
            }
        )

    group_path = out_dir / "dynamic_roi_paired_group_summary.csv"
    write_csv(group_path, group_rows)

    behavior_rows = read_csv(Path(source["behavior_recovery_deltas"]))
    behavior_paired = build_behavior_paired(behavior_rows, paired_subjects)
    coupling_rows = build_behavior_coupling(paired_rows, behavior_paired, metric_columns)
    coupling_path = out_dir / "dynamic_roi_behavior_coupling.csv"
    write_csv(coupling_path, coupling_rows)

    write_summary(
        out_dir / "dynamic_roi_trajectory_summary.md",
        paired_subjects,
        trajectory_rows,
        group_rows,
        coupling_rows,
    )


def build_behavior_paired(rows: list[dict[str, str]], paired_subjects: list[str]) -> dict[tuple[str, str], float]:
    rt_metrics = [
        "pvt_rt_median_delta_ms",
        "pvt_rt_mean_delta_ms",
        "nback_rt_median_delta_ms",
        "nback_rt_mean_delta_ms",
        "stroop_rt_median_delta_ms",
        "stroop_rt_mean_delta_ms",
    ]
    acc_metrics = [
        "pvt_acc_delta_pct",
        "nback_acc_delta_pct",
        "stroop_acc_delta_pct",
    ]
    by_subject_condition = {(row["subject"], row["condition"]): row for row in rows}
    paired: dict[tuple[str, str], float] = {}
    for subject in paired_subjects:
        rest = by_subject_condition.get((subject, "rest"))
        exercise = by_subject_condition.get((subject, "exercise"))
        if rest is None or exercise is None:
            continue
        for metric in rt_metrics:
            rest_improvement = -to_float(rest.get(metric))
            exercise_improvement = -to_float(exercise.get(metric))
            paired[(subject, metric)] = exercise_improvement - rest_improvement
        for metric in acc_metrics:
            rest_improvement = to_float(rest.get(metric))
            exercise_improvement = to_float(exercise.get(metric))
            paired[(subject, metric)] = exercise_improvement - rest_improvement
    return paired


def build_behavior_coupling(
    paired_rows: list[dict[str, object]],
    behavior_paired: dict[tuple[str, str], float],
    metric_columns: list[str],
) -> list[dict[str, object]]:
    subjects = sorted({row["subject"] for row in paired_rows})
    behavior_metrics = sorted({metric for _, metric in behavior_paired})
    eeg_keys = sorted({(row["roi_name"], row["feature_name"]) for row in paired_rows})
    by_eeg = {
        (row["subject"], row["roi_name"], row["feature_name"]): row
        for row in paired_rows
    }
    rows: list[dict[str, object]] = []
    for roi, feature in eeg_keys:
        for eeg_metric in metric_columns:
            eeg_values = [
                to_float(by_eeg.get((subject, roi, feature), {}).get(f"{eeg_metric}_exercise_minus_rest"))
                for subject in subjects
            ]
            for behavior_metric in behavior_metrics:
                behavior_values = [behavior_paired.get((subject, behavior_metric), math.nan) for subject in subjects]
                paired_n = sum(
                    1
                    for a, b in zip(eeg_values, behavior_values)
                    if math.isfinite(a) and math.isfinite(b)
                )
                if paired_n < 3:
                    continue
                rows.append(
                    {
                        "roi_name": roi,
                        "feature_name": feature,
                        "trajectory_metric": eeg_metric,
                        "behavior_metric": behavior_metric,
                        "paired_n": paired_n,
                        "pearson_r": pearson(eeg_values, behavior_values),
                        "spearman_r": spearman(eeg_values, behavior_values),
                        "note": "Positive behavior values mean exercise improved more than rest.",
                    }
                )
    rows.sort(key=lambda row: abs(to_float(row["spearman_r"])), reverse=True)
    return rows


def fmt(value: object, digits: int = 4) -> str:
    number = to_float(value)
    return f"{number:.{digits}f}" if math.isfinite(number) else "NA"


def write_summary(
    path: Path,
    paired_subjects: list[str],
    trajectory_rows: list[dict[str, object]],
    group_rows: list[dict[str, object]],
    coupling_rows: list[dict[str, object]],
) -> None:
    key_features = {"alpha", "theta_over_beta", "beta", "sample_entropy"}
    key_metrics = {"feature_mean", "feature_std", "slope_per_min", "second_minus_first"}
    filtered_group = [
        row
        for row in group_rows
        if row["feature_name"] in key_features and row["trajectory_metric"] in key_metrics
    ]
    filtered_group.sort(
        key=lambda row: (
            -int(row["direction_consistency_n"]),
            -abs(to_float(row["delta_mean"])),
            row["roi_name"],
            row["feature_name"],
        )
    )

    filtered_coupling = [
        row
        for row in coupling_rows
        if row["feature_name"] in key_features and row["trajectory_metric"] in key_metrics
    ][:12]

    lines = [
        "# Dynamic ROI Trajectory Summary",
        "",
        "This analysis uses already-extracted clean epoch features only. It does not read raw EEG.",
        "",
        f"- Paired main-analysis subjects: {', '.join(paired_subjects)}",
        f"- Session-level trajectory rows: {len(trajectory_rows)}",
        "- Interpretation boundary: this is a dynamic ROI feature analysis, not functional connectivity.",
        "",
        "## Most Consistent Exercise-Rest Trajectory Deltas",
        "",
        "| ROI | Feature | Trajectory metric | N | Exercise-rest mean | Higher | Lower |",
        "| --- | --- | --- | --- | --- | --- | --- |",
    ]
    for row in filtered_group[:16]:
        lines.append(
            f"| {row['roi_name']} | {row['feature_name']} | {row['trajectory_metric']} | "
            f"{row['paired_n']} | {fmt(row['delta_mean'])} | "
            f"{row['exercise_higher_n']} | {row['exercise_lower_n']} |"
        )

    lines.extend(
        [
            "",
            "## Exploratory Behavior Coupling",
            "",
            "Behavior coupling uses paired exercise-rest recovery differences. For RT metrics, positive behavior values mean exercise reduced RT more than rest.",
            "",
            "| ROI | Feature | EEG metric | Behavior metric | N | Spearman r | Pearson r |",
            "| --- | --- | --- | --- | --- | --- | --- |",
        ]
    )
    for row in filtered_coupling:
        lines.append(
            f"| {row['roi_name']} | {row['feature_name']} | {row['trajectory_metric']} | "
            f"{row['behavior_metric']} | {row['paired_n']} | {fmt(row['spearman_r'])} | {fmt(row['pearson_r'])} |"
        )

    lines.extend(
        [
            "",
            "## Recommended Reading",
            "",
            "Use these results as a bridge toward the Lou et al. style graph analysis. The next formal step is raw-EEG wPLI extraction after explicit permission.",
        ]
    )
    path.write_text("\n".join(lines), encoding="utf-8-sig")


if __name__ == "__main__":
    main()
