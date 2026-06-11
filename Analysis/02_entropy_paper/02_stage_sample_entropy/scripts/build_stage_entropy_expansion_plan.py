"""Build an expansion audit for stage-wise EEG sample entropy analysis.

This script only reads lightweight CSV files under Analysis/. It does not open
raw .eeg, .vhdr, Excel, or subject-level physiological files.
"""

from __future__ import annotations

import argparse
import math
from pathlib import Path

import pandas as pd


UNIT_DIR = Path(__file__).resolve().parents[1]
PAPER_DIR = UNIT_DIR.parent
ANALYSIS_DIR = PAPER_DIR.parent
DATA_DIR = UNIT_DIR / "data"
NOTES_DIR = UNIT_DIR / "notes"

ALIGNMENT_CSV = ANALYSIS_DIR / "00_audit" / "data" / "eeg_behavior_alignment.csv"
INVENTORY_CSV = ANALYSIS_DIR / "00_audit" / "data" / "eeg_file_inventory.csv"
BEHAVIOR_CSV = ANALYSIS_DIR / "01_behavior" / "data" / "behavior_session_metrics.csv"

STAGE_WINDOWS = {
    "R1_baseline_behavior": ("R1", "baseline", 1),
    "R2_post_fatigue1_behavior": ("R2", "fatigue_1", 2),
    "R3_post_fatigue2_behavior": ("R3", "fatigue_2", 3),
    "R4_post_intervention_behavior": ("R4", "post_intervention", 4),
}


def read_csv(path: Path) -> pd.DataFrame:
    if not path.exists():
        raise FileNotFoundError(f"Required file not found: {path}")
    return pd.read_csv(path)


def to_number(value) -> float:
    try:
        return float(value)
    except (TypeError, ValueError):
        return math.nan


def estimate_epoch_count(
    row: pd.Series,
    inventory_map: dict[tuple[str, str, str], pd.Series],
    epoch_length_ms: int,
) -> int:
    """Estimate available non-overlapping epochs from audited overlaps only."""
    overlap_files = [
        item.strip()
        for item in str(row.get("overlap_segment_files", "")).split(";")
        if item.strip()
    ]
    window_start_ms = int(round(to_number(row["window_start_ms"])))
    window_end_ms = int(round(to_number(row["window_end_ms"])))
    count = 0
    for vhdr_file in overlap_files:
        inv = inventory_map.get((row["subject"], row["condition"], vhdr_file))
        if inv is None:
            continue
        segment_start_ms = int(round(to_number(inv["recording_start_ms"])))
        segment_end_ms = int(round(to_number(inv["recording_end_ms"])))
        start_ms = max(window_start_ms, segment_start_ms)
        end_ms = min(window_end_ms, segment_end_ms)
        if end_ms <= start_ms:
            continue
        count += max(0, (end_ms - start_ms) // epoch_length_ms)
    return int(count)


def build_availability(
    alignment_df: pd.DataFrame,
    inventory_df: pd.DataFrame,
    min_coverage: float,
    epoch_length_s: int,
    min_epochs_per_stage: int,
) -> pd.DataFrame:
    inventory_map = {
        (row["subject"], row["condition"], row["vhdr_file"]): row
        for _, row in inventory_df.iterrows()
    }
    epoch_length_ms = epoch_length_s * 1000
    rows = []
    stage_df = alignment_df[
        (alignment_df["window_type"] == "behavior_task")
        & (alignment_df["window_name"].isin(STAGE_WINDOWS))
    ].copy()

    for _, row in stage_df.iterrows():
        stage_code, behavior_stage, stage_order = STAGE_WINDOWS[row["window_name"]]
        coverage_ratio = to_number(row["coverage_ratio"])
        candidate_epochs = estimate_epoch_count(row, inventory_map, epoch_length_ms)
        eligible = (
            coverage_ratio >= min_coverage
            and candidate_epochs >= min_epochs_per_stage
        )
        if coverage_ratio < min_coverage:
            reason = "coverage_below_threshold"
        elif candidate_epochs < min_epochs_per_stage:
            reason = "not_enough_candidate_epochs"
        else:
            reason = "eligible"
        rows.append(
            {
                "subject": row["subject"],
                "condition": row["condition"],
                "stage_code": stage_code,
                "behavior_stage": behavior_stage,
                "stage_order": stage_order,
                "window_name": row["window_name"],
                "window_duration_s": to_number(row["window_duration_s"]),
                "coverage_ratio": coverage_ratio,
                "coverage_status": row.get("coverage_status", ""),
                "overlap_segment_count": row.get("overlap_segment_count", ""),
                "overlap_segment_files": row.get("overlap_segment_files", ""),
                "candidate_epoch_count": candidate_epochs,
                "eligible_for_stage_entropy": eligible,
                "exclusion_reason": reason,
            }
        )
    return pd.DataFrame(rows).sort_values(["subject", "condition", "stage_order"])


def build_subject_condition_summary(
    availability_df: pd.DataFrame,
    behavior_df: pd.DataFrame,
    max_epochs_per_stage: int,
) -> pd.DataFrame:
    behavior_lookup = {
        (row["subject"], row["condition"], row["stage"]): row
        for _, row in behavior_df.iterrows()
    }
    rows = []
    for (subject, condition), group in availability_df.groupby(["subject", "condition"]):
        stage_map = {
            row["stage_code"]: row
            for _, row in group.iterrows()
        }
        r1_ok = bool(stage_map.get("R1", {}).get("eligible_for_stage_entropy", False))
        r2_ok = bool(stage_map.get("R2", {}).get("eligible_for_stage_entropy", False))
        r3_ok = bool(stage_map.get("R3", {}).get("eligible_for_stage_entropy", False))
        r4_ok = bool(stage_map.get("R4", {}).get("eligible_for_stage_entropy", False))
        fatigue_chain_ok = r1_ok and r2_ok and r3_ok
        recovery_chain_ok = r3_ok and r4_ok
        planned_r1_r3_epochs = 0
        planned_r1_r4_epochs = 0
        for stage_code in ["R1", "R2", "R3"]:
            row = stage_map.get(stage_code)
            if row is not None and bool(row["eligible_for_stage_entropy"]):
                planned_r1_r3_epochs += min(int(row["candidate_epoch_count"]), max_epochs_per_stage)
        for stage_code in ["R1", "R2", "R3", "R4"]:
            row = stage_map.get(stage_code)
            if row is not None and bool(row["eligible_for_stage_entropy"]):
                planned_r1_r4_epochs += min(int(row["candidate_epoch_count"]), max_epochs_per_stage)

        r1_behavior = behavior_lookup.get((subject, condition, "baseline"))
        r3_behavior = behavior_lookup.get((subject, condition, "fatigue_2"))
        sp_r3_minus_r1 = math.nan
        pvt_r3_minus_r1 = math.nan
        if r1_behavior is not None and r3_behavior is not None:
            sp_r3_minus_r1 = to_number(r3_behavior["sp_fatigue_score"]) - to_number(
                r1_behavior["sp_fatigue_score"]
            )
            pvt_r3_minus_r1 = to_number(r3_behavior["pvt_rt_median_ms"]) - to_number(
                r1_behavior["pvt_rt_median_ms"]
            )

        rows.append(
            {
                "subject": subject,
                "condition": condition,
                "r1_eligible": r1_ok,
                "r2_eligible": r2_ok,
                "r3_eligible": r3_ok,
                "r4_eligible": r4_ok,
                "fatigue_chain_r1_r2_r3_ok": fatigue_chain_ok,
                "recovery_chain_r3_r4_ok": recovery_chain_ok,
                "planned_r1_r3_epoch_count": planned_r1_r3_epochs,
                "planned_r1_r4_epoch_count": planned_r1_r4_epochs,
                "sp_r3_minus_r1": sp_r3_minus_r1,
                "pvt_median_rt_r3_minus_r1_ms": pvt_r3_minus_r1,
            }
        )
    return pd.DataFrame(rows).sort_values(["subject", "condition"])


def build_markdown(
    availability_df: pd.DataFrame,
    summary_df: pd.DataFrame,
    min_coverage: float,
    epoch_length_s: int,
    min_epochs_per_stage: int,
    max_epochs_per_stage: int,
) -> str:
    stage_counts = (
        availability_df.groupby(["stage_code", "condition"])["eligible_for_stage_entropy"]
        .sum()
        .reset_index()
    )
    fatigue_ready = summary_df[summary_df["fatigue_chain_r1_r2_r3_ok"]]
    recovery_ready = summary_df[summary_df["recovery_chain_r3_r4_ok"]]
    paired_subjects = (
        fatigue_ready.groupby("subject")["condition"].nunique()
        .loc[lambda s: s >= 2]
        .index.tolist()
    )

    stage_lines = []
    for _, row in stage_counts.iterrows():
        stage_lines.append(
            f"- {row['condition']} / {row['stage_code']}："
            f"{int(row['eligible_for_stage_entropy'])} 个 subject-condition 可用"
        )

    ready_lines = []
    for _, row in fatigue_ready.iterrows():
        ready_lines.append(
            f"- {row['subject']} / {row['condition']}：计划 R1-R3 epoch "
            f"{int(row['planned_r1_r3_epoch_count'])} 个；"
            f"S-P R3-R1={row['sp_r3_minus_r1']:.3f}，"
            f"PVT R3-R1={row['pvt_median_rt_r3_minus_r1_ms']:.3f} ms"
        )

    return f"""# 阶段样本熵扩展可行性审计

## 审计目的

本审计用于在读取更多原始 EEG 前，确认哪些被试和条件具备 R1/R2/R3 阶段样本熵分析条件。该脚本只读取已有轻量 CSV，不读取 `.eeg`、`.vhdr`、`.xls` 或 `.xlsx` 原始文件。

## 纳入规则

- 阶段窗口：R1 基线、R2 第一轮疲劳诱导后、R3 第二轮疲劳诱导后；R4 仅作为恢复扩展。
- EEG 覆盖率阈值：`coverage_ratio >= {min_coverage:.2f}`。
- epoch 长度：`{epoch_length_s}` 秒。
- 每个 subject-condition-stage 至少需要 `{min_epochs_per_stage}` 个候选 epoch。
- 正式提取时每阶段最多保留 `{max_epochs_per_stage}` 个 epoch，用于控制不同被试的贡献权重。

## 各阶段可用数量

{chr(10).join(stage_lines)}

## R1-R3 疲劳链条完整的 subject-condition

共 `{fatigue_ready.shape[0]}` 个 subject-condition 具备 R1/R2/R3 完整分析条件。

{chr(10).join(ready_lines)}

## 配对条件可用性

同时具备 rest 和 exercise 的 R1-R3 完整链条被试数：`{len(paired_subjects)}`。

配对被试：{', '.join(paired_subjects) if paired_subjects else '暂无'}。

## 下一步授权点

若要真正扩展样本熵结果，需要读取上述 subject-condition 对应窗口覆盖的少量 BrainVision EEG epoch。建议先按本审计表中的 R1-R3 完整链条运行，不一次性读取所有原始生理数据。
"""


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--min-coverage", type=float, default=0.80)
    parser.add_argument("--epoch-length-s", type=int, default=30)
    parser.add_argument("--min-epochs-per-stage", type=int, default=3)
    parser.add_argument("--max-epochs-per-stage", type=int, default=3)
    args = parser.parse_args()

    DATA_DIR.mkdir(parents=True, exist_ok=True)
    NOTES_DIR.mkdir(parents=True, exist_ok=True)

    alignment_df = read_csv(ALIGNMENT_CSV)
    inventory_df = read_csv(INVENTORY_CSV)
    behavior_df = read_csv(BEHAVIOR_CSV)

    availability_df = build_availability(
        alignment_df=alignment_df,
        inventory_df=inventory_df,
        min_coverage=args.min_coverage,
        epoch_length_s=args.epoch_length_s,
        min_epochs_per_stage=args.min_epochs_per_stage,
    )
    summary_df = build_subject_condition_summary(
        availability_df=availability_df,
        behavior_df=behavior_df,
        max_epochs_per_stage=args.max_epochs_per_stage,
    )

    availability_df.to_csv(
        DATA_DIR / "stage_entropy_expansion_epoch_availability.csv",
        index=False,
        encoding="utf-8-sig",
    )
    summary_df.to_csv(
        DATA_DIR / "stage_entropy_expansion_subject_condition_summary.csv",
        index=False,
        encoding="utf-8-sig",
    )
    (NOTES_DIR / "stage_entropy_expansion_audit.md").write_text(
        build_markdown(
            availability_df=availability_df,
            summary_df=summary_df,
            min_coverage=args.min_coverage,
            epoch_length_s=args.epoch_length_s,
            min_epochs_per_stage=args.min_epochs_per_stage,
            max_epochs_per_stage=args.max_epochs_per_stage,
        ),
        encoding="utf-8",
    )

    print(f"Availability rows: {availability_df.shape[0]}")
    print(
        "Fatigue-ready subject-condition rows: "
        f"{int(summary_df['fatigue_chain_r1_r2_r3_ok'].sum())}"
    )
    print(f"Outputs written to: {UNIT_DIR}")


if __name__ == "__main__":
    main()

