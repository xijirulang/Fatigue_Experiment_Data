"""Create publication figures for the stage-wise SampEn paper.

The script reads only figure-ready CSV files under ``figures/data``. If formal
EEG extraction has not been run yet, it writes a waiting report and exits
without creating placeholder figures.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


UNIT_DIR = Path(__file__).resolve().parents[1]
FIGURE_DATA_DIR = UNIT_DIR / "figures" / "data"
FIGURE_RESULTS_DIR = UNIT_DIR / "figures" / "results"
NOTES_DIR = UNIT_DIR / "notes"

COLORBLIND_SAFE = {
    "exercise": "#0077BB",
    "rest": "#EE7733",
    "pooled": "#009988",
}

ROI_ORDER = ["parieto_occipital", "frontal", "central", "midline"]
STAGE_ORDER = ["R1_baseline", "R2_fatigue1", "R3_fatigue2"]
STAGE_LABEL_CN = {
    "R1_baseline": "R1",
    "R2_fatigue1": "R2",
    "R3_fatigue2": "R3",
}
CONDITION_LABEL_CN = {
    "exercise": "Exercise",
    "rest": "Rest",
}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Plot stage SampEn figures")
    parser.add_argument("--dpi", type=int, default=450)
    parser.add_argument("--main-roi", default="midline")
    return parser.parse_args()


def setup_style() -> None:
    plt.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "font.size": 9,
            "axes.titlesize": 10,
            "axes.labelsize": 9,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.grid": True,
            "grid.alpha": 0.18,
            "legend.frameon": False,
            "savefig.bbox": "tight",
        }
    )


def read_required_csv(filename: str, missing: list[str]) -> pd.DataFrame | None:
    path = FIGURE_DATA_DIR / filename
    if not path.exists():
        missing.append(str(path.relative_to(UNIT_DIR)))
        return None
    return pd.read_csv(path)


def save_figure(fig: plt.Figure, stem: str, dpi: int, generated: list[str]) -> None:
    FIGURE_RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    png = FIGURE_RESULTS_DIR / f"{stem}.png"
    svg = FIGURE_RESULTS_DIR / f"{stem}.svg"
    fig.savefig(png, dpi=dpi)
    fig.savefig(svg)
    generated.extend([str(png.relative_to(UNIT_DIR)), str(svg.relative_to(UNIT_DIR))])
    plt.close(fig)


def ordered_rois(values: pd.Series) -> list[str]:
    present = set(values.dropna().astype(str))
    ordered = [roi for roi in ROI_ORDER if roi in present]
    ordered.extend(sorted(present - set(ordered)))
    return ordered


def plot_stage_trajectory(df: pd.DataFrame, dpi: int, generated: list[str]) -> None:
    df = df[df["stage_label"].isin(STAGE_ORDER)].copy()
    if df.empty:
        return
    rois = ordered_rois(df["roi_name"])
    fig, axes = plt.subplots(len(rois), 1, figsize=(6.8, max(2.2, 1.9 * len(rois))), sharex=True)
    if len(rois) == 1:
        axes = [axes]

    for ax, roi in zip(axes, rois):
        roi_df = df[df["roi_name"] == roi].copy()
        for condition, condition_df in roi_df.groupby("condition"):
            color = COLORBLIND_SAFE.get(condition, "#444444")
            x = np.arange(len(STAGE_ORDER))
            condition_means = []
            condition_sems = []
            for stage in STAGE_ORDER:
                values = pd.to_numeric(
                    condition_df.loc[condition_df["stage_label"] == stage, "feature_mean"],
                    errors="coerce",
                ).dropna()
                condition_means.append(values.mean() if len(values) else np.nan)
                condition_sems.append(values.std(ddof=1) / np.sqrt(len(values)) if len(values) > 1 else 0.0)

            for _, subject_df in condition_df.groupby("subject"):
                subject_series = []
                for stage in STAGE_ORDER:
                    stage_values = subject_df.loc[subject_df["stage_label"] == stage, "feature_mean"]
                    subject_series.append(stage_values.iloc[0] if not stage_values.empty else np.nan)
                ax.plot(x, subject_series, color=color, alpha=0.16, linewidth=0.8)

            ax.errorbar(
                x,
                condition_means,
                yerr=condition_sems,
                color=color,
                marker="o",
                linewidth=1.8,
                markersize=4,
                capsize=3,
                label=CONDITION_LABEL_CN.get(condition, condition),
            )

        ax.set_title(roi)
        ax.set_ylabel("Sample entropy")
        ax.set_xticks(np.arange(len(STAGE_ORDER)))
        ax.set_xticklabels([STAGE_LABEL_CN[stage] for stage in STAGE_ORDER])

    axes[0].legend(loc="upper left", ncol=2)
    axes[-1].set_xlabel("Task stage")
    fig.suptitle("Stage-wise EEG sample entropy trajectory", y=1.02, fontsize=11)
    save_figure(fig, "figure3_stage_entropy_trajectory", dpi, generated)


def plot_change_distribution(df: pd.DataFrame, main_roi: str, dpi: int, generated: list[str]) -> None:
    roi_df = df[df["roi_name"] == main_roi].copy()
    if roi_df.empty:
        return
    conditions = [condition for condition in ["exercise", "rest"] if condition in set(roi_df["condition"])]
    fig, ax = plt.subplots(figsize=(4.6, 3.4))
    for idx, condition in enumerate(conditions):
        values = pd.to_numeric(roi_df.loc[roi_df["condition"] == condition, "r3_minus_r1"], errors="coerce").dropna()
        if values.empty:
            continue
        jitter = np.linspace(-0.06, 0.06, len(values)) if len(values) > 1 else np.array([0.0])
        ax.scatter(
            np.full(len(values), idx) + jitter,
            values,
            s=34,
            alpha=0.82,
            color=COLORBLIND_SAFE.get(condition, "#444444"),
            edgecolor="white",
            linewidth=0.6,
            label=CONDITION_LABEL_CN.get(condition, condition),
        )
        ax.boxplot(
            values,
            positions=[idx],
            widths=0.38,
            patch_artist=True,
            showfliers=False,
            boxprops={"facecolor": "none", "edgecolor": COLORBLIND_SAFE.get(condition, "#444444"), "linewidth": 1.2},
            medianprops={"color": COLORBLIND_SAFE.get(condition, "#444444"), "linewidth": 1.3},
            whiskerprops={"color": COLORBLIND_SAFE.get(condition, "#444444")},
            capprops={"color": COLORBLIND_SAFE.get(condition, "#444444")},
        )
    ax.axhline(0, color="#666666", linewidth=0.9, linestyle="--")
    ax.set_xticks(np.arange(len(conditions)))
    ax.set_xticklabels([CONDITION_LABEL_CN.get(condition, condition) for condition in conditions])
    ax.set_ylabel("R3 - R1 sample entropy")
    ax.set_title(f"R3-R1 change distribution ({main_roi})")
    save_figure(fig, "figure4_r3_minus_r1_distribution", dpi, generated)


def plot_behavior_entropy_scatter(df: pd.DataFrame, main_roi: str, dpi: int, generated: list[str]) -> None:
    roi_df = df[df["roi_name"] == main_roi].copy()
    if roi_df.empty or "pvt_median_rt_r3_minus_r1_ms" not in roi_df.columns:
        return
    roi_df["r3_minus_r1"] = pd.to_numeric(roi_df["r3_minus_r1"], errors="coerce")
    roi_df["pvt_median_rt_r3_minus_r1_ms"] = pd.to_numeric(
        roi_df["pvt_median_rt_r3_minus_r1_ms"],
        errors="coerce",
    )
    roi_df = roi_df.dropna(subset=["r3_minus_r1", "pvt_median_rt_r3_minus_r1_ms"])
    if roi_df.empty:
        return

    fig, ax = plt.subplots(figsize=(4.5, 3.4))
    for condition, condition_df in roi_df.groupby("condition"):
        ax.scatter(
            condition_df["pvt_median_rt_r3_minus_r1_ms"],
            condition_df["r3_minus_r1"],
            s=38,
            alpha=0.82,
            color=COLORBLIND_SAFE.get(condition, "#444444"),
            edgecolor="white",
            linewidth=0.6,
            label=CONDITION_LABEL_CN.get(condition, condition),
        )
    if len(roi_df) >= 3:
        x = roi_df["pvt_median_rt_r3_minus_r1_ms"].to_numpy(dtype=float)
        y = roi_df["r3_minus_r1"].to_numpy(dtype=float)
        slope, intercept = np.polyfit(x, y, 1)
        x_line = np.linspace(np.nanmin(x), np.nanmax(x), 100)
        ax.plot(x_line, slope * x_line + intercept, color="#333333", linewidth=1.1, alpha=0.72)

    ax.axhline(0, color="#777777", linewidth=0.8, linestyle="--")
    ax.axvline(0, color="#777777", linewidth=0.8, linestyle="--")
    ax.set_xlabel("PVT median RT change R3-R1 (ms)")
    ax.set_ylabel("Sample entropy change R3-R1")
    ax.set_title(f"Behavior-entropy association ({main_roi})")
    ax.legend(loc="best")
    save_figure(fig, "figure5_behavior_entropy_scatter", dpi, generated)


def write_report(generated: list[str], missing: list[str]) -> None:
    generated_lines = "\n".join(f"- `{item}`" for item in generated) if generated else "- 暂无生成图。"
    missing_lines = "\n".join(f"- `{item}`" for item in missing) if missing else "- 无缺失的图表数据输入。"
    report = f"""# 阶段样本熵图形生成报告

## 已生成图形

{generated_lines}

## 暂缺输入

{missing_lines}

## 说明

本脚本只读取 `figures/data` 下的真实图表数据文件。若正式 EEG 提取尚未完成，不会生成占位图或模拟图。
"""
    NOTES_DIR.mkdir(parents=True, exist_ok=True)
    (NOTES_DIR / "stage_entropy_figure_generation_report.md").write_text(report, encoding="utf-8")


def main() -> None:
    args = parse_args()
    setup_style()
    generated: list[str] = []
    missing: list[str] = []

    trajectory_df = read_required_csv("figure3_stage_entropy_trajectory_data.csv", missing)
    change_df = read_required_csv("figure4_r3_minus_r1_distribution_data.csv", missing)
    scatter_df = read_required_csv("figure5_behavior_entropy_scatter_data.csv", missing)

    if trajectory_df is not None:
        plot_stage_trajectory(trajectory_df, args.dpi, generated)
    if change_df is not None:
        plot_change_distribution(change_df, args.main_roi, args.dpi, generated)
    if scatter_df is not None:
        plot_behavior_entropy_scatter(scatter_df, args.main_roi, args.dpi, generated)

    write_report(generated, missing)
    print(f"Generated figures: {len(generated)}")
    print(f"Missing figure inputs: {len(missing)}")


if __name__ == "__main__":
    main()
