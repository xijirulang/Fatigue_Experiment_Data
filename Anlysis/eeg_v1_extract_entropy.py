from __future__ import annotations

import argparse
import math
from collections import defaultdict
from pathlib import Path

import antropy as ant
import numpy as np
import pandas as pd

from eeg_analysis_v1_extract_features import (
    CONFIG_PATH,
    EEGFileCache,
    average_reference,
    build_roi_index_map,
    choose_session_rows,
    fft_bandpass,
    load_config,
    read_csv_rows,
    read_epoch_uV,
    to_int,
    robust_bad_channels,
)


def compute_sample_entropy(signal_uV: np.ndarray, order: int, tolerance_scale: float):
    signal_uV = np.asarray(signal_uV, dtype=np.float64)
    if signal_uV.ndim != 1 or signal_uV.size < order + 2:
        return math.nan
    sd = float(np.std(signal_uV))
    if not np.isfinite(sd) or sd <= 0:
        return math.nan
    tolerance = tolerance_scale * sd
    value = ant.sample_entropy(signal_uV, order=order, tolerance=tolerance)
    return float(value) if np.isfinite(value) else math.nan


def simple_downsample(signal_uV: np.ndarray, fs: float, target_fs: float):
    if target_fs >= fs:
        return signal_uV, fs
    step = max(1, int(round(fs / target_fs)))
    return signal_uV[::step], fs / step


def summarize_paired(session_df: pd.DataFrame, out_dir: Path):
    rest_subjects = set(session_df.loc[session_df["condition"] == "rest", "subject"])
    exercise_subjects = set(session_df.loc[session_df["condition"] == "exercise", "subject"])
    paired_subjects = sorted(rest_subjects & exercise_subjects)

    subject_out = out_dir / "eeg_v1_entropy_paired_subject_deltas.csv"
    group_out = out_dir / "eeg_v1_entropy_paired_group_summary.csv"
    md_out = out_dir / "eeg_v1_entropy_paired_summary.md"

    if not paired_subjects:
        pd.DataFrame(
            columns=[
                "subject",
                "roi_name",
                "feature_name",
                "clean_epoch_count_exercise",
                "clean_epoch_count_rest",
                "feature_mean_exercise",
                "feature_mean_rest",
                "feature_std_exercise",
                "feature_std_rest",
                "exercise_minus_rest",
                "direction",
            ]
        ).to_csv(subject_out, index=False, encoding="utf-8-sig")
        pd.DataFrame(
            columns=[
                "roi_name",
                "feature_name",
                "paired_n",
                "rest_mean",
                "exercise_mean",
                "delta_mean",
                "delta_std",
                "exercise_higher_n",
                "exercise_lower_n",
            ]
        ).to_csv(group_out, index=False, encoding="utf-8-sig")
        md_out.write_text(
            "# EEG V1 Entropy Paired Summary\n\n- No paired subjects were available in this run.\n",
            encoding="utf-8-sig",
        )
        return

    paired_df = session_df[session_df["subject"].isin(paired_subjects)].copy()
    pivot = (
        paired_df.pivot_table(
            index=["subject", "roi_name", "feature_name"],
            columns="condition",
            values=["feature_mean", "feature_std", "clean_epoch_count"],
            aggfunc="first",
        )
        .sort_index()
        .reset_index()
    )
    pivot.columns = [
        "_".join(col).strip("_") if isinstance(col, tuple) else col for col in pivot.columns
    ]
    pivot["exercise_minus_rest"] = pivot["feature_mean_exercise"] - pivot["feature_mean_rest"]
    pivot["direction"] = np.where(pivot["exercise_minus_rest"] > 0, "exercise_higher", "exercise_lower")

    pivot.to_csv(subject_out, index=False, encoding="utf-8-sig")

    group = (
        pivot.groupby(["roi_name", "feature_name"], as_index=False)
        .agg(
            paired_n=("subject", "nunique"),
            rest_mean=("feature_mean_rest", "mean"),
            exercise_mean=("feature_mean_exercise", "mean"),
            delta_mean=("exercise_minus_rest", "mean"),
            delta_std=("exercise_minus_rest", "std"),
            exercise_higher_n=("direction", lambda s: int((s == "exercise_higher").sum())),
            exercise_lower_n=("direction", lambda s: int((s == "exercise_lower").sum())),
        )
        .sort_values(["roi_name", "feature_name"])
    )
    group.to_csv(group_out, index=False, encoding="utf-8-sig")

    lines = []
    lines.append("# EEG V1 Entropy Paired Summary")
    lines.append("")
    lines.append(f"- Paired subjects ({len(paired_subjects)}): {', '.join(paired_subjects)}")
    lines.append("- Feature: `sample_entropy` on cleaned `1-40 Hz` ROI signal")
    lines.append("- This is a descriptive pilot summary only; no inferential statistics are applied here.")
    lines.append("")
    lines.append("| ROI | Feature | N | Rest mean | Exercise mean | Exercise-Rest | Higher in exercise | Lower in exercise |")
    lines.append("| --- | --- | --- | --- | --- | --- | --- | --- |")
    for row in group.itertuples(index=False):
        lines.append(
            f"| {row.roi_name} | {row.feature_name} | {row.paired_n} | "
            f"{row.rest_mean:.6f} | {row.exercise_mean:.6f} | {row.delta_mean:.6f} | "
            f"{row.exercise_higher_n} | {row.exercise_lower_n} |"
        )
    md_out.write_text("\n".join(lines), encoding="utf-8-sig")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--limit-sessions", type=int, default=None)
    parser.add_argument("--limit-epochs", type=int, default=None)
    parser.add_argument(
        "--statuses",
        nargs="+",
        default=["ready_main"],
        choices=["ready_main", "ready_sensitivity"],
    )
    args = parser.parse_args()

    config = load_config(CONFIG_PATH)
    output_dir = Path(config["output_dir"])
    features_dir = output_dir / "features_v1"
    session_plan_rows = read_csv_rows(output_dir / "eeg_v1_session_plan.csv")
    epoch_plan_rows = read_csv_rows(output_dir / "eeg_v1_epoch_plan.csv")

    selected_sessions = choose_session_rows(session_plan_rows, args.statuses, args.limit_sessions)
    selected_keys = {(row["subject"], row["condition"]) for row in selected_sessions}
    selected_epochs = [row for row in epoch_plan_rows if (row["subject"], row["condition"]) in selected_keys]
    if args.limit_epochs is not None:
        selected_epochs = selected_epochs[: args.limit_epochs]

    if args.dry_run:
        print(f"Selected sessions: {len(selected_sessions)}")
        print(f"Selected epochs: {len(selected_epochs)}")
        return

    inventory_rows = read_csv_rows(Path(config["inventory_csv"]))
    inventory_map = {
        (row["subject"], row["condition"], row["vhdr_file"]): row for row in inventory_rows
    }

    cache = EEGFileCache()
    epoch_rows = []
    session_buckets = defaultdict(list)
    entropy_low_hz, entropy_high_hz = config["entropy"]["signal_band_hz"]
    entropy_order = int(config["entropy"]["embedding_dimension"])
    entropy_tol = float(config["entropy"]["tolerance_scale"])
    target_fs = float(config["entropy"]["resample_hz"])

    for epoch in selected_epochs:
        inv = inventory_map[(epoch["subject"], epoch["condition"], epoch["vhdr_file"])]
        recording_start_ms = to_int(inv["recording_start_ms"])
        vhdr_path = Path(epoch["vhdr_path"])
        raw_uV, channel_names, fs = read_epoch_uV(
            cache,
            vhdr_path,
            to_int(epoch["epoch_start_ms"]),
            to_int(epoch["epoch_end_ms"]),
            recording_start_ms,
        )
        roi_index_map = build_roi_index_map(channel_names, config["roi"])
        _, bad_mask = robust_bad_channels(
            raw_uV,
            config["artifact"]["bad_channel_std_mad_multiplier"],
            config["artifact"]["bad_channel_low_std_scale"],
        )
        reref = average_reference(raw_uV - raw_uV.mean(axis=1, keepdims=True), bad_mask)
        filtered = fft_bandpass(reref, fs, entropy_low_hz, entropy_high_hz)

        good_mask = ~bad_mask
        reject_epoch = False
        reject_reason = []
        if np.any(good_mask):
            median_std = float(np.median(filtered[good_mask].std(axis=1)))
            channel_ptp = np.ptp(filtered[good_mask], axis=1)
            p95_ptp = float(np.percentile(channel_ptp, 95))
        else:
            median_std = math.nan
            p95_ptp = math.nan
            reject_epoch = True
            reject_reason.append("no_good_channels")

        if int(bad_mask.sum()) > int(config["artifact"]["max_bad_channels_per_epoch"]):
            reject_epoch = True
            reject_reason.append("too_many_bad_channels")
        if np.isfinite(median_std) and median_std > float(config["artifact"]["epoch_std_uV"]):
            reject_epoch = True
            reject_reason.append("entropy_std")
        if np.isfinite(p95_ptp) and p95_ptp > float(config["artifact"]["epoch_peak_to_peak_uV"]):
            reject_epoch = True
            reject_reason.append("entropy_ptp")

        if reject_epoch:
            epoch_rows.append(
                {
                    "subject": epoch["subject"],
                    "condition": epoch["condition"],
                    "window_name": epoch["window_name"],
                    "epoch_index": epoch["epoch_index"],
                    "vhdr_file": epoch["vhdr_file"],
                    "epoch_start_iso": epoch["epoch_start_iso"],
                    "epoch_end_iso": epoch["epoch_end_iso"],
                    "artifact_status": "rejected",
                    "artifact_reason": "; ".join(sorted(set(reject_reason))),
                    "roi_name": "",
                    "feature_name": "",
                    "feature_value": "",
                }
            )
            continue

        for roi_name, roi_indices in roi_index_map.items():
            roi_good = [idx for idx in roi_indices if not bad_mask[idx]]
            if not roi_good:
                continue
            roi_signal = filtered[roi_good].mean(axis=0)
            downsampled, _ = simple_downsample(roi_signal, fs, target_fs)
            value = compute_sample_entropy(downsampled, entropy_order, entropy_tol)
            epoch_rows.append(
                {
                    "subject": epoch["subject"],
                    "condition": epoch["condition"],
                    "window_name": epoch["window_name"],
                    "epoch_index": epoch["epoch_index"],
                    "vhdr_file": epoch["vhdr_file"],
                    "epoch_start_iso": epoch["epoch_start_iso"],
                    "epoch_end_iso": epoch["epoch_end_iso"],
                    "artifact_status": "clean",
                    "artifact_reason": "",
                    "roi_name": roi_name,
                    "feature_name": "sample_entropy",
                    "feature_value": value,
                }
            )
            session_buckets[
                (
                    epoch["subject"],
                    epoch["condition"],
                    epoch["window_name"],
                    roi_name,
                    "sample_entropy",
                )
            ].append(value)

    epoch_df = pd.DataFrame(epoch_rows)
    epoch_out = features_dir / "eeg_v1_entropy_epoch_features.csv"
    session_out = features_dir / "eeg_v1_entropy_session_features.csv"
    summary_out = features_dir / "eeg_v1_entropy_summary.md"
    epoch_df.to_csv(epoch_out, index=False, encoding="utf-8-sig")

    session_rows = []
    for key, values in sorted(session_buckets.items()):
        subject, condition, window_name, roi_name, feature_name = key
        clean_values = [value for value in values if value is not None and np.isfinite(value)]
        session_rows.append(
            {
                "subject": subject,
                "condition": condition,
                "window_name": window_name,
                "roi_name": roi_name,
                "feature_name": feature_name,
                "clean_epoch_count": len(clean_values),
                "feature_mean": float(np.mean(clean_values)) if clean_values else math.nan,
                "feature_std": float(np.std(clean_values)) if clean_values else math.nan,
            }
        )
    session_df = pd.DataFrame(session_rows)
    session_df.to_csv(session_out, index=False, encoding="utf-8-sig")

    lines = []
    lines.append("# EEG V1 Entropy Summary")
    lines.append("")
    lines.append(f"- Sessions selected: {len(selected_sessions)}")
    lines.append(f"- Epochs processed: {len(selected_epochs)}")
    lines.append(f"- Epoch feature rows: {len(epoch_df)}")
    lines.append(f"- Session feature rows: {len(session_df)}")
    lines.append(f"- Signal band: {entropy_low_hz}-{entropy_high_hz} Hz")
    lines.append(f"- Resample Hz: {target_fs}")
    summary_out.write_text("\n".join(lines), encoding="utf-8-sig")

    summarize_paired(session_df, features_dir)

    print(f"Sessions processed: {len(selected_sessions)}")
    print(f"Epochs processed: {len(selected_epochs)}")
    print(f"Epoch entropy rows written: {len(epoch_df)}")
    print(f"Session entropy rows written: {len(session_df)}")
    print(f"Outputs written to: {features_dir}")


if __name__ == "__main__":
    main()
