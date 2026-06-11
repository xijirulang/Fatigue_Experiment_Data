"""Build behavior fatigue validation for the formal EEG SampEn sample.

The script reads generated CSV summaries only. It does not read raw Excel,
JSONL, or EEG files.
"""

from __future__ import annotations

import argparse
import math
from pathlib import Path

import numpy as np
import pandas as pd

try:
    from scipy import stats
except ImportError:  # pragma: no cover - descriptive outputs still work.
    stats = None


UNIT_DIR = Path(__file__).resolve().parents[1]
PAPER_DIR = UNIT_DIR.parent
ANALYSIS_DIR = PAPER_DIR.parent
DATA_DIR = UNIT_DIR / "data"
NOTES_DIR = UNIT_DIR / "notes"

BEHAVIOR_CSV = ANALYSIS_DIR / "01_behavior" / "data" / "behavior_session_metrics.csv"

STAGE_ORDER = {
    "baseline": 1,
    "fatigue_1": 2,
    "fatigue_2": 3,
}
STAGE_LABEL = {
    "baseline": "R1_baseline",
    "fatigue_1": "R2_fatigue1",
    "fatigue_2": "R3_fatigue2",
}
METRICS = [
    ("S-P fatigue score", "sp_fatigue_score", "increase_supports_fatigue"),
    ("PVT median RT (ms)", "pvt_rt_median_ms", "increase_supports_fatigue"),
    ("1-back median RT (ms)", "nback_rt_median_ms", "increase_supports_fatigue"),
    ("Stroop median RT (ms)", "stroop_rt_median_ms", "increase_supports_fatigue"),
]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Formal EEG-sample behavior validation")
    parser.add_argument("--output-prefix", default="stage_sample_entropy_formal")
    return parser.parse_args()


def ci95(values: pd.Series) -> tuple[float, float]:
    clean = pd.to_numeric(values, errors="coerce").dropna()
    n = len(clean)
    if n < 2:
        return math.nan, math.nan
    mean = float(clean.mean())
    se = float(clean.std(ddof=1) / math.sqrt(n))
    critical = float(stats.t.ppf(0.975, n - 1)) if stats is not None else 1.96
    return mean - critical * se, mean + critical * se


def effect_dz(values: pd.Series) -> float:
    clean = pd.to_numeric(values, errors="coerce").dropna()
    if len(clean) < 2:
        return math.nan
    sd = float(clean.std(ddof=1))
    if sd <= 0 or not np.isfinite(sd):
        return math.nan
    return float(clean.mean() / sd)


def one_sample_t(values: pd.Series) -> tuple[float, float]:
    clean = pd.to_numeric(values, errors="coerce").dropna()
    if stats is None or len(clean) < 2:
        return math.nan, math.nan
    result = stats.ttest_1samp(clean, popmean=0.0, nan_policy="omit")
    return float(result.statistic), float(result.pvalue)


def wilcoxon(values: pd.Series) -> tuple[float, float]:
    clean = pd.to_numeric(values, errors="coerce").dropna()
    clean = clean[clean != 0]
    if stats is None or len(clean) < 2:
        return math.nan, math.nan
    try:
        result = stats.wilcoxon(clean)
    except ValueError:
        return math.nan, math.nan
    return float(result.statistic), float(result.pvalue)


def sign_test(values: pd.Series) -> float:
    clean = pd.to_numeric(values, errors="coerce").dropna()
    positive_n = int((clean > 0).sum())
    negative_n = int((clean < 0).sum())
    total = positive_n + negative_n
    if stats is None or total == 0:
        return math.nan
    return float(stats.binomtest(positive_n, total, p=0.5).pvalue)


def read_formal_pairs(epoch_plan_path: Path) -> pd.DataFrame:
    if not epoch_plan_path.exists():
        raise FileNotFoundError(f"Epoch plan not found: {epoch_plan_path}")
    plan_df = pd.read_csv(epoch_plan_path)
    return plan_df[["subject", "condition"]].drop_duplicates().sort_values(["subject", "condition"])


def filter_behavior_to_pairs(behavior_df: pd.DataFrame, pairs_df: pd.DataFrame) -> pd.DataFrame:
    filtered = behavior_df.merge(pairs_df, on=["subject", "condition"], how="inner")
    filtered = filtered[filtered["stage"].isin(STAGE_ORDER)].copy()
    filtered["stage_order"] = filtered["stage"].map(STAGE_ORDER)
    filtered["stage_label"] = filtered["stage"].map(STAGE_LABEL)
    return filtered.sort_values(["subject", "condition", "stage_order"])


def build_stage_summary(filtered_df: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for condition_label, condition_df in list(filtered_df.groupby("condition")) + [("all", filtered_df)]:
        for stage, stage_df in condition_df.groupby("stage"):
            for metric_name, column, expected_direction in METRICS:
                values = pd.to_numeric(stage_df[column], errors="coerce").dropna()
                low, high = ci95(values)
                rows.append(
                    {
                        "sample_scope": "formal_eeg_sample",
                        "condition": condition_label,
                        "stage": stage,
                        "stage_order": STAGE_ORDER[stage],
                        "stage_label": STAGE_LABEL[stage],
                        "metric": metric_name,
                        "source_column": column,
                        "expected_fatigue_direction": expected_direction,
                        "n": int(len(values)),
                        "mean": float(values.mean()) if len(values) else math.nan,
                        "sd": float(values.std(ddof=1)) if len(values) > 1 else math.nan,
                        "median": float(values.median()) if len(values) else math.nan,
                        "ci95_low": low,
                        "ci95_high": high,
                    }
                )
    return pd.DataFrame(rows).sort_values(["condition", "metric", "stage_order"])


def build_delta_rows(filtered_df: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for (subject, condition), group in filtered_df.groupby(["subject", "condition"]):
        stage_map = {row["stage"]: row for _, row in group.iterrows()}
        if "baseline" not in stage_map or "fatigue_2" not in stage_map:
            continue
        row = {
            "sample_scope": "formal_eeg_sample",
            "subject": subject,
            "condition": condition,
        }
        for metric_name, column, expected_direction in METRICS:
            r1 = pd.to_numeric(pd.Series([stage_map["baseline"][column]]), errors="coerce").iloc[0]
            r3 = pd.to_numeric(pd.Series([stage_map["fatigue_2"][column]]), errors="coerce").iloc[0]
            row[f"{column}_r1"] = r1
            row[f"{column}_r3"] = r3
            row[f"{column}_r3_minus_r1"] = r3 - r1
            row[f"{column}_expected_direction"] = expected_direction
        rows.append(row)
    return pd.DataFrame(rows).sort_values(["subject", "condition"])


def build_delta_summary(delta_df: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for condition_label, condition_df in list(delta_df.groupby("condition")) + [("all", delta_df)]:
        for metric_name, column, expected_direction in METRICS:
            delta_col = f"{column}_r3_minus_r1"
            values = pd.to_numeric(condition_df[delta_col], errors="coerce").dropna()
            low, high = ci95(values)
            t_stat, t_p = one_sample_t(values)
            w_stat, w_p = wilcoxon(values)
            rows.append(
                {
                    "sample_scope": "formal_eeg_sample",
                    "condition": condition_label,
                    "comparison": "R3_minus_R1",
                    "metric": metric_name,
                    "source_column": column,
                    "expected_fatigue_direction": expected_direction,
                    "n": int(len(values)),
                    "mean_delta": float(values.mean()) if len(values) else math.nan,
                    "sd_delta": float(values.std(ddof=1)) if len(values) > 1 else math.nan,
                    "median_delta": float(values.median()) if len(values) else math.nan,
                    "ci95_low": low,
                    "ci95_high": high,
                    "increase_n": int((values > 0).sum()),
                    "decrease_n": int((values < 0).sum()),
                    "zero_n": int((values == 0).sum()),
                    "cohens_dz": effect_dz(values),
                    "one_sample_t": t_stat,
                    "one_sample_t_p": t_p,
                    "wilcoxon_w": w_stat,
                    "wilcoxon_p": w_p,
                    "sign_test_p": sign_test(values),
                }
            )
    return pd.DataFrame(rows).sort_values(["condition", "metric"])


def build_markdown(pairs_df: pd.DataFrame, delta_summary: pd.DataFrame, args: argparse.Namespace) -> str:
    condition_counts = pairs_df.groupby("condition")["subject"].count().to_dict()
    total_n = int(len(pairs_df))
    key = delta_summary[
        (delta_summary["condition"] == "all")
        & (delta_summary["source_column"].isin(["sp_fatigue_score", "pvt_rt_median_ms"]))
    ]
    key_lines = []
    for _, row in key.iterrows():
        key_lines.append(
            f"- {row['metric']}：n={int(row['n'])}，R3-R1 均值={row['mean_delta']:.3f}，"
            f"95% CI [{row['ci95_low']:.3f}, {row['ci95_high']:.3f}]，"
            f"上升 {int(row['increase_n'])}/{int(row['n'])}，"
            f"Wilcoxon p={row['wilcoxon_p']:.4f}"
        )
    key_text = "\n".join(key_lines) if key_lines else "- 暂无可报告的关键行为变化。"
    scipy_note = "可用" if stats is not None else "不可用，p 值检验已跳过。"
    return f"""# 正式 EEG 纳入样本的行为疲劳验证

## 样本范围

本文件使用 `{args.output_prefix}_epoch_plan.csv` 中的 subject-condition 作为纳入范围，只读取已有行为汇总表，不读取原始行为文件或 EEG。

- subject-condition 总数：{total_n}
- exercise：{int(condition_counts.get('exercise', 0))}
- rest：{int(condition_counts.get('rest', 0))}
- scipy 状态：{scipy_note}

## 关键 R3-R1 行为变化

{key_text}

## 写作口径

若 S-P 疲劳评分 R3-R1 总体上升，且 PVT 中位反应时 R3-R1 总体变慢，可以写为：正式 EEG 纳入样本中，连续模拟空管任务仍表现出主观疲劳升高和持续注意表现下降，支持疲劳诱导成立。

若 PVT 方向不稳定，仍可用主观疲劳作为诱导证据，但需要把持续注意结果写成“部分支持”或“趋势不完全一致”。不能把非正式样本的行为结果直接挪用到正式 EEG 分析样本上。
"""


def main() -> None:
    args = parse_args()
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    NOTES_DIR.mkdir(parents=True, exist_ok=True)

    epoch_plan_path = DATA_DIR / f"{args.output_prefix}_epoch_plan.csv"
    pairs_df = read_formal_pairs(epoch_plan_path)
    behavior_df = pd.read_csv(BEHAVIOR_CSV)
    filtered_df = filter_behavior_to_pairs(behavior_df, pairs_df)

    stage_summary = build_stage_summary(filtered_df)
    delta_rows = build_delta_rows(filtered_df)
    delta_summary = build_delta_summary(delta_rows)

    filtered_df.to_csv(
        DATA_DIR / f"{args.output_prefix}_behavior_rows.csv",
        index=False,
        encoding="utf-8-sig",
    )
    stage_summary.to_csv(
        DATA_DIR / f"{args.output_prefix}_behavior_stage_summary.csv",
        index=False,
        encoding="utf-8-sig",
    )
    delta_rows.to_csv(
        DATA_DIR / f"{args.output_prefix}_behavior_delta_rows.csv",
        index=False,
        encoding="utf-8-sig",
    )
    delta_summary.to_csv(
        DATA_DIR / f"{args.output_prefix}_behavior_delta_summary.csv",
        index=False,
        encoding="utf-8-sig",
    )
    (NOTES_DIR / f"{args.output_prefix}_behavior_validation.md").write_text(
        build_markdown(pairs_df, delta_summary, args),
        encoding="utf-8",
    )

    print(f"Formal subject-condition rows: {len(pairs_df)}")
    print(f"Behavior rows retained: {len(filtered_df)}")
    print(f"Outputs written to: {UNIT_DIR}")


if __name__ == "__main__":
    main()
