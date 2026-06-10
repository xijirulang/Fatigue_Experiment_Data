from __future__ import annotations

import argparse
import csv
import math
import sys
import tomllib
from collections import defaultdict
from itertools import combinations
from pathlib import Path

import numpy as np
from scipy.signal import hilbert


PROJECT_DIR = Path(__file__).resolve().parents[1]
ROOT_DIR = PROJECT_DIR.parent
CONFIG_PATH = PROJECT_DIR / "configs" / "graph_theory_v1_config.toml"
ANALYSIS_DIR = ROOT_DIR / "Analysis"
sys.path.insert(0, str(ANALYSIS_DIR / "90_shared" / "scripts"))

from eeg_analysis_v1_extract_features import (  # noqa: E402
    EEGFileCache,
    average_reference,
    fft_bandpass,
    load_config as load_v1_config,
    read_csv_rows,
    read_epoch_uV,
    to_int,
)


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


def load_project_config() -> dict:
    with CONFIG_PATH.open("rb") as handle:
        return tomllib.load(handle)


def parse_bad_channels(text: str) -> set[str]:
    return {item.strip() for item in str(text).split(";") if item.strip()}


def parse_bool(value: object) -> bool:
    return str(value).strip().lower() in {"1", "true", "yes", "y"}


def method_prefix(method: str, node_scope: str) -> str:
    return method if node_scope == "variable" else f"{method}_{node_scope}"


def build_subject_common_channel_sets(
    clean_epochs: list[dict[str, str]],
    cache: EEGFileCache,
) -> dict[str, dict[str, object]]:
    grouped = defaultdict(list)
    for epoch in clean_epochs:
        grouped[epoch["subject"]].append(epoch)

    subject_sets = {}
    for subject, epochs in sorted(grouped.items()):
        channel_sets = []
        ordered_names = []
        union_bad = set()
        for epoch in epochs:
            info = cache.get(Path(epoch["vhdr_path"]))
            names = [item["name"] for item in info["channels"]]
            if not ordered_names:
                ordered_names = names
            channel_sets.append(set(names))
            union_bad.update(parse_bad_channels(epoch.get("bad_channels", "")))
        common_names = set.intersection(*channel_sets) if channel_sets else set()
        fixed_names = [name for name in ordered_names if name in common_names and name not in union_bad]
        dropped_names = [name for name in ordered_names if name in common_names and name not in fixed_names]
        subject_sets[subject] = {
            "fixed_channel_names": fixed_names,
            "dropped_channel_names": dropped_names,
            "common_channel_count": len(common_names),
            "fixed_channel_count": len(fixed_names),
            "dropped_channel_count": len(dropped_names),
        }
    return subject_sets


def write_fixed_channel_manifest(
    out_dir: Path,
    prefix: str,
    subject_channel_sets: dict[str, dict[str, object]],
) -> None:
    rows = []
    for subject, info in sorted(subject_channel_sets.items()):
        fixed_names = info["fixed_channel_names"]
        dropped_names = info["dropped_channel_names"]
        rows.append(
            {
                "subject": subject,
                "common_channel_count": info["common_channel_count"],
                "fixed_channel_count": info["fixed_channel_count"],
                "dropped_channel_count": info["dropped_channel_count"],
                "fixed_channel_names": "; ".join(fixed_names),
                "dropped_channel_names": "; ".join(dropped_names),
            }
        )
    write_csv(out_dir / f"{prefix}_fixed_channel_manifest.csv", rows)


def wpli_matrix(data: np.ndarray, debiased: bool) -> np.ndarray:
    analytic = hilbert(data, axis=1).astype(np.complex64, copy=False)
    n_channels = analytic.shape[0]
    matrix = np.zeros((n_channels, n_channels), dtype=np.float32)
    for i in range(n_channels - 1):
        im = np.imag(analytic[i][None, :] * np.conj(analytic[i + 1 :]))
        sum_im = im.sum(axis=1, dtype=np.float64)
        sum_abs_im = np.abs(im).sum(axis=1, dtype=np.float64)
        values = np.zeros_like(sum_im, dtype=np.float64)
        valid = sum_abs_im > 0
        if debiased:
            sum_im_sq = (im * im).sum(axis=1, dtype=np.float64)
            denom = (sum_abs_im * sum_abs_im) - sum_im_sq
            valid &= denom > 0
            values[valid] = ((sum_im[valid] * sum_im[valid]) - sum_im_sq[valid]) / denom[valid]
            values = np.clip(values, 0.0, 1.0)
        else:
            values[valid] = np.abs(sum_im[valid]) / sum_abs_im[valid]
        matrix[i, i + 1 :] = values.astype(np.float32)
        matrix[i + 1 :, i] = values.astype(np.float32)
    return matrix


def threshold_by_density(matrix: np.ndarray, density: float) -> tuple[np.ndarray, float]:
    n = matrix.shape[0]
    if n < 2:
        return np.zeros_like(matrix), 0.0
    tri = np.triu_indices(n, k=1)
    weights = matrix[tri]
    keep = int(round(density * len(weights)))
    if keep < 1:
        return np.zeros_like(matrix), 0.0
    keep = min(keep, len(weights))
    top_indices = np.argpartition(weights, -keep)[-keep:]
    adjacency = np.zeros_like(matrix)
    rows = tri[0][top_indices]
    cols = tri[1][top_indices]
    adjacency[rows, cols] = matrix[rows, cols]
    adjacency[cols, rows] = matrix[rows, cols]
    np.fill_diagonal(adjacency, 0.0)
    actual_density = float(np.count_nonzero(np.triu(adjacency, k=1)) / len(weights))
    return adjacency.astype(np.float32), actual_density


def shortest_paths_from_lengths(lengths: np.ndarray) -> np.ndarray:
    dist = lengths.copy()
    n = dist.shape[0]
    for k in range(n):
        dist = np.minimum(dist, dist[:, [k]] + dist[[k], :])
    return dist


def graph_metrics(matrix: np.ndarray) -> dict[str, object]:
    n = matrix.shape[0]
    binary = matrix > 0
    with np.errstate(divide="ignore", invalid="ignore"):
        lengths = np.where(binary, 1.0 / matrix, np.inf)
    np.fill_diagonal(lengths, 0.0)
    dist = shortest_paths_from_lengths(lengths)
    inv_dist = np.zeros_like(dist, dtype=np.float64)
    np.divide(1.0, dist, out=inv_dist, where=(dist > 0) & np.isfinite(dist))
    global_eff = float(inv_dist.sum() / (n * (n - 1))) if n > 1 else math.nan
    finite_paths = dist[(dist > 0) & np.isfinite(dist)]
    path_length = float(np.mean(finite_paths)) if finite_paths.size else math.nan

    clustering_values = []
    local_eff_values = []
    node_strength = matrix.sum(axis=1)
    degree = binary.sum(axis=1)
    nodal_eff = inv_dist.sum(axis=1) / max(1, n - 1)
    for node in range(n):
        neighbors = np.flatnonzero(binary[node])
        k = len(neighbors)
        if k < 2:
            clustering_values.append(0.0)
            local_eff_values.append(0.0)
            continue
        sub_binary = binary[np.ix_(neighbors, neighbors)]
        possible_edges = k * (k - 1)
        clustering_values.append(float(sub_binary.sum() / possible_edges))
        sub_matrix = matrix[np.ix_(neighbors, neighbors)]
        local_eff_values.append(float(graph_metrics_global_efficiency_only(sub_matrix)))

    return {
        "global_efficiency": global_eff,
        "local_efficiency": float(np.mean(local_eff_values)) if local_eff_values else math.nan,
        "clustering_coefficient": float(np.mean(clustering_values)) if clustering_values else math.nan,
        "characteristic_path_length": path_length,
        "node_strength_mean": float(np.mean(node_strength)) if n else math.nan,
        "nodal_efficiency_mean": float(np.mean(nodal_eff)) if n else math.nan,
        "degree_centrality_mean": float(np.mean(degree / max(1, n - 1))) if n else math.nan,
    }


def graph_metrics_global_efficiency_only(matrix: np.ndarray) -> float:
    n = matrix.shape[0]
    if n < 2:
        return 0.0
    binary = matrix > 0
    with np.errstate(divide="ignore", invalid="ignore"):
        lengths = np.where(binary, 1.0 / matrix, np.inf)
    np.fill_diagonal(lengths, 0.0)
    dist = shortest_paths_from_lengths(lengths)
    inv_dist = np.zeros_like(dist, dtype=np.float64)
    np.divide(1.0, dist, out=inv_dist, where=(dist > 0) & np.isfinite(dist))
    return float(inv_dist.sum() / (n * (n - 1)))


def roi_edge_rows(matrix: np.ndarray, channel_names: list[str], roi_config: dict[str, list[str]]) -> list[dict[str, object]]:
    name_to_idx = {name: idx for idx, name in enumerate(channel_names)}
    roi_indices = {
        roi: [name_to_idx[name] for name in names if name in name_to_idx]
        for roi, names in roi_config.items()
    }
    rows = []
    for roi_i, roi_j in combinations(roi_indices, 2):
        values = [
            float(matrix[i, j])
            for i in roi_indices[roi_i]
            for j in roi_indices[roi_j]
            if i != j and math.isfinite(float(matrix[i, j]))
        ]
        rows.append(
            {
                "roi_i": roi_i,
                "roi_j": roi_j,
                "edge_count": len(values),
                "connectivity_median": float(np.median(values)) if values else math.nan,
                "connectivity_mean": float(np.mean(values)) if values else math.nan,
            }
        )
    return rows


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--confirm-raw-eeg-access",
        action="store_true",
        help="Required. Confirms the user explicitly approved reading raw .eeg data.",
    )
    parser.add_argument("--limit-epochs", type=int, default=None)
    parser.add_argument("--method", choices=["wpli", "debiased_wpli"], default="debiased_wpli")
    parser.add_argument(
        "--include-unpaired",
        action="store_true",
        help="Include all ready_main clean epochs. Default is paired main subjects only.",
    )
    parser.add_argument(
        "--density-sweep",
        action="store_true",
        help="Run all densities from config. Default runs only graph.primary_density.",
    )
    parser.add_argument(
        "--node-scope",
        choices=["variable", "subject_common"],
        default="variable",
        help=(
            "variable drops epoch-level bad channels; subject_common fixes each subject's "
            "exercise/rest channel set by removing any channel marked bad in that subject."
        ),
    )
    args = parser.parse_args()

    if not args.confirm_raw_eeg_access:
        raise SystemExit(
            "Refusing to read raw EEG. Re-run only after explicit user approval with "
            "--confirm-raw-eeg-access."
        )

    project_config = load_project_config()
    v1_config = load_v1_config(Path(project_config["source"]["v1_config"]))
    out_dir = Path(project_config["output"]["processed_dir"])
    clean_manifest_path = out_dir / "graph_theory_clean_epoch_manifest.csv"
    if not clean_manifest_path.exists():
        raise SystemExit("Run build_connectivity_manifests.py first.")

    inventory_rows = read_csv_rows(Path(project_config["source"]["inventory"]))
    inventory_map = {
        (row["subject"], row["condition"], row["vhdr_file"]): row for row in inventory_rows
    }
    clean_epochs = read_csv(clean_manifest_path)
    if not args.include_unpaired:
        clean_epochs = [row for row in clean_epochs if parse_bool(row.get("in_paired_main"))]
    if args.limit_epochs is not None:
        clean_epochs = clean_epochs[: args.limit_epochs]

    cache = EEGFileCache()
    graph_rows = []
    roi_rows = []
    bands = project_config["bands"]
    densities = (
        [float(value) for value in project_config["graph"]["density_sweep"]]
        if args.density_sweep
        else [float(project_config["graph"]["primary_density"])]
    )
    roi_config = project_config["graph_roi_nodes"]
    prefix = method_prefix(args.method, args.node_scope)
    subject_channel_sets = {}
    if args.node_scope == "subject_common":
        subject_channel_sets = build_subject_common_channel_sets(clean_epochs, cache)
        write_fixed_channel_manifest(out_dir, prefix, subject_channel_sets)
        too_small = [
            f"{subject} ({info['fixed_channel_count']})"
            for subject, info in subject_channel_sets.items()
            if int(info["fixed_channel_count"]) < 8
        ]
        if too_small:
            raise SystemExit(f"Fixed node set too small for: {', '.join(too_small)}")

    total_epochs = len(clean_epochs)
    for epoch_number, epoch in enumerate(clean_epochs, start=1):
        if epoch_number == 1 or epoch_number % 25 == 0 or epoch_number == total_epochs:
            print(
                f"[{epoch_number}/{total_epochs}] {epoch['subject']} "
                f"{epoch['condition']} epoch {epoch['epoch_index']}",
                flush=True,
            )
        inv = inventory_map[(epoch["subject"], epoch["condition"], epoch["vhdr_file"])]
        raw_uV, channel_names, fs = read_epoch_uV(
            cache,
            Path(epoch["vhdr_path"]),
            to_int(epoch["epoch_start_ms"]),
            to_int(epoch["epoch_end_ms"]),
            to_int(inv["recording_start_ms"]),
        )
        bad_names = parse_bad_channels(epoch.get("bad_channels", ""))
        if args.node_scope == "subject_common":
            fixed_names = subject_channel_sets[epoch["subject"]]["fixed_channel_names"]
            name_to_idx = {name: idx for idx, name in enumerate(channel_names)}
            good_indices = [name_to_idx[name] for name in fixed_names if name in name_to_idx]
            good_names = [channel_names[idx] for idx in good_indices]
        else:
            good_indices = [idx for idx, name in enumerate(channel_names) if name not in bad_names]
            good_names = [channel_names[idx] for idx in good_indices]
        if len(good_indices) < 8:
            continue
        bad_mask = np.array([name in bad_names for name in channel_names])
        reref = average_reference(raw_uV - raw_uV.mean(axis=1, keepdims=True), bad_mask)
        reref = reref[good_indices]

        for band_name, (low_hz, high_hz) in bands.items():
            band_data = fft_bandpass(reref, fs, float(low_hz), float(high_hz))
            matrix = wpli_matrix(band_data, debiased=args.method == "debiased_wpli")
            for density in densities:
                thresholded, actual_density = threshold_by_density(matrix, density)
                metrics = graph_metrics(thresholded)
                graph_rows.append(
                    {
                        "subject": epoch["subject"],
                        "condition": epoch["condition"],
                        "epoch_index": epoch["epoch_index"],
                        "band": band_name,
                        "method": args.method,
                        "density": density,
                        "actual_density": actual_density,
                        "node_count": len(good_names),
                        "node_scope": args.node_scope,
                        "bad_channel_count": len(bad_names),
                        "bad_channels": "; ".join(sorted(bad_names)),
                        **metrics,
                    }
                )
            for edge_row in roi_edge_rows(matrix, good_names, roi_config):
                roi_rows.append(
                    {
                        "subject": epoch["subject"],
                        "condition": epoch["condition"],
                        "epoch_index": epoch["epoch_index"],
                        "band": band_name,
                        "method": args.method,
                        "node_scope": args.node_scope,
                        "bad_channel_count": len(bad_names),
                        "bad_channels": "; ".join(sorted(bad_names)),
                        **edge_row,
                    }
                )

    write_csv(out_dir / f"{prefix}_graph_epoch_metrics.csv", graph_rows)
    write_csv(out_dir / f"{prefix}_roi_epoch_edges.csv", roi_rows)
    graph_summary, roi_summary = write_session_summaries(out_dir, prefix, graph_rows, roi_rows)
    write_paired_summaries(out_dir, prefix, graph_summary, roi_summary)
    write_run_summary(
        out_dir,
        prefix,
        args.node_scope,
        clean_epochs,
        graph_rows,
        roi_rows,
        graph_summary,
        roi_summary,
        subject_channel_sets,
    )


def write_session_summaries(
    out_dir: Path,
    prefix: str,
    graph_rows: list[dict[str, object]],
    roi_rows: list[dict[str, object]],
) -> tuple[list[dict[str, object]], list[dict[str, object]]]:
    graph_buckets = defaultdict(list)
    graph_metric_names = [
        "global_efficiency",
        "local_efficiency",
        "clustering_coefficient",
        "characteristic_path_length",
        "node_strength_mean",
        "nodal_efficiency_mean",
        "degree_centrality_mean",
    ]
    for row in graph_rows:
        key = (row["subject"], row["condition"], row["band"], row["method"], row["density"])
        graph_buckets[key].append(row)
    graph_summary = []
    for key, rows in sorted(graph_buckets.items()):
        subject, condition, band, method, density = key
        out = {
            "subject": subject,
            "condition": condition,
            "band": band,
            "method": method,
            "density": density,
            "clean_epoch_count": len(rows),
            "node_count_mean": float(np.mean([to_float(row["node_count"]) for row in rows])),
            "node_count_std": float(np.std([to_float(row["node_count"]) for row in rows], ddof=1)) if len(rows) > 1 else math.nan,
            "actual_density_mean": float(np.mean([to_float(row["actual_density"]) for row in rows])),
            "actual_density_std": float(np.std([to_float(row["actual_density"]) for row in rows], ddof=1)) if len(rows) > 1 else math.nan,
        }
        for metric in graph_metric_names:
            values = [float(row[metric]) for row in rows if math.isfinite(float(row[metric]))]
            out[f"{metric}_mean"] = float(np.mean(values)) if values else math.nan
            out[f"{metric}_std"] = float(np.std(values, ddof=1)) if len(values) > 1 else math.nan
        graph_summary.append(out)
    write_csv(out_dir / f"{prefix}_graph_session_metrics.csv", graph_summary)

    roi_buckets = defaultdict(list)
    for row in roi_rows:
        key = (row["subject"], row["condition"], row["band"], row["method"], row["roi_i"], row["roi_j"])
        roi_buckets[key].append(row)
    roi_summary = []
    for key, rows in sorted(roi_buckets.items()):
        subject, condition, band, method, roi_i, roi_j = key
        values = [
            float(row["connectivity_median"])
            for row in rows
            if math.isfinite(float(row["connectivity_median"]))
        ]
        roi_summary.append(
            {
                "subject": subject,
                "condition": condition,
                "band": band,
                "method": method,
                "roi_i": roi_i,
                "roi_j": roi_j,
                "clean_epoch_count": len(values),
                "connectivity_median_mean": float(np.mean(values)) if values else math.nan,
                "connectivity_median_std": float(np.std(values, ddof=1)) if len(values) > 1 else math.nan,
            }
        )
    write_csv(out_dir / f"{prefix}_roi_session_edges.csv", roi_summary)
    return graph_summary, roi_summary


def write_paired_summaries(
    out_dir: Path,
    prefix: str,
    graph_summary: list[dict[str, object]],
    roi_summary: list[dict[str, object]],
) -> None:
    graph_delta_rows = build_graph_paired_deltas(graph_summary)
    roi_delta_rows = build_roi_paired_deltas(roi_summary)
    write_csv(out_dir / f"{prefix}_graph_paired_subject_deltas.csv", graph_delta_rows)
    write_csv(out_dir / f"{prefix}_graph_paired_group_summary.csv", group_delta_rows(
        graph_delta_rows,
        ["band", "method", "density", "metric_name"],
        "metric_delta",
    ))
    write_csv(out_dir / f"{prefix}_roi_paired_subject_deltas.csv", roi_delta_rows)
    write_csv(out_dir / f"{prefix}_roi_paired_group_summary.csv", group_delta_rows(
        roi_delta_rows,
        ["band", "method", "roi_i", "roi_j"],
        "connectivity_delta",
    ))


def build_graph_paired_deltas(rows: list[dict[str, object]]) -> list[dict[str, object]]:
    metric_names = [
        "global_efficiency",
        "local_efficiency",
        "clustering_coefficient",
        "characteristic_path_length",
        "node_strength_mean",
        "nodal_efficiency_mean",
        "degree_centrality_mean",
    ]
    by_key = {
        (row["subject"], row["condition"], row["band"], row["method"], row["density"]): row
        for row in rows
    }
    paired_subjects = sorted(
        {
            subject
            for subject, condition, *_ in by_key
            if condition == "rest"
            and any(key[0] == subject and key[1] == "exercise" for key in by_key)
        }
    )
    delta_rows = []
    for subject in paired_subjects:
        rest_keys = [key for key in by_key if key[0] == subject and key[1] == "rest"]
        for _, _, band, method, density in rest_keys:
            rest = by_key.get((subject, "rest", band, method, density))
            exercise = by_key.get((subject, "exercise", band, method, density))
            if rest is None or exercise is None:
                continue
            for metric in metric_names:
                rest_value = to_float(rest.get(f"{metric}_mean"))
                exercise_value = to_float(exercise.get(f"{metric}_mean"))
                delta = exercise_value - rest_value
                delta_rows.append(
                    {
                        "subject": subject,
                        "band": band,
                        "method": method,
                        "density": density,
                        "metric_name": metric,
                        "clean_epoch_count_rest": rest["clean_epoch_count"],
                        "clean_epoch_count_exercise": exercise["clean_epoch_count"],
                        "rest_value": rest_value,
                        "exercise_value": exercise_value,
                        "metric_delta": delta,
                        "direction": direction(delta),
                    }
                )
    return delta_rows


def build_roi_paired_deltas(rows: list[dict[str, object]]) -> list[dict[str, object]]:
    by_key = {
        (row["subject"], row["condition"], row["band"], row["method"], row["roi_i"], row["roi_j"]): row
        for row in rows
    }
    paired_subjects = sorted(
        {
            subject
            for subject, condition, *_ in by_key
            if condition == "rest"
            and any(key[0] == subject and key[1] == "exercise" for key in by_key)
        }
    )
    delta_rows = []
    for subject in paired_subjects:
        rest_keys = [key for key in by_key if key[0] == subject and key[1] == "rest"]
        for _, _, band, method, roi_i, roi_j in rest_keys:
            rest = by_key.get((subject, "rest", band, method, roi_i, roi_j))
            exercise = by_key.get((subject, "exercise", band, method, roi_i, roi_j))
            if rest is None or exercise is None:
                continue
            rest_value = to_float(rest.get("connectivity_median_mean"))
            exercise_value = to_float(exercise.get("connectivity_median_mean"))
            delta = exercise_value - rest_value
            delta_rows.append(
                {
                    "subject": subject,
                    "band": band,
                    "method": method,
                    "roi_i": roi_i,
                    "roi_j": roi_j,
                    "clean_epoch_count_rest": rest["clean_epoch_count"],
                    "clean_epoch_count_exercise": exercise["clean_epoch_count"],
                    "rest_value": rest_value,
                    "exercise_value": exercise_value,
                    "connectivity_delta": delta,
                    "direction": direction(delta),
                }
            )
    return delta_rows


def group_delta_rows(
    rows: list[dict[str, object]],
    key_fields: list[str],
    delta_field: str,
) -> list[dict[str, object]]:
    buckets = defaultdict(list)
    for row in rows:
        buckets[tuple(row[field] for field in key_fields)].append(row)
    grouped = []
    for key, bucket in sorted(buckets.items()):
        values = [to_float(row[delta_field]) for row in bucket]
        values = [value for value in values if math.isfinite(value)]
        if not values:
            continue
        out = {field: value for field, value in zip(key_fields, key)}
        out.update(
            {
                "paired_n": len(values),
                "rest_mean": float(np.mean([to_float(row["rest_value"]) for row in bucket])),
                "exercise_mean": float(np.mean([to_float(row["exercise_value"]) for row in bucket])),
                "delta_mean": float(np.mean(values)),
                "delta_std": float(np.std(values, ddof=1)) if len(values) > 1 else math.nan,
                "exercise_higher_n": sum(1 for value in values if value > 0),
                "exercise_lower_n": sum(1 for value in values if value < 0),
            }
        )
        grouped.append(out)
    return grouped


def to_float(value: object) -> float:
    try:
        return float(value)
    except (TypeError, ValueError):
        return math.nan


def direction(delta: float) -> str:
    if not math.isfinite(delta):
        return "not_available"
    if delta > 0:
        return "exercise_higher"
    if delta < 0:
        return "exercise_lower"
    return "no_difference"


def fmt(value: object, digits: int = 5) -> str:
    number = to_float(value)
    return f"{number:.{digits}f}" if math.isfinite(number) else "NA"


def write_run_summary(
    out_dir: Path,
    prefix: str,
    node_scope: str,
    clean_epochs: list[dict[str, str]],
    graph_rows: list[dict[str, object]],
    roi_rows: list[dict[str, object]],
    graph_summary: list[dict[str, object]],
    roi_summary: list[dict[str, object]],
    subject_channel_sets: dict[str, dict[str, object]],
) -> None:
    graph_group = read_csv(out_dir / f"{prefix}_graph_paired_group_summary.csv")
    roi_group = read_csv(out_dir / f"{prefix}_roi_paired_group_summary.csv")
    alpha_density = [
        row
        for row in graph_group
        if row.get("band") == "alpha" and str(row.get("density")) in {"0.2", "0.20"}
    ]
    alpha_density.sort(key=lambda row: (row.get("metric_name", ""), -abs(to_float(row.get("delta_mean")))))
    roi_group.sort(
        key=lambda row: (
            row.get("band", ""),
            -max(to_float(row.get("exercise_higher_n")), to_float(row.get("exercise_lower_n"))),
            -abs(to_float(row.get("delta_mean"))),
        )
    )

    subjects = sorted({row["subject"] for row in clean_epochs})
    lines = [
        f"# {prefix} Graph Theory Run Summary",
        "",
        "This run used raw BrainVision EEG only for the paired main-analysis subjects approved by the user.",
        "",
        f"- Node scope: `{node_scope}`",
        f"- Subjects: {', '.join(subjects)}",
        f"- Clean epochs read: {len(clean_epochs)}",
        f"- Epoch graph metric rows: {len(graph_rows)}",
        f"- ROI edge epoch rows: {len(roi_rows)}",
        f"- Graph session rows: {len(graph_summary)}",
        f"- ROI session edge rows: {len(roi_summary)}",
        "",
    ]
    if subject_channel_sets:
        lines.extend(
            [
                "## Fixed Channel Sets",
                "",
                "| Subject | Fixed nodes | Dropped channels |",
                "| --- | --- | --- |",
            ]
        )
        for subject, info in sorted(subject_channel_sets.items()):
            lines.append(
                f"| {subject} | {info['fixed_channel_count']} | {info['dropped_channel_count']} |"
            )
        lines.append("")
    lines.extend(
        [
            "## Alpha Graph Metrics at Density 0.20",
            "",
            "| Metric | N | Rest mean | Exercise mean | Exercise-rest | Higher | Lower |",
            "| --- | --- | --- | --- | --- | --- | --- |",
        ]
    )
    for row in alpha_density:
        lines.append(
            f"| {row['metric_name']} | {row['paired_n']} | {fmt(row['rest_mean'])} | "
            f"{fmt(row['exercise_mean'])} | {fmt(row['delta_mean'])} | "
            f"{row['exercise_higher_n']} | {row['exercise_lower_n']} |"
        )
    lines.extend(
        [
            "",
            "## Most Consistent ROI Edge Deltas",
            "",
            "| Band | ROI edge | N | Exercise-rest | Higher | Lower |",
            "| --- | --- | --- | --- | --- | --- |",
        ]
    )
    for row in roi_group[:18]:
        lines.append(
            f"| {row['band']} | {row['roi_i']} - {row['roi_j']} | {row['paired_n']} | "
            f"{fmt(row['delta_mean'])} | {row['exercise_higher_n']} | {row['exercise_lower_n']} |"
        )
    lines.extend(
        [
            "",
            "## Interpretation Boundary",
            "",
            "These are exploratory sensor-space graph metrics from a small paired sample. They should be reported as preliminary until sample size increases and sensitivity checks are complete.",
        ]
    )
    (out_dir / f"{prefix}_graph_theory_run_summary.md").write_text("\n".join(lines), encoding="utf-8-sig")


if __name__ == "__main__":
    main()

