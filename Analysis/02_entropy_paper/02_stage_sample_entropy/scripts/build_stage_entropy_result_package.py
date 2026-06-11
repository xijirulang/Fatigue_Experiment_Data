"""Build paper-ready tables and figure datasets for stage-wise SampEn results.

This script only reads generated CSV files under Analysis/02_entropy_paper.
It does not read raw EEG, Excel files, or BrainVision headers.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd


UNIT_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = UNIT_DIR / "data"
TABLES_DIR = UNIT_DIR / "tables"
FIGURE_DATA_DIR = UNIT_DIR / "figures" / "data"
NOTES_DIR = UNIT_DIR / "notes"

EXPANSION_SUMMARY_CSV = DATA_DIR / "stage_entropy_expansion_subject_condition_summary.csv"

EPOCH_KEY_COLUMNS = [
    "analysis_scope",
    "subject",
    "condition",
    "stage_label",
    "epoch_index_within_stage",
    "epoch_start_ms",
    "epoch_end_ms",
    "vhdr_file",
]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Build stage entropy result package")
    parser.add_argument("--output-prefix", default="stage_sample_entropy_formal")
    return parser.parse_args()


def read_csv_or_none(path: Path) -> pd.DataFrame | None:
    if not path.exists():
        return None
    return pd.read_csv(path)


def write_csv(path: Path, df: pd.DataFrame, generated: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(path, index=False, encoding="utf-8-sig")
    generated.append(str(path.relative_to(UNIT_DIR)))


def build_table1_availability(summary_df: pd.DataFrame, plan_df: pd.DataFrame | None) -> pd.DataFrame:
    table = summary_df.copy()
    if plan_df is not None and not plan_df.empty:
        planned = (
            plan_df.groupby(["subject", "condition"], as_index=False)
            .agg(formal_planned_epoch_count=("epoch_start_ms", "size"))
        )
        table = table.merge(planned, on=["subject", "condition"], how="left")
    else:
        table["formal_planned_epoch_count"] = table.get("planned_r1_r3_epoch_count")

    keep_cols = [
        "subject",
        "condition",
        "r1_eligible",
        "r2_eligible",
        "r3_eligible",
        "r4_eligible",
        "fatigue_chain_r1_r2_r3_ok",
        "recovery_chain_r3_r4_ok",
        "planned_r1_r3_epoch_count",
        "formal_planned_epoch_count",
        "sp_r3_minus_r1",
        "pvt_median_rt_r3_minus_r1_ms",
    ]
    return table[[col for col in keep_cols if col in table.columns]].sort_values(["subject", "condition"])


def build_table2_quality(epoch_df: pd.DataFrame) -> pd.DataFrame:
    available_keys = [col for col in EPOCH_KEY_COLUMNS if col in epoch_df.columns]
    if not available_keys:
        return pd.DataFrame()

    epoch_status = (
        epoch_df.groupby(available_keys, dropna=False)
        .agg(
            condition=("condition", "first"),
            stage_label=("stage_label", "first"),
            artifact_status=("artifact_status", lambda s: "clean" if (s == "clean").any() else "rejected"),
            artifact_reason=("artifact_reason", lambda s: "; ".join(sorted({str(x) for x in s.dropna() if str(x)}))),
            bad_channel_count=("bad_channel_count", "max"),
        )
        .reset_index(drop=True)
    )
    table = (
        epoch_status.groupby(["condition", "stage_label"], as_index=False)
        .agg(
            planned_epoch_n=("artifact_status", "size"),
            clean_epoch_n=("artifact_status", lambda s: int((s == "clean").sum())),
            rejected_epoch_n=("artifact_status", lambda s: int((s == "rejected").sum())),
            mean_bad_channel_count=("bad_channel_count", "mean"),
            common_rejection_reasons=("artifact_reason", lambda s: "; ".join(sorted({x for x in s if x}))),
        )
        .sort_values(["condition", "stage_label"])
    )
    table["clean_epoch_ratio"] = table["clean_epoch_n"] / table["planned_epoch_n"]
    return table


def build_table1b_behavior(delta_summary_df: pd.DataFrame) -> pd.DataFrame:
    keep_cols = [
        "sample_scope",
        "condition",
        "comparison",
        "metric",
        "source_column",
        "n",
        "mean_delta",
        "sd_delta",
        "median_delta",
        "ci95_low",
        "ci95_high",
        "increase_n",
        "decrease_n",
        "zero_n",
        "cohens_dz",
        "wilcoxon_p",
        "sign_test_p",
    ]
    return delta_summary_df[[col for col in keep_cols if col in delta_summary_df.columns]].sort_values(
        ["condition", "metric"]
    )


def build_table3_group_stage(group_df: pd.DataFrame) -> pd.DataFrame:
    keep_cols = [
        "analysis_scope",
        "condition",
        "stage_order",
        "stage_label",
        "roi_name",
        "subject_condition_n",
        "mean_entropy",
        "sd_entropy",
        "median_entropy",
        "mean_clean_epoch_count",
    ]
    return group_df[[col for col in keep_cols if col in group_df.columns]].sort_values(
        ["condition", "roi_name", "stage_order"]
    )


def build_table4_main_change(stage_stats_df: pd.DataFrame) -> pd.DataFrame:
    table = stage_stats_df[
        (stage_stats_df["comparison_scope"] == "pooled_condition")
        & (stage_stats_df["metric"] == "r3_minus_r1")
    ].copy()
    keep_cols = [
        "analysis_scope",
        "roi_name",
        "n",
        "mean",
        "sd",
        "median",
        "ci95_low",
        "ci95_high",
        "increase_n",
        "decrease_n",
        "zero_n",
        "cohens_dz",
        "wilcoxon_p",
        "sign_test_p",
    ]
    return table[[col for col in keep_cols if col in table.columns]].sort_values(["roi_name"])


def build_table5_condition(condition_df: pd.DataFrame) -> pd.DataFrame:
    return condition_df.sort_values(["roi_name", "comparison_type", "metric"])


def build_table6_association(association_df: pd.DataFrame) -> pd.DataFrame:
    return association_df.sort_values(["roi_name", "entropy_metric", "behavior_metric"])


def build_figure3_data(session_df: pd.DataFrame) -> pd.DataFrame:
    keep_cols = [
        "analysis_scope",
        "subject",
        "condition",
        "stage_order",
        "stage_label",
        "roi_name",
        "feature_mean",
        "feature_std",
        "clean_epoch_count",
    ]
    return session_df[[col for col in keep_cols if col in session_df.columns]].sort_values(
        ["condition", "roi_name", "subject", "stage_order"]
    )


def build_figure4_data(trend_df: pd.DataFrame) -> pd.DataFrame:
    keep_cols = [
        "analysis_scope",
        "subject",
        "condition",
        "roi_name",
        "r1_entropy",
        "r2_entropy",
        "r3_entropy",
        "r2_minus_r1",
        "r3_minus_r1",
        "fatigue_slope_r1_to_r3",
    ]
    return trend_df[[col for col in keep_cols if col in trend_df.columns]].sort_values(
        ["roi_name", "condition", "subject"]
    )


def build_figure5_data(trend_df: pd.DataFrame) -> pd.DataFrame:
    keep_cols = [
        "analysis_scope",
        "subject",
        "condition",
        "roi_name",
        "r3_minus_r1",
        "fatigue_slope_r1_to_r3",
        "sp_r3_minus_r1",
        "pvt_median_rt_r3_minus_r1_ms",
        "nback_median_rt_r3_minus_r1_ms",
        "stroop_median_rt_r3_minus_r1_ms",
    ]
    return trend_df[[col for col in keep_cols if col in trend_df.columns]].sort_values(
        ["roi_name", "condition", "subject"]
    )


def build_report(prefix: str, generated: list[str], missing: list[str]) -> str:
    generated_lines = "\n".join(f"- `{item}`" for item in generated) if generated else "- 暂无生成文件。"
    missing_lines = "\n".join(f"- `{item}`" for item in missing) if missing else "- 无缺失的正式结果输入。"
    return f"""# 阶段样本熵结果打包报告

## 输入前缀

`{prefix}`

## 已生成文件

{generated_lines}

## 暂缺输入

{missing_lines}

## 使用说明

如果正式 EEG 提取尚未执行，本脚本只会生成样本纳入表和等待状态报告。正式提取完成后重新运行本脚本，即可生成主表、补充表和主图数据文件。
"""


def main() -> None:
    args = parse_args()
    TABLES_DIR.mkdir(parents=True, exist_ok=True)
    FIGURE_DATA_DIR.mkdir(parents=True, exist_ok=True)
    NOTES_DIR.mkdir(parents=True, exist_ok=True)

    generated: list[str] = []
    missing: list[str] = []

    summary_df = read_csv_or_none(EXPANSION_SUMMARY_CSV)
    plan_df = read_csv_or_none(DATA_DIR / f"{args.output_prefix}_epoch_plan.csv")

    if summary_df is None:
        raise FileNotFoundError(f"Missing expansion summary: {EXPANSION_SUMMARY_CSV}")

    table1 = build_table1_availability(summary_df, plan_df)
    write_csv(TABLES_DIR / "table1_subject_condition_availability.csv", table1, generated)

    inputs = {
        "behavior_delta_summary": DATA_DIR / f"{args.output_prefix}_behavior_delta_summary.csv",
        "epoch_features": DATA_DIR / f"{args.output_prefix}_epoch_features.csv",
        "session_features": DATA_DIR / f"{args.output_prefix}_session_features.csv",
        "trend_summary": DATA_DIR / f"{args.output_prefix}_trend_summary.csv",
        "group_stage_summary": DATA_DIR / f"{args.output_prefix}_group_stage_summary.csv",
        "stat_stage_change": DATA_DIR / f"{args.output_prefix}_stat_stage_change.csv",
        "stat_condition_exploratory": DATA_DIR / f"{args.output_prefix}_stat_condition_exploratory.csv",
        "stat_behavior_entropy_association": DATA_DIR / f"{args.output_prefix}_stat_behavior_entropy_association.csv",
    }

    loaded = {name: read_csv_or_none(path) for name, path in inputs.items()}
    for name, path in inputs.items():
        if loaded[name] is None:
            missing.append(str(path.relative_to(UNIT_DIR)))

    if loaded["behavior_delta_summary"] is not None:
        write_csv(TABLES_DIR / "table1b_formal_sample_behavior_validation.csv", build_table1b_behavior(loaded["behavior_delta_summary"]), generated)
    if loaded["epoch_features"] is not None:
        write_csv(TABLES_DIR / "table2_epoch_quality_control.csv", build_table2_quality(loaded["epoch_features"]), generated)
    if loaded["group_stage_summary"] is not None:
        write_csv(TABLES_DIR / "table3_stage_entropy_descriptives.csv", build_table3_group_stage(loaded["group_stage_summary"]), generated)
    if loaded["stat_stage_change"] is not None:
        write_csv(TABLES_DIR / "table4_r1_r3_entropy_change.csv", build_table4_main_change(loaded["stat_stage_change"]), generated)
    if loaded["stat_condition_exploratory"] is not None:
        write_csv(TABLES_DIR / "table5_condition_exploratory.csv", build_table5_condition(loaded["stat_condition_exploratory"]), generated)
    if loaded["stat_behavior_entropy_association"] is not None:
        write_csv(TABLES_DIR / "table6_behavior_entropy_association.csv", build_table6_association(loaded["stat_behavior_entropy_association"]), generated)

    if loaded["session_features"] is not None:
        write_csv(FIGURE_DATA_DIR / "figure3_stage_entropy_trajectory_data.csv", build_figure3_data(loaded["session_features"]), generated)
    if loaded["trend_summary"] is not None:
        write_csv(FIGURE_DATA_DIR / "figure4_r3_minus_r1_distribution_data.csv", build_figure4_data(loaded["trend_summary"]), generated)
        write_csv(FIGURE_DATA_DIR / "figure5_behavior_entropy_scatter_data.csv", build_figure5_data(loaded["trend_summary"]), generated)

    report_path = NOTES_DIR / "stage_entropy_result_package_report.md"
    report_path.write_text(build_report(args.output_prefix, generated, missing), encoding="utf-8")
    print(f"Generated files: {len(generated)}")
    print(f"Missing formal result inputs: {len(missing)}")
    print(f"Report written to: {report_path}")


if __name__ == "__main__":
    main()
