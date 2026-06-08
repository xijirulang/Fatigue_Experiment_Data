"""从 epoch 级 EEG 特征提取恢复轨迹摘要。

这个脚本不做功能连接，而是先把恢复窗口内的时间轨迹做出来：
- 斜率
- 波动性
- 前后半窗差异

它很适合当前数据阶段，是连接分析前的过渡方案。
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd


SCRIPT_DIR = Path(__file__).resolve().parent
ROOT_DIR = SCRIPT_DIR.parents[1]
ANALYSIS_DIR = ROOT_DIR / "Analysis"

EPOCH_FEATURES_CSV = ANALYSIS_DIR / "eeg_v1" / "features_v1" / "eeg_v1_epoch_features.csv"
ENTROPY_EPOCH_CSV = ANALYSIS_DIR / "eeg_v1" / "features_v1" / "eeg_v1_entropy_epoch_features.csv"
OUTPUT_CSV = SCRIPT_DIR / "recovery_epoch_trajectory_features.csv"


def ensure_filter_profile(df: pd.DataFrame, default_filter_profile: str = "main") -> pd.DataFrame:
    """为缺少 filter_profile 的表补默认值。"""
    if "filter_profile" not in df.columns:
        df = df.copy()
        df["filter_profile"] = default_filter_profile
    return df


def compute_simple_slope(x: list[float], y: list[float]) -> float:
    """用最小二乘公式计算简单斜率。"""
    if len(x) < 2:
        return 0.0
    x_mean = sum(x) / len(x)
    y_mean = sum(y) / len(y)
    numerator = sum((xi - x_mean) * (yi - y_mean) for xi, yi in zip(x, y))
    denominator = sum((xi - x_mean) ** 2 for xi in x)
    if denominator == 0:
        return 0.0
    return numerator / denominator


def summarize_group(group: pd.DataFrame) -> pd.Series:
    """对单个 subject-condition-ROI-feature 的 epoch 序列做摘要。"""
    group = group.sort_values("epoch_index").reset_index(drop=True)
    values = group["feature_value"].astype(float).tolist()
    epochs = group["epoch_index"].astype(float).tolist()

    half = max(len(values) // 2, 1)
    first_half = values[:half]
    second_half = values[half:] if len(values[half:]) > 0 else values[-1:]

    return pd.Series(
        {
            "n_epochs": len(values),
            "trajectory_mean": group["feature_value"].mean(),
            "trajectory_std": group["feature_value"].std(ddof=0),
            "trajectory_min": group["feature_value"].min(),
            "trajectory_max": group["feature_value"].max(),
            "trajectory_slope": compute_simple_slope(epochs, values),
            "trajectory_first_half_mean": sum(first_half) / len(first_half),
            "trajectory_second_half_mean": sum(second_half) / len(second_half),
            "trajectory_second_minus_first": (sum(second_half) / len(second_half)) - (sum(first_half) / len(first_half)),
        }
    )


def summarize_table(csv_path: Path, default_filter_profile: str = "main") -> pd.DataFrame:
    """汇总一张 epoch 特征表。"""
    df = pd.read_csv(csv_path)
    df = ensure_filter_profile(df, default_filter_profile=default_filter_profile)
    df = df[df["artifact_status"] == "clean"].copy()

    summary = (
        df.groupby(
            ["subject", "condition", "window_name", "filter_profile", "roi_name", "feature_name"],
            as_index=False,
        )
        .apply(summarize_group)
        .reset_index(drop=True)
    )
    return summary


def pivot_summary(df: pd.DataFrame, prefix: str) -> pd.DataFrame:
    """把轨迹摘要转成宽表。"""
    df["feature_key"] = (
        prefix
        + "_"
        + df["filter_profile"].astype(str)
        + "_"
        + df["roi_name"].astype(str)
        + "_"
        + df["feature_name"].astype(str)
    )

    wide = df.pivot_table(
        index=["subject", "condition", "window_name"],
        columns="feature_key",
        values=[
            "n_epochs",
            "trajectory_mean",
            "trajectory_std",
            "trajectory_min",
            "trajectory_max",
            "trajectory_slope",
            "trajectory_first_half_mean",
            "trajectory_second_half_mean",
            "trajectory_second_minus_first",
        ],
        aggfunc="first",
    )
    wide.columns = [f"{col[1]}_{col[0]}" for col in wide.columns]
    wide = wide.reset_index()
    return wide


def main() -> None:
    freq_summary = summarize_table(EPOCH_FEATURES_CSV, default_filter_profile="main")
    entropy_summary = summarize_table(ENTROPY_EPOCH_CSV, default_filter_profile="main")

    freq_wide = pivot_summary(freq_summary, prefix="eeg")
    entropy_wide = pivot_summary(entropy_summary, prefix="entropy")

    out_df = freq_wide.merge(
        entropy_wide,
        on=["subject", "condition", "window_name"],
        how="outer",
    )
    out_df = out_df.sort_values(["subject", "condition"]).reset_index(drop=True)
    out_df.to_csv(OUTPUT_CSV, index=False, encoding="utf-8-sig")
    print(f"已生成恢复轨迹特征表：{OUTPUT_CSV}")


if __name__ == "__main__":
    main()

