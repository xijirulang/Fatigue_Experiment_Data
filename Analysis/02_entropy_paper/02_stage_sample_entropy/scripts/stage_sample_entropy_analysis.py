"""Formal stage-wise EEG sample entropy analysis for the ATC fatigue paper.

Safe default:
- Without ``--extract``, this script only reads lightweight audit/summary CSVs
  and writes an epoch plan.
- With ``--extract``, it reads the planned BrainVision EEG epochs and computes
  sample entropy. Use this only after the user approves the raw EEG access range.
"""

from __future__ import annotations

import argparse
import math
import sys
from collections import defaultdict
from pathlib import Path

import antropy as ant
import numpy as np
import pandas as pd


UNIT_DIR = Path(__file__).resolve().parents[1]
PAPER_DIR = UNIT_DIR.parent
ANALYSIS_DIR = PAPER_DIR.parent
DATA_DIR = UNIT_DIR / "data"
NOTES_DIR = UNIT_DIR / "notes"

sys.path.insert(0, str(ANALYSIS_DIR / "90_shared" / "scripts"))

from eeg_analysis_v1_extract_features import (  # noqa: E402
    CONFIG_PATH,
    EEGFileCache,
    average_reference,
    build_roi_index_map,
    fft_bandpass,
    load_config,
    read_csv_rows,
    read_epoch_uV,
    robust_bad_channels,
    simple_downsample,
    to_int,
)


ALIGNMENT_CSV = ANALYSIS_DIR / "00_audit" / "data" / "eeg_behavior_alignment.csv"
INVENTORY_CSV = ANALYSIS_DIR / "00_audit" / "data" / "eeg_file_inventory.csv"
BEHAVIOR_CSV = ANALYSIS_DIR / "01_behavior" / "data" / "behavior_session_metrics.csv"
EXPANSION_SUMMARY_CSV = DATA_DIR / "stage_entropy_expansion_subject_condition_summary.csv"

PILOT_SUBJECTS = ["Subject_07qkz+", "Subject_11gzc+", "Subject_12wgl+"]
DEFAULT_CONDITIONS = ["rest", "exercise"]

STAGE_ORDER = {
    "R1_baseline_behavior": 1,
    "R2_post_fatigue1_behavior": 2,
    "R3_post_fatigue2_behavior": 3,
    "R4_post_intervention_behavior": 4,
}
STAGE_LABEL = {
    "R1_baseline_behavior": "R1_baseline",
    "R2_post_fatigue1_behavior": "R2_fatigue1",
    "R3_post_fatigue2_behavior": "R3_fatigue2",
    "R4_post_intervention_behavior": "R4_post_intervention",
}
STAGE_CODE_TO_WINDOW = {
    "R1": "R1_baseline_behavior",
    "R2": "R2_post_fatigue1_behavior",
    "R3": "R3_post_fatigue2_behavior",
    "R4": "R4_post_intervention_behavior",
}


def to_float(value) -> float:
    try:
        return float(value)
    except (TypeError, ValueError):
        return math.nan


def ms_to_iso(ms: int) -> str:
    return pd.to_datetime(ms, unit="ms").strftime("%Y-%m-%d %H:%M:%S")


def read_csv(path: Path) -> pd.DataFrame:
    if not path.exists():
        raise FileNotFoundError(f"Required file not found: {path}")
    return pd.read_csv(path)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Stage-wise EEG sample entropy analysis")
    parser.add_argument(
        "--scope",
        choices=["fatigue-ready", "paired-fatigue-ready", "pilot", "custom"],
        default="fatigue-ready",
        help="Subject-condition scope. Default uses all R1/R2/R3-ready rows from the expansion audit.",
    )
    parser.add_argument("--subjects", nargs="*", default=PILOT_SUBJECTS)
    parser.add_argument("--conditions", nargs="*", default=DEFAULT_CONDITIONS)
    parser.add_argument("--stages", nargs="*", choices=["R1", "R2", "R3", "R4"], default=["R1", "R2", "R3"])
    parser.add_argument("--include-r4", action="store_true", help="Include R4 as recovery extension")
    parser.add_argument("--min-coverage", type=float, default=0.80)
    parser.add_argument("--epoch-length-s", type=int, default=30)
    parser.add_argument("--max-epochs-per-stage", type=int, default=3)
    parser.add_argument("--expansion-summary", type=Path, default=EXPANSION_SUMMARY_CSV)
    parser.add_argument("--output-prefix", default="stage_sample_entropy")
    parser.add_argument("--extract", action="store_true", help="Read planned raw EEG epochs and compute SampEn")
    return parser.parse_args()


def load_scope_pairs(args: argparse.Namespace) -> tuple[set[tuple[str, str]] | None, list[str]]:
    if args.scope == "custom":
        return None, sorted(args.subjects)
    if args.scope == "pilot":
        pairs = {
            (subject, condition)
            for subject in PILOT_SUBJECTS
            for condition in args.conditions
        }
        return pairs, [f"{subject}/{condition}" for subject, condition in sorted(pairs)]

    if not args.expansion_summary.exists():
        raise FileNotFoundError(
            f"Expansion summary not found: {args.expansion_summary}. "
            "Run build_stage_entropy_expansion_plan.py first."
        )
    summary_df = read_csv(args.expansion_summary)
    ready = summary_df[
        summary_df["fatigue_chain_r1_r2_r3_ok"].astype(str).str.lower() == "true"
    ].copy()
    if args.scope == "paired-fatigue-ready":
        paired_subjects = (
            ready.groupby("subject")["condition"].nunique()
            .loc[lambda s: s >= 2]
            .index
        )
        ready = ready[ready["subject"].isin(paired_subjects)]

    pairs = set(zip(ready["subject"], ready["condition"]))
    return pairs, [f"{subject}/{condition}" for subject, condition in sorted(pairs)]


def select_evenly(items: list[tuple[int, int, str, Path]], limit: int):
    if len(items) <= limit:
        return items
    indices = np.linspace(0, len(items) - 1, limit).round().astype(int)
    return [items[int(idx)] for idx in indices]


def build_stage_epoch_plan(
    alignment_rows: list[dict],
    inventory_map: dict[tuple[str, str, str], dict],
    scope_pairs: set[tuple[str, str]] | None,
    selected_subjects: set[str],
    selected_conditions: set[str],
    selected_windows: set[str],
    min_coverage_ratio: float,
    epoch_length_ms: int,
    max_epochs_per_stage: int,
    scope_label: str,
) -> list[dict]:
    epoch_rows = []
    for row in alignment_rows:
        subject = row["subject"]
        condition = row["condition"]
        window_name = row["window_name"]
        if scope_pairs is not None and (subject, condition) not in scope_pairs:
            continue
        if scope_pairs is None and subject not in selected_subjects:
            continue
        if condition not in selected_conditions:
            continue
        if row["window_type"] != "behavior_task":
            continue
        if window_name not in selected_windows:
            continue
        if to_float(row["coverage_ratio"]) < min_coverage_ratio:
            continue

        window_start_ms = to_int(row["window_start_ms"])
        window_end_ms = to_int(row["window_end_ms"])
        overlap_files = [
            item.strip()
            for item in row["overlap_segment_files"].split(";")
            if item.strip()
        ]
        candidates = []
        for vhdr_file in overlap_files:
            inv = inventory_map.get((subject, condition, vhdr_file))
            if inv is None:
                continue
            segment_start_ms = to_int(inv["recording_start_ms"])
            segment_end_ms = to_int(inv["recording_end_ms"])
            start_ms = max(window_start_ms, segment_start_ms)
            end_ms = min(window_end_ms, segment_end_ms)
            cursor = start_ms
            while cursor + epoch_length_ms <= end_ms:
                candidates.append((cursor, cursor + epoch_length_ms, vhdr_file, Path(inv["vhdr_path"])))
                cursor += epoch_length_ms

        selected = select_evenly(sorted(candidates), max_epochs_per_stage)
        for epoch_idx, (start_ms, end_ms, vhdr_file, vhdr_path) in enumerate(selected, start=1):
            epoch_rows.append(
                {
                    "analysis_scope": scope_label,
                    "subject": subject,
                    "condition": condition,
                    "window_name": window_name,
                    "stage_order": STAGE_ORDER[window_name],
                    "stage_label": STAGE_LABEL[window_name],
                    "epoch_index_within_stage": epoch_idx,
                    "candidate_epoch_count": len(candidates),
                    "selected_epoch_count": len(selected),
                    "vhdr_file": vhdr_file,
                    "vhdr_path": str(vhdr_path),
                    "epoch_start_ms": start_ms,
                    "epoch_end_ms": end_ms,
                    "epoch_start_iso": ms_to_iso(start_ms),
                    "epoch_end_iso": ms_to_iso(end_ms),
                }
            )
    return epoch_rows


def compute_sample_entropy(signal_uV: np.ndarray, order: int, tolerance_scale: float) -> float:
    signal_uV = np.asarray(signal_uV, dtype=np.float64)
    if signal_uV.ndim != 1 or signal_uV.size < order + 2:
        return math.nan
    sd = float(np.std(signal_uV))
    if not np.isfinite(sd) or sd <= 0:
        return math.nan
    value = ant.sample_entropy(signal_uV, order=order, tolerance=tolerance_scale * sd)
    return float(value) if np.isfinite(value) else math.nan


def extract_stage_entropy(epoch_plan: list[dict], inventory_map: dict[tuple[str, str, str], dict], config: dict):
    cache = EEGFileCache()
    epoch_feature_rows = []
    session_buckets = defaultdict(list)

    for epoch in epoch_plan:
        inv = inventory_map[(epoch["subject"], epoch["condition"], epoch["vhdr_file"])]
        recording_start_ms = to_int(inv["recording_start_ms"])
        raw_uV, channel_names, fs = read_epoch_uV(
            cache,
            Path(epoch["vhdr_path"]),
            to_int(epoch["epoch_start_ms"]),
            to_int(epoch["epoch_end_ms"]),
            recording_start_ms,
        )
        roi_index_map = build_roi_index_map(channel_names, config["roi"])
        stds, bad_mask = robust_bad_channels(
            raw_uV,
            config["artifact"]["bad_channel_std_mad_multiplier"],
            config["artifact"]["bad_channel_low_std_scale"],
        )
        reref = average_reference(raw_uV - raw_uV.mean(axis=1, keepdims=True), bad_mask)
        filtered = fft_bandpass(
            reref,
            fs,
            float(config["entropy"]["signal_band_hz"][0]),
            float(config["entropy"]["signal_band_hz"][1]),
        )

        good_mask = ~bad_mask
        reject_reasons = []
        if int(bad_mask.sum()) > int(config["artifact"]["max_bad_channels_per_epoch"]):
            reject_reasons.append("too_many_bad_channels")
        if np.any(good_mask):
            median_std = float(np.median(filtered[good_mask].std(axis=1)))
            p95_ptp = float(np.percentile(np.ptp(filtered[good_mask], axis=1), 95))
            if median_std > float(config["artifact"]["epoch_std_uV"]):
                reject_reasons.append("epoch_std")
            if p95_ptp > float(config["artifact"]["epoch_peak_to_peak_uV"]):
                reject_reasons.append("epoch_ptp")
        else:
            median_std = math.nan
            p95_ptp = math.nan
            reject_reasons.append("no_good_channels")

        base = {
            **epoch,
            "sampling_rate_hz": fs,
            "bad_channel_count": int(bad_mask.sum()),
            "bad_channels": "; ".join(channel_names[idx] for idx, is_bad in enumerate(bad_mask) if is_bad),
            "median_good_channel_std_uV": median_std,
            "p95_good_channel_ptp_uV": p95_ptp,
        }

        if reject_reasons:
            epoch_feature_rows.append(
                {
                    **base,
                    "artifact_status": "rejected",
                    "artifact_reason": "; ".join(reject_reasons),
                    "roi_name": "",
                    "feature_name": "sample_entropy",
                    "feature_value": "",
                }
            )
            continue

        for roi_name, roi_indices in roi_index_map.items():
            roi_good = [idx for idx in roi_indices if not bad_mask[idx]]
            if not roi_good:
                continue
            roi_signal = filtered[roi_good].mean(axis=0)
            entropy_signal, entropy_fs = simple_downsample(
                roi_signal,
                fs,
                float(config["entropy"]["resample_hz"]),
            )
            value = compute_sample_entropy(
                entropy_signal,
                int(config["entropy"]["embedding_dimension"]),
                float(config["entropy"]["tolerance_scale"]),
            )
            feature_row = {
                **base,
                "artifact_status": "clean",
                "artifact_reason": "",
                "roi_name": roi_name,
                "feature_name": "sample_entropy",
                "feature_value": value,
                "entropy_signal_sample_count": int(entropy_signal.size),
                "entropy_sampling_rate_hz": float(entropy_fs),
            }
            epoch_feature_rows.append(feature_row)
            session_buckets[
                (
                    epoch["analysis_scope"],
                    epoch["subject"],
                    epoch["condition"],
                    epoch["window_name"],
                    epoch["stage_order"],
                    epoch["stage_label"],
                    roi_name,
                )
            ].append(value)

    session_rows = []
    for key, values in sorted(session_buckets.items()):
        analysis_scope, subject, condition, window_name, stage_order, stage_label, roi_name = key
        clean_values = [value for value in values if np.isfinite(value)]
        session_rows.append(
            {
                "analysis_scope": analysis_scope,
                "subject": subject,
                "condition": condition,
                "window_name": window_name,
                "stage_order": stage_order,
                "stage_label": stage_label,
                "roi_name": roi_name,
                "feature_name": "sample_entropy",
                "clean_epoch_count": len(clean_values),
                "feature_mean": float(np.mean(clean_values)) if clean_values else math.nan,
                "feature_std": float(np.std(clean_values, ddof=1)) if len(clean_values) > 1 else 0.0 if clean_values else math.nan,
            }
        )
    return epoch_feature_rows, session_rows


def behavior_delta_lookup(behavior_df: pd.DataFrame) -> dict[tuple[str, str], dict[str, float]]:
    lookup = {}
    for (subject, condition), group in behavior_df.groupby(["subject", "condition"]):
        stage_map = {row["stage"]: row for _, row in group.iterrows()}
        r1 = stage_map.get("baseline")
        r3 = stage_map.get("fatigue_2")
        if r1 is None or r3 is None:
            continue
        lookup[(subject, condition)] = {
            "sp_r3_minus_r1": to_float(r3["sp_fatigue_score"]) - to_float(r1["sp_fatigue_score"]),
            "pvt_median_rt_r3_minus_r1_ms": to_float(r3["pvt_rt_median_ms"]) - to_float(r1["pvt_rt_median_ms"]),
            "nback_median_rt_r3_minus_r1_ms": to_float(r3["nback_rt_median_ms"]) - to_float(r1["nback_rt_median_ms"]),
            "stroop_median_rt_r3_minus_r1_ms": to_float(r3["stroop_rt_median_ms"]) - to_float(r1["stroop_rt_median_ms"]),
        }
    return lookup


def summarize_stage_trends(session_df: pd.DataFrame, behavior_df: pd.DataFrame) -> pd.DataFrame:
    behavior_lookup = behavior_delta_lookup(behavior_df)
    rows = []
    for (analysis_scope, subject, condition, roi_name), group in session_df.groupby(
        ["analysis_scope", "subject", "condition", "roi_name"]
    ):
        stage_group = group[group["stage_order"].isin([1, 2, 3])].sort_values("stage_order")
        post_group = group[group["stage_order"] == 4]
        values_by_stage = {
            int(row["stage_order"]): float(row["feature_mean"])
            for _, row in stage_group.iterrows()
            if np.isfinite(float(row["feature_mean"]))
        }
        if all(stage in values_by_stage for stage in [1, 2, 3]):
            x = np.array([1.0, 2.0, 3.0])
            y = np.array([values_by_stage[1], values_by_stage[2], values_by_stage[3]])
            fatigue_slope = float(np.polyfit(x, y, 1)[0])
            r1 = values_by_stage[1]
            r2 = values_by_stage[2]
            r3 = values_by_stage[3]
        else:
            fatigue_slope = math.nan
            r1 = r2 = r3 = math.nan
        r4 = float(post_group["feature_mean"].iloc[0]) if not post_group.empty else math.nan
        behavior_delta = behavior_lookup.get((subject, condition), {})
        rows.append(
            {
                "analysis_scope": analysis_scope,
                "subject": subject,
                "condition": condition,
                "roi_name": roi_name,
                "r1_entropy": r1,
                "r2_entropy": r2,
                "r3_entropy": r3,
                "r4_entropy": r4,
                "r2_minus_r1": r2 - r1 if np.isfinite(r1) and np.isfinite(r2) else math.nan,
                "r3_minus_r1": r3 - r1 if np.isfinite(r1) and np.isfinite(r3) else math.nan,
                "fatigue_slope_r1_to_r3": fatigue_slope,
                "r4_minus_r3": r4 - r3 if np.isfinite(r3) and np.isfinite(r4) else math.nan,
                **behavior_delta,
            }
        )
    return pd.DataFrame(rows)


def summarize_group_stage(session_df: pd.DataFrame) -> pd.DataFrame:
    if session_df.empty:
        return pd.DataFrame()
    return (
        session_df.groupby(["analysis_scope", "condition", "stage_order", "stage_label", "roi_name"], as_index=False)
        .agg(
            subject_condition_n=("subject", "nunique"),
            mean_entropy=("feature_mean", "mean"),
            sd_entropy=("feature_mean", "std"),
            median_entropy=("feature_mean", "median"),
            mean_clean_epoch_count=("clean_epoch_count", "mean"),
        )
        .sort_values(["condition", "roi_name", "stage_order"])
    )


def build_plan_markdown(epoch_plan: list[dict], scope_labels: list[str], args: argparse.Namespace) -> str:
    plan_df = pd.DataFrame(epoch_plan)
    if plan_df.empty:
        summary_lines = ["- 当前参数下没有可用 epoch 计划。"]
    else:
        summary = (
            plan_df.groupby(["condition", "stage_label"], as_index=False)
            .agg(
                subject_condition_n=("subject", "nunique"),
                planned_epoch_n=("epoch_start_ms", "size"),
            )
            .sort_values(["condition", "stage_label"])
        )
        summary_lines = [
            f"- {row['condition']} / {row['stage_label']}："
            f"{int(row['subject_condition_n'])} 个 subject-condition，"
            f"{int(row['planned_epoch_n'])} 个 planned epoch"
            for _, row in summary.iterrows()
        ]

    return f"""# 阶段样本熵正式扩展 epoch 计划

## 安全说明

本文件由 `stage_sample_entropy_analysis.py` 在未加 `--extract` 时生成。当前只读取审计表和行为汇总表，未读取原始 EEG。

## 当前参数

- scope：`{args.scope}`
- stages：`{', '.join(args.stages)}`
- include_r4：`{args.include_r4}`
- min_coverage：`{args.min_coverage:.2f}`
- epoch_length_s：`{args.epoch_length_s}`
- max_epochs_per_stage：`{args.max_epochs_per_stage}`
- planned_epoch_total：`{len(epoch_plan)}`

## 纳入范围

{', '.join(scope_labels)}

## 计划摘要

{chr(10).join(summary_lines)}

## 下一步

如果用户批准读取上述计划中的 BrainVision EEG epoch，可使用相同命令增加 `--extract`。正式结果需要同时报告 epoch 计划、剔除原因、clean epoch 数、R1-R3 变化量和行为疲劳变化。
"""


def build_result_markdown(group_stage: pd.DataFrame, trend_df: pd.DataFrame, args: argparse.Namespace) -> str:
    valid = trend_df.dropna(subset=["r3_minus_r1"]) if not trend_df.empty else pd.DataFrame()
    trend_lines = []
    if not valid.empty:
        summary = (
            valid.groupby(["condition", "roi_name"], as_index=False)
            .agg(
                valid_n=("r3_minus_r1", "size"),
                r3_minus_r1_mean=("r3_minus_r1", "mean"),
                increase_n=("r3_minus_r1", lambda s: int((s > 0).sum())),
                decrease_n=("r3_minus_r1", lambda s: int((s < 0).sum())),
            )
            .sort_values(["condition", "roi_name"])
        )
        trend_lines = [
            f"- {row['condition']} / {row['roi_name']}："
            f"R3-R1 均值={row['r3_minus_r1_mean']:.4f}，"
            f"上升 {int(row['increase_n'])}/{int(row['valid_n'])}，"
            f"下降 {int(row['decrease_n'])}/{int(row['valid_n'])}"
            for _, row in summary.iterrows()
        ]
    if not trend_lines:
        trend_lines = ["- 暂无可计算 R1-R3 趋势。"]

    return f"""# 阶段样本熵正式扩展结果摘要

## 处理范围

- scope：`{args.scope}`
- stages：`{', '.join(args.stages)}`
- include_r4：`{args.include_r4}`
- 原始 EEG 读取：已执行，因为命令包含 `--extract`。

## R1-R3 趋势摘要

{chr(10).join(trend_lines)}

## 写作边界

如果 R1-R3 样本熵仍总体偏向上升，可以写为：模拟空管疲劳诱导阶段伴随 EEG 动态复杂度升高趋势，提示该任务情境不同于典型单调驾驶困倦疲劳中的复杂度下降模式。

不能写为：样本熵越高说明疲劳越低，或样本熵已经可以单独衡量疲劳程度。
"""


def main() -> None:
    args = parse_args()
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    NOTES_DIR.mkdir(parents=True, exist_ok=True)

    stage_codes = list(args.stages)
    if args.include_r4 and "R4" not in stage_codes:
        stage_codes.append("R4")
    selected_windows = {STAGE_CODE_TO_WINDOW[code] for code in stage_codes}
    scope_pairs, scope_labels = load_scope_pairs(args)

    alignment_rows = read_csv_rows(ALIGNMENT_CSV)
    inventory_rows = read_csv_rows(INVENTORY_CSV)
    inventory_map = {
        (row["subject"], row["condition"], row["vhdr_file"]): row
        for row in inventory_rows
    }
    epoch_plan = build_stage_epoch_plan(
        alignment_rows=alignment_rows,
        inventory_map=inventory_map,
        scope_pairs=scope_pairs,
        selected_subjects=set(args.subjects),
        selected_conditions=set(args.conditions),
        selected_windows=selected_windows,
        min_coverage_ratio=args.min_coverage,
        epoch_length_ms=args.epoch_length_s * 1000,
        max_epochs_per_stage=args.max_epochs_per_stage,
        scope_label=args.scope,
    )
    pd.DataFrame(epoch_plan).to_csv(
        DATA_DIR / f"{args.output_prefix}_epoch_plan.csv",
        index=False,
        encoding="utf-8-sig",
    )

    if not args.extract:
        (NOTES_DIR / f"{args.output_prefix}_plan.md").write_text(
            build_plan_markdown(epoch_plan, scope_labels, args),
            encoding="utf-8",
        )
        print(f"Epochs planned: {len(epoch_plan)}")
        print("Plan-only mode: raw EEG was not read.")
        print(f"Outputs written to: {UNIT_DIR}")
        return

    config = load_config(CONFIG_PATH)
    behavior_df = read_csv(BEHAVIOR_CSV)
    epoch_features, session_features = extract_stage_entropy(epoch_plan, inventory_map, config)
    session_df = pd.DataFrame(session_features)
    trend_df = summarize_stage_trends(session_df, behavior_df)
    group_stage = summarize_group_stage(session_df)

    pd.DataFrame(epoch_features).to_csv(
        DATA_DIR / f"{args.output_prefix}_epoch_features.csv",
        index=False,
        encoding="utf-8-sig",
    )
    session_df.to_csv(
        DATA_DIR / f"{args.output_prefix}_session_features.csv",
        index=False,
        encoding="utf-8-sig",
    )
    trend_df.to_csv(
        DATA_DIR / f"{args.output_prefix}_trend_summary.csv",
        index=False,
        encoding="utf-8-sig",
    )
    group_stage.to_csv(
        DATA_DIR / f"{args.output_prefix}_group_stage_summary.csv",
        index=False,
        encoding="utf-8-sig",
    )
    (NOTES_DIR / f"{args.output_prefix}_result_summary.md").write_text(
        build_result_markdown(group_stage, trend_df, args),
        encoding="utf-8",
    )

    print(f"Epochs planned: {len(epoch_plan)}")
    print(f"Epoch feature rows: {len(epoch_features)}")
    print(f"Session feature rows: {len(session_features)}")
    print(f"Outputs written to: {UNIT_DIR}")


if __name__ == "__main__":
    main()

