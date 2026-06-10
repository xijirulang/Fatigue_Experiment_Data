from __future__ import annotations

import math
from pathlib import Path

import numpy as np
import pandas as pd


# 本脚本只读取已经生成的汇总 CSV，不读取原始 .eeg、.xls 或 .xlsx 文件。
# 目的：评估当前已有样本熵结果是否足以回答“连续空管作业疲劳水平”的问题。

UNIT_DIR = Path(__file__).resolve().parents[1]
PAPER_DIR = UNIT_DIR.parent
ANALYSIS_DIR = PAPER_DIR.parent
ROOT = ANALYSIS_DIR.parent
DATA_DIR = UNIT_DIR / "data"
NOTES_DIR = UNIT_DIR / "notes"
BEHAVIOR_OUTPUT_DIR = PAPER_DIR / "01_behavior_fatigue_validation" / "data"

ENTROPY_SESSION_CSV = (
    ANALYSIS_DIR / "eeg_v1" / "features_v1" / "eeg_v1_entropy_session_features.csv"
)
ENTROPY_EPOCH_CSV = (
    ANALYSIS_DIR / "eeg_v1" / "features_v1" / "eeg_v1_entropy_epoch_features.csv"
)
ENTROPY_PAIRED_CSV = (
    ANALYSIS_DIR
    / "eeg_v1"
    / "features_v1"
    / "eeg_v1_entropy_paired_subject_deltas.csv"
)
BEHAVIOR_STAGE_CSV = ANALYSIS_DIR / "01_behavior" / "data" / "behavior_session_metrics.csv"
STAGE_MANIFEST_CSV = (
    ANALYSIS_DIR / "99_archive" / "paper_directions_2026-05-31" / "stage_label_manifest.csv"
)


def fmt_float(value: float, digits: int = 4) -> str:
    """把浮点数格式化为论文草稿中更容易阅读的形式。"""
    if value is None or not np.isfinite(value):
        return "NA"
    return f"{value:.{digits}f}"


def read_csv(path: Path) -> pd.DataFrame:
    """统一读取 CSV，并在缺失时给出明确报错。"""
    if not path.exists():
        raise FileNotFoundError(f"Required file not found: {path}")
    return pd.read_csv(path)


def summarize_behavior_stages(behavior_df: pd.DataFrame) -> pd.DataFrame:
    """汇总 R1/R2/R3/R4 行为阶段，为样本熵解释提供疲劳诱发背景。"""
    metrics = [
        "sp_fatigue_score",
        "pvt_rt_median_ms",
        "nback_rt_median_ms",
        "stroop_rt_median_ms",
    ]
    rows = []
    for stage, group in behavior_df.groupby("stage", sort=False):
        row = {"stage": stage, "session_n": int(len(group))}
        for metric in metrics:
            values = pd.to_numeric(group[metric], errors="coerce")
            row[f"{metric}_mean"] = float(values.mean())
            row[f"{metric}_median"] = float(values.median())
            row[f"{metric}_valid_n"] = int(values.notna().sum())
        rows.append(row)
    return pd.DataFrame(rows)


def summarize_entropy_recovery_window(session_df: pd.DataFrame) -> pd.DataFrame:
    """汇总当前已有样本熵 session 结果；注意该结果只覆盖 R3 到 R4 之间的恢复窗口。"""
    summary = (
        session_df.groupby(["condition", "roi_name"], as_index=False)
        .agg(
            subject_n=("subject", "nunique"),
            session_rows=("feature_mean", "size"),
            clean_epoch_total=("clean_epoch_count", "sum"),
            sample_entropy_mean=("feature_mean", "mean"),
            sample_entropy_sd=("feature_mean", "std"),
            sample_entropy_median=("feature_mean", "median"),
        )
        .sort_values(["roi_name", "condition"])
    )
    return summary


def summarize_paired_directions(paired_df: pd.DataFrame) -> pd.DataFrame:
    """汇总配对被试中 exercise-rest 样本熵差异的方向一致性。"""
    rows = []
    for roi, group in paired_df.groupby("roi_name"):
        deltas = pd.to_numeric(group["exercise_minus_rest"], errors="coerce").dropna()
        rows.append(
            {
                "roi_name": roi,
                "paired_n": int(deltas.shape[0]),
                "exercise_minus_rest_mean": float(deltas.mean()),
                "exercise_minus_rest_sd": float(deltas.std()),
                "exercise_higher_n": int((deltas > 0).sum()),
                "exercise_lower_n": int((deltas < 0).sum()),
            }
        )
    return pd.DataFrame(rows).sort_values("roi_name")


def summarize_recovery_epoch_trend(epoch_df: pd.DataFrame) -> pd.DataFrame:
    """把恢复窗口按 epoch 顺序估计线性趋势，判断干预期间样本熵是否随时间变化。"""
    rows = []
    clean_df = epoch_df[epoch_df["artifact_status"].fillna("") == "clean"].copy()
    clean_df["epoch_index"] = pd.to_numeric(clean_df["epoch_index"], errors="coerce")
    clean_df["feature_value"] = pd.to_numeric(clean_df["feature_value"], errors="coerce")
    clean_df = clean_df.dropna(subset=["epoch_index", "feature_value"])

    for (subject, condition, roi), group in clean_df.groupby(["subject", "condition", "roi_name"]):
        if group["epoch_index"].nunique() < 3:
            continue
        x = group["epoch_index"].to_numpy(dtype=float)
        y = group["feature_value"].to_numpy(dtype=float)
        slope = float(np.polyfit(x, y, 1)[0])
        rows.append(
            {
                "subject": subject,
                "condition": condition,
                "roi_name": roi,
                "epoch_n": int(group.shape[0]),
                "slope_per_epoch": slope,
                "first_epoch_entropy": float(group.sort_values("epoch_index").iloc[0]["feature_value"]),
                "last_epoch_entropy": float(group.sort_values("epoch_index").iloc[-1]["feature_value"]),
            }
        )

    trend_df = pd.DataFrame(rows)
    if trend_df.empty:
        return trend_df

    # 这里的斜率只用于描述恢复窗口内部趋势，不代表 R1/R2/R3/R4 疲劳阶段变化。
    return (
        trend_df.groupby(["condition", "roi_name"], as_index=False)
        .agg(
            subject_session_n=("subject", "nunique"),
            mean_slope_per_epoch=("slope_per_epoch", "mean"),
            median_slope_per_epoch=("slope_per_epoch", "median"),
            positive_slope_n=("slope_per_epoch", lambda s: int((s > 0).sum())),
            negative_slope_n=("slope_per_epoch", lambda s: int((s < 0).sum())),
        )
        .sort_values(["roi_name", "condition"])
    )


def build_draft(
    behavior_stage: pd.DataFrame,
    entropy_summary: pd.DataFrame,
    paired_summary: pd.DataFrame,
    recovery_trend: pd.DataFrame,
    session_df: pd.DataFrame,
    stage_manifest_df: pd.DataFrame,
) -> str:
    """生成中文论文初稿，明确区分现有证据和后续需要补提取的证据。"""
    window_names = sorted(session_df["window_name"].dropna().unique().tolist())
    entropy_subjects = sorted(session_df["subject"].dropna().unique().tolist())
    stage_counts = stage_manifest_df["stage"].value_counts().to_dict()

    po_row = paired_summary[paired_summary["roi_name"] == "parieto_occipital"].iloc[0]
    frontal_row = paired_summary[paired_summary["roi_name"] == "frontal"].iloc[0]
    central_row = paired_summary[paired_summary["roi_name"] == "central"].iloc[0]
    midline_row = paired_summary[paired_summary["roi_name"] == "midline"].iloc[0]

    behavior_lines = []
    stage_order = ["baseline", "fatigue_1", "fatigue_2", "post_intervention"]
    for stage in stage_order:
        rows = behavior_stage[behavior_stage["stage"] == stage]
        if rows.empty:
            continue
        row = rows.iloc[0]
        behavior_lines.append(
            f"- `{stage}`：session={int(row['session_n'])}，主观疲劳均值="
            f"{fmt_float(row['sp_fatigue_score_mean'])}，PVT 中位反应时均值="
            f"{fmt_float(row['pvt_rt_median_ms_mean'], 1)} ms，Stroop 中位反应时均值="
            f"{fmt_float(row['stroop_rt_median_ms_mean'], 1)} ms。"
        )

    entropy_lines = []
    for _, row in paired_summary.iterrows():
        entropy_lines.append(
            f"- `{row['roi_name']}`：exercise-rest={fmt_float(row['exercise_minus_rest_mean'])}，"
            f"运动高于静息 {int(row['exercise_higher_n'])}/{int(row['paired_n'])}，"
            f"运动低于静息 {int(row['exercise_lower_n'])}/{int(row['paired_n'])}。"
        )

    trend_lines = []
    for _, row in recovery_trend.iterrows():
        trend_lines.append(
            f"- `{row['condition']} / {row['roi_name']}`：平均斜率="
            f"{fmt_float(row['mean_slope_per_epoch'], 6)} / epoch，正斜率 "
            f"{int(row['positive_slope_n'])}/{int(row['subject_session_n'])}。"
        )

    draft = f"""# 样本熵能否衡量连续空管作业疲劳水平：阶段性评估初稿

## 1. 问题定位

本节评估 EEG 样本熵是否能够作为连续空管模拟作业中疲劳水平的指标。需要先区分两个问题：第一，样本熵在理论上是否可以反映脑电信号复杂度；第二，当前实验数据是否已经覆盖了 `R1/R2/R3/R4` 四个阶段，从而足以判断样本熵是否随连续作业疲劳逐步变化。

根据现有产物，本轮样本熵结果来自 `{', '.join(window_names)}`，也就是 `R3 结束 -> R4 开始` 的干预/恢复窗口。当前样本熵并未覆盖 `baseline`、`fatigue_1`、`fatigue_2`、`post_intervention` 四个行为任务窗口本身。因此，现有数据可以评估“干预恢复窗口内运动与静息的样本熵差异”，但还不能直接证明“样本熵随连续空管作业疲劳水平从 R1 到 R3 单调变化”。

## 2. 样本熵计算公式

设一段 EEG 时间序列为：

`x(1), x(2), ..., x(N)`

给定嵌入维数 `m` 和容差 `r`，先构造长度为 `m` 的向量：

`X_i^m = [x(i), x(i+1), ..., x(i+m-1)]`，其中 `i = 1, 2, ..., N-m+1`。

两个向量之间的距离通常取最大范数：

`d[X_i^m, X_j^m] = max_k |x(i+k)-x(j+k)|`，其中 `k = 0, 1, ..., m-1`。

记 `B_m(r)` 为所有不同向量对 `i != j` 中，长度 `m` 模式距离不超过 `r` 的匹配比例；记 `A_m(r)` 为长度 `m+1` 模式距离不超过 `r` 的匹配比例。样本熵定义为：

`SampEn(m, r, N) = -ln(A_m(r) / B_m(r))`

等价地说，样本熵衡量的是：已经在长度 `m` 上相似的模式，在扩展到 `m+1` 后仍然相似的条件概率的负对数。数值越高，表示信号越不规则、复杂度越高；数值越低，表示信号更规则或更可预测。本项目当前使用清洗后的 `1-40 Hz` ROI 平均 EEG 信号计算样本熵，容差按信号标准差比例设定。

## 3. 行为阶段背景

行为文件已经覆盖四个阶段，阶段清单中各阶段数量为：{stage_counts}。行为指标可作为判断疲劳诱发是否成立的主要证据：

{chr(10).join(behavior_lines)}

从行为结果看，连续模拟作业后部分反应时和主观疲劳指标出现上升，说明疲劳诱发总体上有依据。但这些行为阶段目前还没有对应的 EEG 样本熵阶段值，因此不能把行为阶段变化直接等同为样本熵阶段变化。

## 4. 当前样本熵结果能看出的趋势

现有样本熵纳入被试数为 `{len(entropy_subjects)}`，其中可进行 exercise-rest 配对比较的主分析被试为 `{int(po_row['paired_n'])}`。恢复窗口内的配对方向如下：

{chr(10).join(entropy_lines)}

最稳定的结果出现在 `parieto_occipital` ROI：运动条件下样本熵高于静息条件，且 `{int(po_row['exercise_higher_n'])}/{int(po_row['paired_n'])}` 名配对被试同向。该结果与已观察到的枕顶区 `beta` 相对功率升高、`theta/beta` 降低可以形成机制解释：运动恢复后，后部 ROI 的脑电复杂度可能提高，疲劳相关的低频优势或高预测性状态可能有所缓解。

不过，其他 ROI 的方向并不稳定。`frontal` ROI 组均值略高，但只有 `{int(frontal_row['exercise_higher_n'])}/{int(frontal_row['paired_n'])}` 名被试同向；`central` ROI 组均值略低，方向为 `{int(central_row['exercise_higher_n'])}/{int(central_row['paired_n'])}` 名运动更高；`midline` ROI 差异接近零，方向也不稳定。这说明样本熵不是一个在所有脑区都一致变化的全局疲劳指标，更适合作为 ROI 依赖的机制性指标。

## 5. 恢复窗口内部时间趋势

为了进一步检查样本熵是否呈现随时间变化的趋势，本脚本按 30 s epoch 顺序估计了恢复窗口内部的线性斜率。该分析只能说明 `R3 -> R4` 之间干预窗口内部是否有上升或下降趋势，不能代表 R1/R2/R3/R4 四阶段疲劳进展。

{chr(10).join(trend_lines)}

如果恢复窗口内部斜率很小或方向不一致，说明样本熵在短时间恢复窗内可能受个体差异、ROI、伪迹剔除和干预状态影响较大；如果某一 ROI 在运动条件下持续正斜率且多名被试同向，则可作为后续重点追踪对象。

## 6. 对“样本熵能否衡量疲劳水平”的当前判断

当前不建议把样本熵单独表述为“可以直接衡量连续空管作业疲劳水平”的主指标。更稳妥的写法是：样本熵可以作为 EEG 信号复杂度指标，用于探索疲劳及恢复过程中的神经动态变化；在本项目现有结果中，枕顶 ROI 的样本熵在运动恢复窗口高于静息恢复窗口，提示运动干预可能提高后部脑区信号复杂度，但这一证据主要反映恢复差异，而不是完整的疲劳累积阶段变化。

因此，本研究当前应采用以下定位：

- 行为指标仍作为疲劳水平和恢复效果的主要证据。
- 样本熵作为机制解释指标，而不是独立诊断疲劳水平的主指标。
- 现有样本熵结果可支持“恢复窗口内不同干预方式的 EEG 复杂度差异”。
- 若要检验“连续空管作业疲劳水平”，必须补提取 R1、R2、R3、R4 行为任务窗口或任务前后固定 EEG 窗口的样本熵，并与 PVT、Stroop、1-back 的 `R1 -> R2 -> R3 -> R4` 变化做联合分析。

## 7. 后续验证方案

下一步建议按阶段补提 EEG 样本熵：

1. 以 `stage_label_manifest.csv` 为索引，为每个 subject-condition-stage 建立 EEG 窗口。
2. 分别提取 `baseline`、`fatigue_1`、`fatigue_2`、`post_intervention` 的 ROI 样本熵。
3. 主分析检查 `baseline -> fatigue_1 -> fatigue_2` 是否存在疲劳累积趋势。
4. 恢复分析检查 `fatigue_2 -> post_intervention` 中 exercise 与 rest 的变化差异。
5. 将样本熵变化量与 PVT、Stroop、1-back 反应时变化量相关或配对比较。

只有当样本熵在多个被试中与行为疲劳指标同向变化，并且在敏感性分析中仍然稳定，才适合把它写成“可衡量连续空管作业疲劳水平”的候选 EEG 指标。
"""
    return draft


def main() -> None:
    """主入口：读取现有结果、生成统计表和中文初稿。"""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    NOTES_DIR.mkdir(parents=True, exist_ok=True)
    BEHAVIOR_OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    session_df = read_csv(ENTROPY_SESSION_CSV)
    epoch_df = read_csv(ENTROPY_EPOCH_CSV)
    paired_df = read_csv(ENTROPY_PAIRED_CSV)
    behavior_df = read_csv(BEHAVIOR_STAGE_CSV)
    stage_manifest_df = read_csv(STAGE_MANIFEST_CSV)

    behavior_stage = summarize_behavior_stages(behavior_df)
    entropy_summary = summarize_entropy_recovery_window(session_df)
    paired_summary = summarize_paired_directions(paired_df)
    recovery_trend = summarize_recovery_epoch_trend(epoch_df)

    behavior_stage.to_csv(
        BEHAVIOR_OUTPUT_DIR / "sample_entropy_behavior_stage_context.csv",
        index=False,
        encoding="utf-8-sig",
    )
    entropy_summary.to_csv(
        DATA_DIR / "sample_entropy_recovery_window_summary.csv",
        index=False,
        encoding="utf-8-sig",
    )
    paired_summary.to_csv(
        DATA_DIR / "sample_entropy_recovery_paired_direction_summary.csv",
        index=False,
        encoding="utf-8-sig",
    )
    recovery_trend.to_csv(
        DATA_DIR / "sample_entropy_recovery_epoch_trend_summary.csv",
        index=False,
        encoding="utf-8-sig",
    )

    draft = build_draft(
        behavior_stage=behavior_stage,
        entropy_summary=entropy_summary,
        paired_summary=paired_summary,
        recovery_trend=recovery_trend,
        session_df=session_df,
        stage_manifest_df=stage_manifest_df,
    )
    (NOTES_DIR / "sample_entropy_fatigue_assessment_draft.md").write_text(
        draft,
        encoding="utf-8-sig",
    )

    print(f"Saved outputs to: {UNIT_DIR}")


if __name__ == "__main__":
    main()

