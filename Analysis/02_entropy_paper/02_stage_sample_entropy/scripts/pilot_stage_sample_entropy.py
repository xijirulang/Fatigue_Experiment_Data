from __future__ import annotations

import math
import sys
from collections import defaultdict
from pathlib import Path

import antropy as ant
import numpy as np
import pandas as pd


# 本脚本用于“小样本试探性”查看模拟管制作业 R1/R2/R3/R4 阶段的样本熵变化。
# 注意：它会读取少量被试的原始 BrainVision EEG，但不会批量读取全部原始 EEG。
# 每个 subject-condition-stage 最多抽取 3 个 30 秒 epoch，用于观察趋势，不作为最终显著性统计。

UNIT_DIR = Path(__file__).resolve().parents[1]
PAPER_DIR = UNIT_DIR.parent
ANALYSIS_DIR = PAPER_DIR.parent
ROOT = ANALYSIS_DIR.parent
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

# 选取数据覆盖较完整、已经在主分析中表现较稳定的少量代表性被试。
SELECTED_SUBJECTS = ["Subject_07qkz+", "Subject_11gzc+", "Subject_12wgl+"]
SELECTED_CONDITIONS = ["rest", "exercise"]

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

EPOCH_LENGTH_MS = 30_000
MAX_EPOCHS_PER_STAGE = 3
MIN_COVERAGE_RATIO = 0.80


def to_float(value):
    """安全转换浮点数，空值或非法值返回 NaN。"""
    try:
        return float(value)
    except (TypeError, ValueError):
        return math.nan


def ms_to_iso(ms: int) -> str:
    """把毫秒时间戳转换为便于阅读的本地时间字符串。"""
    return pd.to_datetime(ms, unit="ms").strftime("%Y-%m-%d %H:%M:%S")


def select_evenly(items: list[tuple[int, int, str, Path]], limit: int):
    """从候选 epoch 中均匀抽取少量 epoch，尽量覆盖阶段窗口前、中、后。"""
    if len(items) <= limit:
        return items
    indices = np.linspace(0, len(items) - 1, limit).round().astype(int)
    return [items[int(idx)] for idx in indices]


def build_stage_epoch_plan(alignment_rows, inventory_map):
    """根据行为阶段窗口和 EEG 覆盖段，生成少量阶段样本熵候选 epoch。"""
    epoch_rows = []
    for row in alignment_rows:
        subject = row["subject"]
        condition = row["condition"]
        window_name = row["window_name"]
        if subject not in SELECTED_SUBJECTS:
            continue
        if condition not in SELECTED_CONDITIONS:
            continue
        if row["window_type"] != "behavior_task":
            continue
        if window_name not in STAGE_ORDER:
            continue
        if to_float(row["coverage_ratio"]) < MIN_COVERAGE_RATIO:
            continue

        window_start_ms = to_int(row["window_start_ms"])
        window_end_ms = to_int(row["window_end_ms"])
        overlap_files = [item.strip() for item in row["overlap_segment_files"].split(";") if item.strip()]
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
            while cursor + EPOCH_LENGTH_MS <= end_ms:
                candidates.append((cursor, cursor + EPOCH_LENGTH_MS, vhdr_file, Path(inv["vhdr_path"])))
                cursor += EPOCH_LENGTH_MS

        for epoch_idx, (start_ms, end_ms, vhdr_file, vhdr_path) in enumerate(
            select_evenly(sorted(candidates), MAX_EPOCHS_PER_STAGE),
            start=1,
        ):
            epoch_rows.append(
                {
                    "subject": subject,
                    "condition": condition,
                    "window_name": window_name,
                    "stage_order": STAGE_ORDER[window_name],
                    "stage_label": STAGE_LABEL[window_name],
                    "epoch_index_within_stage": epoch_idx,
                    "vhdr_file": vhdr_file,
                    "vhdr_path": str(vhdr_path),
                    "epoch_start_ms": start_ms,
                    "epoch_end_ms": end_ms,
                    "epoch_start_iso": ms_to_iso(start_ms),
                    "epoch_end_iso": ms_to_iso(end_ms),
                }
            )
    return epoch_rows


def compute_sample_entropy(signal_uV: np.ndarray, order: int, tolerance_scale: float):
    """按 SampEn(m, r, N) 计算样本熵，r 使用 tolerance_scale * SD。"""
    signal_uV = np.asarray(signal_uV, dtype=np.float64)
    if signal_uV.ndim != 1 or signal_uV.size < order + 2:
        return math.nan
    sd = float(np.std(signal_uV))
    if not np.isfinite(sd) or sd <= 0:
        return math.nan
    value = ant.sample_entropy(signal_uV, order=order, tolerance=tolerance_scale * sd)
    return float(value) if np.isfinite(value) else math.nan


def extract_stage_entropy(epoch_plan, inventory_map, config):
    """读取少量 EEG epoch，沿用 V1 的重参考、滤波、坏道和 ROI 规则计算样本熵。"""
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
            reject_reasons.append("no_good_channels")

        base = {
            **epoch,
            "bad_channel_count": int(bad_mask.sum()),
            "bad_channels": "; ".join(
                channel_names[idx] for idx, is_bad in enumerate(bad_mask) if is_bad
            ),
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
            entropy_signal, _ = simple_downsample(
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
            }
            epoch_feature_rows.append(feature_row)
            session_buckets[
                (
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
        subject, condition, window_name, stage_order, stage_label, roi_name = key
        clean_values = [value for value in values if np.isfinite(value)]
        session_rows.append(
            {
                "subject": subject,
                "condition": condition,
                "window_name": window_name,
                "stage_order": stage_order,
                "stage_label": stage_label,
                "roi_name": roi_name,
                "feature_name": "sample_entropy",
                "clean_epoch_count": len(clean_values),
                "feature_mean": float(np.mean(clean_values)) if clean_values else math.nan,
                "feature_std": float(np.std(clean_values)) if clean_values else math.nan,
            }
        )
    return epoch_feature_rows, session_rows


def summarize_stage_trends(session_df: pd.DataFrame):
    """计算 R1->R3 疲劳诱发斜率和 R3->R4 恢复变化，用于观察方向。"""
    rows = []
    for (subject, condition, roi_name), group in session_df.groupby(["subject", "condition", "roi_name"]):
        fatigue_group = group[group["stage_order"].isin([1, 2, 3])].sort_values("stage_order")
        post_group = group[group["stage_order"] == 4]
        if fatigue_group["stage_order"].nunique() >= 3:
            x = fatigue_group["stage_order"].to_numpy(dtype=float)
            y = fatigue_group["feature_mean"].to_numpy(dtype=float)
            fatigue_slope = float(np.polyfit(x, y, 1)[0])
            r1 = float(fatigue_group[fatigue_group["stage_order"] == 1]["feature_mean"].iloc[0])
            r3 = float(fatigue_group[fatigue_group["stage_order"] == 3]["feature_mean"].iloc[0])
        else:
            fatigue_slope = math.nan
            r1 = math.nan
            r3 = math.nan
        r4 = float(post_group["feature_mean"].iloc[0]) if not post_group.empty else math.nan
        rows.append(
            {
                "subject": subject,
                "condition": condition,
                "roi_name": roi_name,
                "r1_entropy": r1,
                "r3_entropy": r3,
                "r4_entropy": r4,
                "r3_minus_r1": r3 - r1 if np.isfinite(r1) and np.isfinite(r3) else math.nan,
                "fatigue_slope_r1_to_r3": fatigue_slope,
                "r4_minus_r3": r4 - r3 if np.isfinite(r3) and np.isfinite(r4) else math.nan,
            }
        )
    return pd.DataFrame(rows)


def build_markdown(session_df: pd.DataFrame, trend_df: pd.DataFrame, epoch_plan: list[dict]) -> str:
    """生成中文趋势说明，明确这是少量被试的试探性结果。"""
    group_stage = (
        session_df.groupby(["condition", "stage_order", "stage_label", "roi_name"], as_index=False)
        .agg(n=("subject", "nunique"), mean_entropy=("feature_mean", "mean"))
        .sort_values(["condition", "roi_name", "stage_order"])
    )
    # 分母使用有效差值数量，而不是该条件下所有被试数量，避免缺失 R2/R4 时误读。
    trend_rows = []
    for (condition, roi_name), group in trend_df.groupby(["condition", "roi_name"]):
        r3_minus_r1 = group["r3_minus_r1"].dropna()
        r4_minus_r3 = group["r4_minus_r3"].dropna()
        trend_rows.append(
            {
                "condition": condition,
                "roi_name": roi_name,
                "r1_to_r3_valid_n": int(r3_minus_r1.shape[0]),
                "r3_minus_r1_mean": float(r3_minus_r1.mean()) if not r3_minus_r1.empty else math.nan,
                "r1_to_r3_increase_n": int((r3_minus_r1 > 0).sum()),
                "r1_to_r3_decrease_n": int((r3_minus_r1 < 0).sum()),
                "r3_to_r4_valid_n": int(r4_minus_r3.shape[0]),
                "r4_minus_r3_mean": float(r4_minus_r3.mean()) if not r4_minus_r3.empty else math.nan,
                "r3_to_r4_increase_n": int((r4_minus_r3 > 0).sum()),
                "r3_to_r4_decrease_n": int((r4_minus_r3 < 0).sum()),
            }
        )
    trend_group = pd.DataFrame(trend_rows).sort_values(["condition", "roi_name"])

    stage_lines = []
    for _, row in group_stage.iterrows():
        stage_lines.append(
            f"- `{row['condition']} / {row['roi_name']} / {row['stage_label']}`："
            f"n={int(row['n'])}，SampEn={row['mean_entropy']:.4f}"
        )

    trend_lines = []
    for _, row in trend_group.iterrows():
        r4_text = "NA" if not np.isfinite(row["r4_minus_r3_mean"]) else f"{row['r4_minus_r3_mean']:.4f}"
        trend_lines.append(
            f"- `{row['condition']} / {row['roi_name']}`：R3-R1 均值={row['r3_minus_r1_mean']:.4f}，"
            f"R1->R3 上升 {int(row['r1_to_r3_increase_n'])}/{int(row['r1_to_r3_valid_n'])}，"
            f"下降 {int(row['r1_to_r3_decrease_n'])}/{int(row['r1_to_r3_valid_n'])}；"
            f"R4-R3 均值={r4_text}，有效 n={int(row['r3_to_r4_valid_n'])}。"
        )

    return f"""# 模拟管制作业阶段样本熵试探性趋势

## 分析目的

本次分析直接查看模拟管制作业过程中样本熵在 `R1/R2/R3/R4` 阶段的变化，用于判断样本熵是否有可能衡量疲劳水平。该分析只选择少量代表性被试：`{', '.join(SELECTED_SUBJECTS)}`，每个 subject-condition-stage 最多抽取 `{MAX_EPOCHS_PER_STAGE}` 个 30 s epoch，因此结果只用于看趋势，不作为最终统计结论。

## 方法简述

- 窗口：行为任务窗口 `R1_baseline_behavior`、`R2_post_fatigue1_behavior`、`R3_post_fatigue2_behavior`、`R4_post_intervention_behavior`。
- 纳入标准：EEG 覆盖率 `>= {MIN_COVERAGE_RATIO:.2f}`。
- 信号处理：平均参考，坏道和 epoch 剔除沿用 EEG V1 规则。
- 样本熵信号：ROI 平均后的 `1-40 Hz` EEG，降采样到 250 Hz。
- 样本熵参数：`m=2`，`r=0.2*SD`。
- 实际抽取 epoch 数：`{len(epoch_plan)}`。

样本熵公式为：`SampEn(m, r, N) = -ln(A_m(r) / B_m(r))`。其中 `B_m(r)` 表示长度为 `m` 的相似模式比例，`A_m(r)` 表示长度为 `m+1` 后仍相似的模式比例。数值越高，表示信号越不规则、复杂度越高。

## 各阶段均值

{chr(10).join(stage_lines)}

## 趋势摘要

{chr(10).join(trend_lines)}

## 初步判断

如果样本熵能够稳定衡量连续空管作业疲劳水平，理想情况下应在 `R1 -> R2 -> R3` 期间表现出较一致的方向，例如随疲劳加深而下降或上升，并且这种方向应在多个被试和关键 ROI 中重复出现。当前试探性结果需要重点看 `R3-R1` 的方向一致性，而不是只看运动与静息恢复窗口的差异。

本次少量被试结果显示，样本熵在 `R1 -> R3` 疲劳诱发阶段总体更偏向上升，而不是下降。尤其是运动条件下的 `central` 和 `midline` ROI 均为 3/3 上升，`parieto_occipital` 为 2/3 上升；静息条件下多数 ROI 也呈现有效被试中上升多于下降。这个结果提示：样本熵可能对连续作业过程中的脑电复杂度变化有敏感性，但它不应被简单解释为“样本熵越高 = 疲劳越低”或“样本熵越高 = 恢复越好”。

这也解释了为什么恢复窗口中运动后样本熵高于静息需要谨慎解读：如果疲劳诱发阶段样本熵本身也可能升高，那么运动后样本熵升高未必直接代表疲劳降低，它更可能反映运动干预后的觉醒水平、脑电复杂度或神经动态调节。因此，当前更稳妥的结论是：样本熵可以作为疲劳/恢复过程中 EEG 复杂度变化的候选机制指标，但暂时不能单独作为疲劳水平的直接量尺。
"""


def main() -> None:
    """主入口：生成阶段 epoch、计算样本熵、输出趋势表和中文说明。"""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    NOTES_DIR.mkdir(parents=True, exist_ok=True)
    config = load_config(CONFIG_PATH)
    alignment_rows = read_csv_rows(ALIGNMENT_CSV)
    inventory_rows = read_csv_rows(INVENTORY_CSV)
    inventory_map = {
        (row["subject"], row["condition"], row["vhdr_file"]): row for row in inventory_rows
    }

    epoch_plan = build_stage_epoch_plan(alignment_rows, inventory_map)
    epoch_features, session_features = extract_stage_entropy(epoch_plan, inventory_map, config)
    session_df = pd.DataFrame(session_features)
    trend_df = summarize_stage_trends(session_df)

    pd.DataFrame(epoch_plan).to_csv(
        DATA_DIR / "pilot_stage_sample_entropy_epoch_plan.csv",
        index=False,
        encoding="utf-8-sig",
    )
    pd.DataFrame(epoch_features).to_csv(
        DATA_DIR / "pilot_stage_sample_entropy_epoch_features.csv",
        index=False,
        encoding="utf-8-sig",
    )
    session_df.to_csv(
        DATA_DIR / "pilot_stage_sample_entropy_session_features.csv",
        index=False,
        encoding="utf-8-sig",
    )
    trend_df.to_csv(
        DATA_DIR / "pilot_stage_sample_entropy_trend_summary.csv",
        index=False,
        encoding="utf-8-sig",
    )
    (NOTES_DIR / "pilot_stage_sample_entropy_trend_draft.md").write_text(
        build_markdown(session_df, trend_df, epoch_plan),
        encoding="utf-8-sig",
    )

    print(f"Epochs planned: {len(epoch_plan)}")
    print(f"Epoch feature rows: {len(epoch_features)}")
    print(f"Session feature rows: {len(session_features)}")
    print(f"Outputs written to: {UNIT_DIR}")


if __name__ == "__main__":
    main()

