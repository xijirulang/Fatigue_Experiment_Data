"""构建恢复效果建模数据集。

这个脚本只读取 Analysis 下已经整理好的 CSV，
把 EEG session 特征和行为恢复量合并成一个可直接建模的数据表。
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd


SCRIPT_DIR = Path(__file__).resolve().parent
ROOT_DIR = SCRIPT_DIR.parents[1]
ANALYSIS_DIR = ROOT_DIR / "Analysis"

SESSION_FEATURES_CSV = ANALYSIS_DIR / "eeg_v1" / "features_v1" / "eeg_v1_session_features.csv"
ENTROPY_FEATURES_CSV = ANALYSIS_DIR / "eeg_v1" / "features_v1" / "eeg_v1_entropy_session_features.csv"
RECOVERY_DELTAS_CSV = ANALYSIS_DIR / "01_behavior" / "data" / "behavior_recovery_deltas.csv"
OUTPUT_CSV = SCRIPT_DIR / "recovery_model_dataset.csv"


def pivot_feature_table(csv_path: Path, prefix: str, default_filter_profile: str = "main") -> pd.DataFrame:
    """把长表 EEG 特征转成宽表，便于后续建模。"""
    df = pd.read_csv(csv_path)
    if "filter_profile" not in df.columns:
        df["filter_profile"] = default_filter_profile

    df["feature_key"] = (
        prefix
        + "_"
        + df["filter_profile"].astype(str)
        + "_"
        + df["roi_name"].astype(str)
        + "_"
        + df["feature_name"].astype(str)
    )

    mean_wide = (
        df.pivot_table(
            index=["subject", "condition", "window_name"],
            columns="feature_key",
            values="feature_mean",
            aggfunc="first",
        )
        .reset_index()
        .rename_axis(columns=None)
    )
    mean_wide = mean_wide.rename(
        columns={col: f"{col}_mean" for col in mean_wide.columns if col not in {"subject", "condition", "window_name"}}
    )

    std_wide = (
        df.pivot_table(
            index=["subject", "condition", "window_name"],
            columns="feature_key",
            values="feature_std",
            aggfunc="first",
        )
        .reset_index()
        .rename_axis(columns=None)
    )
    std_wide = std_wide.rename(
        columns={col: f"{col}_std" for col in std_wide.columns if col not in {"subject", "condition", "window_name"}}
    )

    clean_epochs = (
        df.groupby(["subject", "condition", "window_name"], as_index=False)["clean_epoch_count"]
        .first()
        .rename(columns={"clean_epoch_count": f"{prefix}_clean_epoch_count"})
    )

    merged = mean_wide.merge(std_wide, on=["subject", "condition", "window_name"], how="inner")
    merged = merged.merge(clean_epochs, on=["subject", "condition", "window_name"], how="left")
    return merged


def add_targets(df: pd.DataFrame) -> pd.DataFrame:
    """构建适合当前数据的小样本标签。"""
    out = df.copy()
    out["condition_label"] = (out["condition"] == "exercise").astype(int)

    out["pvt_recovered"] = (out["pvt_rt_median_delta_ms"] <= 0).astype(int)
    out["nback_recovered"] = (out["nback_rt_median_delta_ms"] <= 0).astype(int)
    out["stroop_recovered"] = (out["stroop_rt_median_delta_ms"] <= 0).astype(int)
    out["subjective_relief"] = (out["sp_delta"] < 0).astype(int)

    out["objective_recovery_task_count"] = (
        out["pvt_recovered"] + out["nback_recovered"] + out["stroop_recovered"]
    )
    out["objective_recovery_responder"] = (out["objective_recovery_task_count"] >= 2).astype(int)
    return out


def main() -> None:
    session_df = pivot_feature_table(SESSION_FEATURES_CSV, prefix="eeg", default_filter_profile="main")
    entropy_df = pivot_feature_table(ENTROPY_FEATURES_CSV, prefix="entropy", default_filter_profile="main")
    recovery_df = pd.read_csv(RECOVERY_DELTAS_CSV)

    merged = session_df.merge(
        entropy_df,
        on=["subject", "condition", "window_name"],
        how="outer",
        suffixes=("", "_entropy_dup"),
    )
    merged = merged.merge(recovery_df, on=["subject", "condition"], how="left")

    merged = add_targets(merged)
    merged = merged.sort_values(["subject", "condition"]).reset_index(drop=True)
    merged.to_csv(OUTPUT_CSV, index=False, encoding="utf-8-sig")

    print(f"已生成恢复建模数据集：{OUTPUT_CSV}")
    print(f"样本数：{len(merged)}")
    print(f"特征列数：{len([c for c in merged.columns if c.startswith(('eeg_', 'entropy_'))])}")


if __name__ == "__main__":
    main()

