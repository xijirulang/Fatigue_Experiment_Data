"""Build paper-ready result tables and figures from existing summary CSV files.

This script only reads lightweight files under Analysis/. It does not read raw
EEG, Excel, or subject-level physiological files.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import math
import numpy as np
import pandas as pd

from scipy import stats

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt


ARCHIVE_DIR = Path(__file__).resolve().parents[1]
PAPER_DIR = ARCHIVE_DIR.parents[1]
ROOT = PAPER_DIR.parents[1]
BEHAVIOR_DIR = ROOT / "Analysis" / "01_behavior" / "data"
EEG_V1_DIR = ROOT / "Analysis" / "eeg_v1" / "features_v1"

DATA_DIR = PAPER_DIR / "04_recovery_extension" / "data"
TABLE_DIR = ARCHIVE_DIR / "tables"
FIGURE_DIR = ARCHIVE_DIR / "figures"
FIGURE_DATA_DIR = FIGURE_DIR / "data"
FIGURE_RESULT_DIR = FIGURE_DIR / "results"
REVIEW_DIR = ARCHIVE_DIR / "plan" / "review"

COLORS = {"exercise": "#0077BB", "rest": "#EE7733"}
ROI_ORDER = ["central", "frontal", "midline", "parieto_occipital"]
STAGE_ORDER = ["baseline", "fatigue_1", "fatigue_2", "post_intervention"]


@dataclass(frozen=True)
class MetricSpec:
    column: str
    label: str
    construct: str
    favorable: str


BEHAVIOR_METRICS = [
    MetricSpec("sp_delta", "S-P fatigue score", "Subjective fatigue", "lower"),
    MetricSpec("pvt_rt_median_delta_ms", "PVT median RT (ms)", "Sustained attention", "lower"),
    MetricSpec("nback_rt_median_delta_ms", "1-back median RT (ms)", "Working memory", "lower"),
    MetricSpec("stroop_rt_median_delta_ms", "Stroop median RT (ms)", "Inhibitory control", "lower"),
    MetricSpec("pvt_acc_delta_pct", "PVT accuracy (%)", "Sustained attention accuracy", "higher"),
    MetricSpec("nback_acc_delta_pct", "1-back accuracy (%)", "Working memory accuracy", "higher"),
    MetricSpec("stroop_acc_delta_pct", "Stroop accuracy (%)", "Inhibitory control accuracy", "higher"),
]

STAGE_METRICS = [
    ("sp_fatigue_score", "S-P fatigue score"),
    ("pvt_rt_median_ms", "PVT median RT (ms)"),
    ("nback_rt_median_ms", "1-back median RT (ms)"),
    ("stroop_rt_median_ms", "Stroop median RT (ms)"),
]


def ensure_dirs() -> None:
    for path in [TABLE_DIR, FIGURE_DATA_DIR, FIGURE_RESULT_DIR, REVIEW_DIR]:
        path.mkdir(parents=True, exist_ok=True)


def mean_sd(series: pd.Series) -> tuple[float, float]:
    values = pd.to_numeric(series, errors="coerce").dropna()
    if values.empty:
        return math.nan, math.nan
    return float(values.mean()), float(values.std(ddof=1)) if len(values) > 1 else 0.0


def ci95(values: pd.Series | np.ndarray) -> tuple[float, float]:
    arr = np.asarray(pd.to_numeric(pd.Series(values), errors="coerce").dropna(), dtype=float)
    n = arr.size
    if n == 0:
        return math.nan, math.nan
    if n == 1:
        return float(arr[0]), float(arr[0])
    sem = float(arr.std(ddof=1) / math.sqrt(n))
    margin = float(stats.t.ppf(0.975, n - 1) * sem)
    return float(arr.mean() - margin), float(arr.mean() + margin)


def cohen_d_independent(a: pd.Series, b: pd.Series) -> float:
    x = pd.to_numeric(a, errors="coerce").dropna().to_numpy(dtype=float)
    y = pd.to_numeric(b, errors="coerce").dropna().to_numpy(dtype=float)
    if len(x) < 2 or len(y) < 2:
        return math.nan
    pooled = math.sqrt(((len(x) - 1) * x.var(ddof=1) + (len(y) - 1) * y.var(ddof=1)) / (len(x) + len(y) - 2))
    if pooled == 0:
        return math.nan
    return float((x.mean() - y.mean()) / pooled)


def paired_stats(delta_mean: float, delta_sd: float, n: int) -> dict[str, float]:
    if n <= 1 or pd.isna(delta_sd) or delta_sd == 0:
        return {"paired_t": math.nan, "paired_p": math.nan, "paired_dz": math.nan, "ci95_low": math.nan, "ci95_high": math.nan}
    se = delta_sd / math.sqrt(n)
    t_value = delta_mean / se
    p_value = stats.t.sf(abs(t_value), n - 1) * 2
    margin = stats.t.ppf(0.975, n - 1) * se
    return {
        "paired_t": float(t_value),
        "paired_p": float(p_value),
        "paired_dz": float(delta_mean / delta_sd),
        "ci95_low": float(delta_mean - margin),
        "ci95_high": float(delta_mean + margin),
    }


def build_behavior_tables() -> tuple[pd.DataFrame, pd.DataFrame]:
    deltas = pd.read_csv(BEHAVIOR_DIR / "behavior_recovery_deltas.csv")
    sessions = pd.read_csv(BEHAVIOR_DIR / "behavior_session_metrics.csv")

    rows = []
    for spec in BEHAVIOR_METRICS:
        row: dict[str, object] = {
            "metric": spec.label,
            "source_column": spec.column,
            "construct": spec.construct,
            "favorable_change": spec.favorable,
        }
        for condition in ["exercise", "rest"]:
            values = pd.to_numeric(deltas.loc[deltas["condition"] == condition, spec.column], errors="coerce").dropna()
            row[f"{condition}_n"] = int(values.size)
            row[f"{condition}_mean"] = float(values.mean()) if values.size else math.nan
            row[f"{condition}_sd"] = float(values.std(ddof=1)) if values.size > 1 else 0.0 if values.size == 1 else math.nan
            row[f"{condition}_median"] = float(values.median()) if values.size else math.nan
            row[f"{condition}_ci95_low"], row[f"{condition}_ci95_high"] = ci95(values)
            if spec.favorable == "lower":
                row[f"{condition}_improved_n"] = int((values < 0).sum())
            else:
                row[f"{condition}_improved_n"] = int((values > 0).sum())

        exercise_values = pd.to_numeric(deltas.loc[deltas["condition"] == "exercise", spec.column], errors="coerce").dropna()
        rest_values = pd.to_numeric(deltas.loc[deltas["condition"] == "rest", spec.column], errors="coerce").dropna()
        row["exercise_minus_rest_mean"] = row["exercise_mean"] - row["rest_mean"]
        if len(exercise_values) >= 2 and len(rest_values) >= 2:
            test = stats.ttest_ind(exercise_values, rest_values, equal_var=False, nan_policy="omit")
            row["welch_t"] = float(test.statistic)
            row["welch_p"] = float(test.pvalue)
            row["cohen_d_exercise_minus_rest"] = cohen_d_independent(exercise_values, rest_values)
        else:
            row["welch_t"] = math.nan
            row["welch_p"] = math.nan
            row["cohen_d_exercise_minus_rest"] = math.nan

        if spec.favorable == "lower":
            row["descriptive_favored_condition"] = "exercise" if row["exercise_mean"] < row["rest_mean"] else "rest"
        else:
            row["descriptive_favored_condition"] = "exercise" if row["exercise_mean"] > row["rest_mean"] else "rest"
        rows.append(row)

    recovery_summary = pd.DataFrame(rows)

    stage_rows = []
    for condition in ["exercise", "rest"]:
        cdf = sessions[sessions["condition"] == condition].copy()
        for stage in STAGE_ORDER:
            sdf = cdf[cdf["stage"] == stage]
            for column, label in STAGE_METRICS:
                values = pd.to_numeric(sdf[column], errors="coerce").dropna()
                low, high = ci95(values)
                stage_rows.append(
                    {
                        "condition": condition,
                        "stage": stage,
                        "metric": label,
                        "source_column": column,
                        "n": int(values.size),
                        "mean": float(values.mean()) if values.size else math.nan,
                        "sd": float(values.std(ddof=1)) if values.size > 1 else 0.0 if values.size == 1 else math.nan,
                        "median": float(values.median()) if values.size else math.nan,
                        "ci95_low": low,
                        "ci95_high": high,
                    }
                )
    stage_summary = pd.DataFrame(stage_rows)

    recovery_summary.to_csv(TABLE_DIR / "paper_behavior_recovery_summary.csv", index=False, encoding="utf-8-sig")
    stage_summary.to_csv(TABLE_DIR / "paper_behavior_stage_summary.csv", index=False, encoding="utf-8-sig")
    return recovery_summary, stage_summary


def build_eeg_tables() -> tuple[pd.DataFrame, pd.DataFrame]:
    window = pd.read_csv(DATA_DIR / "sample_entropy_recovery_window_summary.csv")
    paired_entropy = pd.read_csv(DATA_DIR / "sample_entropy_recovery_paired_direction_summary.csv")
    power = pd.read_csv(EEG_V1_DIR / "eeg_v1_paired_group_summary.csv")

    rows = []
    for roi in ROI_ORDER:
        erow = window[(window["roi_name"] == roi) & (window["condition"] == "exercise")].iloc[0]
        rrow = window[(window["roi_name"] == roi) & (window["condition"] == "rest")].iloc[0]
        prow = paired_entropy[paired_entropy["roi_name"] == roi].iloc[0]
        paired = paired_stats(float(prow["exercise_minus_rest_mean"]), float(prow["exercise_minus_rest_sd"]), int(prow["paired_n"]))
        pooled_sd = math.sqrt(
            ((int(erow["subject_n"]) - 1) * float(erow["sample_entropy_sd"]) ** 2 + (int(rrow["subject_n"]) - 1) * float(rrow["sample_entropy_sd"]) ** 2)
            / (int(erow["subject_n"]) + int(rrow["subject_n"]) - 2)
        )
        rows.append(
            {
                "roi_name": roi,
                "exercise_n": int(erow["subject_n"]),
                "rest_n": int(rrow["subject_n"]),
                "exercise_mean": float(erow["sample_entropy_mean"]),
                "rest_mean": float(rrow["sample_entropy_mean"]),
                "exercise_sd": float(erow["sample_entropy_sd"]),
                "rest_sd": float(rrow["sample_entropy_sd"]),
                "exercise_minus_rest_unpaired": float(erow["sample_entropy_mean"] - rrow["sample_entropy_mean"]),
                "cohen_d_unpaired": float((erow["sample_entropy_mean"] - rrow["sample_entropy_mean"]) / pooled_sd) if pooled_sd else math.nan,
                "paired_n": int(prow["paired_n"]),
                "paired_delta_mean": float(prow["exercise_minus_rest_mean"]),
                "paired_delta_sd": float(prow["exercise_minus_rest_sd"]),
                "paired_ci95_low": paired["ci95_low"],
                "paired_ci95_high": paired["ci95_high"],
                "paired_t": paired["paired_t"],
                "paired_p": paired["paired_p"],
                "paired_dz": paired["paired_dz"],
                "exercise_higher_n": int(prow["exercise_higher_n"]),
                "exercise_lower_n": int(prow["exercise_lower_n"]),
                "interpretation_boundary": "main ROI candidate" if roi == "parieto_occipital" else "ROI contrast",
            }
        )
    entropy_summary = pd.DataFrame(rows)

    power_rows = []
    for _, row in power.iterrows():
        paired = paired_stats(float(row["delta_mean"]), float(row["delta_std"]), int(row["paired_n"]))
        power_rows.append(
            {
                "roi_name": row["roi_name"],
                "feature_name": row["feature_name"],
                "paired_n": int(row["paired_n"]),
                "rest_mean": float(row["rest_mean"]),
                "exercise_mean": float(row["exercise_mean"]),
                "exercise_minus_rest_mean": float(row["delta_mean"]),
                "delta_sd": float(row["delta_std"]),
                "delta_ci95_low": paired["ci95_low"],
                "delta_ci95_high": paired["ci95_high"],
                "paired_t": paired["paired_t"],
                "paired_p": paired["paired_p"],
                "paired_dz": paired["paired_dz"],
                "exercise_higher_n": int(row["exercise_higher_n"]),
                "exercise_lower_n": int(row["exercise_lower_n"]),
                "role": "auxiliary explanation",
            }
        )
    power_summary = pd.DataFrame(power_rows)

    entropy_summary.to_csv(TABLE_DIR / "paper_eeg_sample_entropy_main_results.csv", index=False, encoding="utf-8-sig")
    power_summary.to_csv(TABLE_DIR / "paper_eeg_power_auxiliary_results.csv", index=False, encoding="utf-8-sig")
    return entropy_summary, power_summary


def setup_plot_style() -> None:
    plt.rcParams.update(
        {
            "font.size": 9,
            "axes.titlesize": 10,
            "axes.labelsize": 9,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.grid": True,
            "grid.alpha": 0.25,
            "legend.frameon": False,
            "savefig.dpi": 450,
            "savefig.bbox": "tight",
        }
    )


def save_figure(fig: plt.Figure, name: str) -> None:
    fig.savefig(FIGURE_RESULT_DIR / f"{name}.png", dpi=450)
    fig.savefig(FIGURE_RESULT_DIR / f"{name}.svg")
    plt.close(fig)


def build_figures(stage_summary: pd.DataFrame, entropy_summary: pd.DataFrame, power_summary: pd.DataFrame) -> None:
    setup_plot_style()

    # Figure 2: descriptive behavioral trend.
    plot_stage = stage_summary[stage_summary["metric"].isin(["S-P fatigue score", "PVT median RT (ms)"])].copy()
    plot_stage.to_csv(FIGURE_DATA_DIR / "figure2_behavior_stage_trend_data.csv", index=False, encoding="utf-8-sig")

    fig, axes = plt.subplots(1, 2, figsize=(8.2, 3.4))
    for ax, metric in zip(axes, ["S-P fatigue score", "PVT median RT (ms)"]):
        sub = plot_stage[plot_stage["metric"] == metric]
        for condition in ["exercise", "rest"]:
            csub = sub[sub["condition"] == condition].set_index("stage").reindex(STAGE_ORDER).reset_index()
            ax.plot(
                range(len(STAGE_ORDER)),
                csub["mean"],
                marker="o",
                linewidth=1.8,
                color=COLORS[condition],
                label=condition,
            )
            yerr = np.vstack([csub["mean"] - csub["ci95_low"], csub["ci95_high"] - csub["mean"]])
            ax.errorbar(range(len(STAGE_ORDER)), csub["mean"], yerr=yerr, fmt="none", ecolor=COLORS[condition], alpha=0.55, capsize=3)
        ax.set_title(metric)
        ax.set_xticks(range(len(STAGE_ORDER)))
        ax.set_xticklabels(["Baseline", "Fatigue 1", "Fatigue 2", "Post"], rotation=20)
        ax.set_ylabel("Mean with 95% CI")
    axes[0].legend(loc="upper left")
    save_figure(fig, "figure2_behavior_stage_trend")

    # Figure 3: sample entropy condition difference by ROI.
    entropy_summary.to_csv(FIGURE_DATA_DIR / "figure3_sample_entropy_roi_data.csv", index=False, encoding="utf-8-sig")
    fig, ax = plt.subplots(figsize=(6.8, 3.8))
    x = np.arange(len(ROI_ORDER))
    width = 0.36
    exercise = entropy_summary.set_index("roi_name").reindex(ROI_ORDER)
    ax.bar(x - width / 2, exercise["exercise_mean"], width, yerr=exercise["exercise_sd"], label="exercise", color=COLORS["exercise"], capsize=3)
    ax.bar(x + width / 2, exercise["rest_mean"], width, yerr=exercise["rest_sd"], label="rest", color=COLORS["rest"], capsize=3)
    ax.set_xticks(x)
    ax.set_xticklabels(["Central", "Frontal", "Midline", "Parieto-\noccipital"])
    ax.set_ylabel("Sample entropy")
    ax.set_title("Recovery-window EEG sample entropy by condition and ROI")
    ax.legend()
    save_figure(fig, "figure3_sample_entropy_roi")

    # Figure 4: auxiliary power changes for parieto-occipital ROI.
    selected = power_summary[
        (power_summary["roi_name"] == "parieto_occipital")
        & (power_summary["feature_name"].isin(["theta", "alpha", "beta", "theta_over_beta"]))
    ].copy()
    selected.to_csv(FIGURE_DATA_DIR / "figure4_power_auxiliary_parieto_occipital_data.csv", index=False, encoding="utf-8-sig")
    fig, ax = plt.subplots(figsize=(5.8, 3.6))
    labels = selected["feature_name"].str.replace("_", "/").tolist()
    x = np.arange(len(labels))
    y = selected["exercise_minus_rest_mean"].to_numpy()
    yerr = np.vstack([y - selected["delta_ci95_low"].to_numpy(), selected["delta_ci95_high"].to_numpy() - y])
    ax.bar(x, y, yerr=yerr, color="#009988", capsize=3)
    ax.axhline(0, color="#333333", linewidth=1)
    ax.set_xticks(x)
    ax.set_xticklabels(labels)
    ax.set_ylabel("Exercise - rest")
    ax.set_title("Auxiliary power features in parieto-occipital ROI")
    save_figure(fig, "figure4_power_auxiliary_parieto_occipital")


def fmt(value: float, digits: int = 3) -> str:
    if pd.isna(value):
        return "NA"
    return f"{value:.{digits}f}"


def write_readiness_report(
    behavior: pd.DataFrame,
    entropy: pd.DataFrame,
    power: pd.DataFrame,
) -> None:
    pvt = behavior[behavior["source_column"] == "pvt_rt_median_delta_ms"].iloc[0]
    sp = behavior[behavior["source_column"] == "sp_delta"].iloc[0]
    po = entropy[entropy["roi_name"] == "parieto_occipital"].iloc[0]
    beta = power[(power["roi_name"] == "parieto_occipital") & (power["feature_name"] == "beta")].iloc[0]

    report = f"""# 小论文结果就绪度报告

## 数据来源

本结果包只读取 `Analysis/` 下已有轻量 CSV，未读取原始 `.eeg`、`.xls`、`.xlsx`。

## 已生成表格

- `tables/paper_behavior_stage_summary.csv`
- `tables/paper_behavior_recovery_summary.csv`
- `tables/paper_eeg_sample_entropy_main_results.csv`
- `tables/paper_eeg_power_auxiliary_results.csv`

## 已生成图

- `figures/results/figure2_behavior_stage_trend.png` / `.svg`
- `figures/results/figure3_sample_entropy_roi.png` / `.svg`
- `figures/results/figure4_power_auxiliary_parieto_occipital.png` / `.svg`

## 当前可写结果

### 行为与主观疲劳

- S-P 疲劳恢复量：运动组均值 {fmt(sp['exercise_mean'])}，静息组均值 {fmt(sp['rest_mean'])}。负值表示疲劳评分下降。
- PVT median RT 恢复量：运动组均值 {fmt(pvt['exercise_mean'])} ms，静息组均值 {fmt(pvt['rest_mean'])} ms。负值表示反应变快。
- 当前行为结果可用于证明疲劳诱发与恢复趋势，但是否支持“运动优于静息”需要谨慎，需结合每项指标的方向一致性和统计结果。

### EEG 样本熵主结果

- 枕顶区恢复窗口 SampEn：运动组均值 {fmt(po['exercise_mean'])}，静息组均值 {fmt(po['rest_mean'])}。
- 独立组均值差：{fmt(po['exercise_minus_rest_unpaired'])}，Cohen's d = {fmt(po['cohen_d_unpaired'])}。
- 配对子样本均值差：{fmt(po['paired_delta_mean'])}，95% CI [{fmt(po['paired_ci95_low'])}, {fmt(po['paired_ci95_high'])}]，方向计数 {int(po['exercise_higher_n'])}/{int(po['paired_n'])} 为运动组更高。
- 可写为：运动恢复窗口枕顶区 EEG 样本熵高于静息，提示运动可能改变疲劳恢复过程中的神经动态复杂度。

### 功率谱辅助结果

- 枕顶区 beta 功率配对差：运动 - 静息 = {fmt(beta['exercise_minus_rest_mean'])}，方向计数 {int(beta['exercise_higher_n'])}/{int(beta['paired_n'])} 为运动组更高。
- 该结果可作为样本熵差异的辅助解释线索，但不应替代样本熵成为主创新点。

## 当前缺口

1. 核心文献仍需核验，不能直接引用本地文献调研中的所有条目。
2. EEG 样本熵是否来自全频段或某一预处理版本，需要在方法中明确。
3. 功率谱只是辅助解释，若写入正文，需要明确其探索性地位。
4. 当前配对子样本较小，结论必须使用“可能”“提示”“初步证据”等保守表述。

## 推荐下一步

1. 基于这些表格写“结果章节蓝图”，不要立即写全文。
2. 核验 SampEn 和 EEG 疲劳核心文献。
3. 若用户批准，再考虑读取少量原始 EEG 做参数敏感性或频段 SampEn。
"""

    (REVIEW_DIR / "results-readiness-report.md").write_text(report, encoding="utf-8")


def update_manifest() -> None:
    manifest = """# 图表数据清单

## Figure 1：实验流程与分析框架

Purpose：展示模拟空管任务、疲劳阶段、运动 / 静息恢复、行为和 EEG 分析流程。

Data source：实验设计说明和项目 README。

Expected output：
- `figures/figure1_protocol_flow.svg`
- `figures/figure1_protocol_flow.png`

Status：待绘制。

## Figure 2：行为疲劳诱发和恢复趋势

Purpose：展示 S-P 疲劳评分和 PVT median RT 从 baseline 到 fatigue_2 再到 post_intervention 的变化。

Data source：
- `Analysis/01_behavior/data/behavior_session_metrics.csv`

Generated data：
- `figures/data/figure2_behavior_stage_trend_data.csv`

Outputs：
- `figures/results/figure2_behavior_stage_trend.svg`
- `figures/results/figure2_behavior_stage_trend.png`

Status：已生成描述性图，待最终统计确认。

## Figure 3：恢复窗口 SampEn 条件差异

Purpose：展示 exercise vs rest 在 ROI 上的 SampEn 差异，突出 parieto_occipital。

Data source：
- `Analysis/02_entropy_paper/data/sample_entropy_recovery_window_summary.csv`
- `Analysis/02_entropy_paper/data/sample_entropy_recovery_paired_direction_summary.csv`

Generated data：
- `figures/data/figure3_sample_entropy_roi_data.csv`

Outputs：
- `figures/results/figure3_sample_entropy_roi.svg`
- `figures/results/figure3_sample_entropy_roi.png`

Status：已生成，作为 EEG 主结果图候选。

## Figure 4：功率谱辅助解释图

Purpose：展示枕顶区功率谱特征的 exercise - rest 配对差，辅助解释样本熵变化。

Data source：
- `Analysis/eeg_v1/features_v1/eeg_v1_paired_group_summary.csv`

Generated data：
- `figures/data/figure4_power_auxiliary_parieto_occipital_data.csv`

Outputs：
- `figures/results/figure4_power_auxiliary_parieto_occipital.svg`
- `figures/results/figure4_power_auxiliary_parieto_occipital.png`

Status：已生成，定位为辅助解释图。

## 图表原则

- 图题写“测量了什么”，不写“证明了什么”。
- 投稿图必须有对应脚本和数据来源。
- 没有真实数据时不得用 mock 图冒充结果。
"""
    (FIGURE_DIR / "data-manifest.md").write_text(manifest, encoding="utf-8")


def main() -> None:
    ensure_dirs()
    behavior, stage = build_behavior_tables()
    entropy, power = build_eeg_tables()
    build_figures(stage, entropy, power)
    write_readiness_report(behavior, entropy, power)
    update_manifest()


if __name__ == "__main__":
    main()
