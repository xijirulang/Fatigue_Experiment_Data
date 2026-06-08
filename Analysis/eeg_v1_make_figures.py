from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns


ROOT = Path(r"D:\27004\Fatigue_Experiment_Data")
FEATURES_DIR = ROOT / "Analysis" / "eeg_v1" / "features_v1"
FIGURES_DIR = ROOT / "Analysis" / "eeg_v1" / "figures_v1"

PAIR_GROUP_CSV = FEATURES_DIR / "eeg_v1_paired_group_summary.csv"
PAIR_SUBJECT_CSV = FEATURES_DIR / "eeg_v1_paired_subject_deltas.csv"
ENTROPY_GROUP_CSV = FEATURES_DIR / "eeg_v1_entropy_paired_group_summary.csv"
ENTROPY_SUBJECT_CSV = FEATURES_DIR / "eeg_v1_entropy_paired_subject_deltas.csv"
OUT_MANIFEST = FIGURES_DIR / "figure_manifest.md"

ROI_ORDER = ["frontal", "central", "midline", "parieto_occipital"]
FEATURE_ORDER = ["theta", "alpha", "beta", "theta_over_alpha", "theta_over_beta"]
KEY_FEATURES = [
    ("frontal", "theta_over_beta"),
    ("parieto_occipital", "theta_over_beta"),
    ("parieto_occipital", "theta"),
    ("parieto_occipital", "beta"),
]
REST_COLOR = "#8c8c8c"
EXERCISE_COLOR = "#d55e00"
SUBJECT_COLORS = ["#0072b2", "#009e73", "#cc79a7", "#e69f00", "#56b4e9"]


def ensure_dirs():
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)


def style():
    sns.set_theme(style="whitegrid", context="talk")
    plt.rcParams["figure.dpi"] = 140
    plt.rcParams["savefig.dpi"] = 200


def savefig(fig: plt.Figure, path: Path):
    fig.tight_layout()
    fig.savefig(path, bbox_inches="tight")
    plt.close(fig)


def plot_delta_heatmap(group_df: pd.DataFrame):
    heatmap_df = (
        group_df.pivot(index="roi_name", columns="feature_name", values="delta_mean")
        .reindex(index=ROI_ORDER, columns=FEATURE_ORDER)
    )
    fig, ax = plt.subplots(figsize=(10, 4.8))
    sns.heatmap(
        heatmap_df,
        annot=True,
        fmt=".3f",
        cmap="RdBu_r",
        center=0.0,
        linewidths=0.5,
        cbar_kws={"label": "Exercise - Rest"},
        ax=ax,
    )
    ax.set_title("EEG Relative Power and Ratio Deltas")
    ax.set_xlabel("Feature")
    ax.set_ylabel("ROI")
    savefig(fig, FIGURES_DIR / "eeg_v1_frequency_delta_heatmap.png")


def _plot_roi_feature_subject_lines(ax, sub_df: pd.DataFrame, roi_name: str, feature_name: str):
    plot_df = sub_df[(sub_df["roi_name"] == roi_name) & (sub_df["feature_name"] == feature_name)].copy()
    plot_df = plot_df.sort_values("subject")
    subjects = plot_df["subject"].tolist()
    for idx, row in enumerate(plot_df.itertuples(index=False)):
        color = SUBJECT_COLORS[idx % len(SUBJECT_COLORS)]
        ax.plot([0, 1], [row.feature_mean_rest, row.feature_mean_exercise], color=color, alpha=0.9)
        ax.scatter(0, row.feature_mean_rest, color=REST_COLOR, edgecolor=color, s=70, zorder=3)
        ax.scatter(1, row.feature_mean_exercise, color=EXERCISE_COLOR, edgecolor=color, s=70, zorder=3)
        ax.text(1.04, row.feature_mean_exercise, row.subject.replace("Subject_", ""), fontsize=9, color=color)
    ax.set_xticks([0, 1], ["Rest", "Exercise"])
    ax.set_title(f"{roi_name}\n{feature_name}")
    ax.set_ylabel("Feature Mean")
    ax.set_xlim(-0.2, 1.4)
    return subjects


def plot_key_subject_panels(subject_df: pd.DataFrame):
    fig, axes = plt.subplots(2, 2, figsize=(11.5, 8.2), sharex=False)
    axes = axes.ravel()
    for ax, (roi_name, feature_name) in zip(axes, KEY_FEATURES):
        _plot_roi_feature_subject_lines(ax, subject_df, roi_name, feature_name)
    fig.suptitle("Key EEG Paired Trends in Ready-Main Subjects", y=1.02)
    savefig(fig, FIGURES_DIR / "eeg_v1_key_subject_panels.png")


def plot_ratio_roi_profiles(subject_df: pd.DataFrame):
    ratio_df = subject_df[subject_df["feature_name"].isin(["theta_over_alpha", "theta_over_beta"])].copy()
    fig, axes = plt.subplots(1, 2, figsize=(12.5, 4.8), sharey=False)
    for ax, feature_name in zip(axes, ["theta_over_alpha", "theta_over_beta"]):
        feat_df = ratio_df[ratio_df["feature_name"] == feature_name].copy()
        for idx, subject in enumerate(sorted(feat_df["subject"].unique())):
            sub = feat_df[feat_df["subject"] == subject].set_index("roi_name").reindex(ROI_ORDER).reset_index()
            color = SUBJECT_COLORS[idx % len(SUBJECT_COLORS)]
            ax.plot(
                ROI_ORDER,
                sub["feature_mean_rest"],
                color=color,
                linestyle="--",
                marker="o",
                alpha=0.65,
            )
            ax.plot(
                ROI_ORDER,
                sub["feature_mean_exercise"],
                color=color,
                linestyle="-",
                marker="o",
                alpha=0.95,
            )
        ax.set_title(feature_name)
        ax.set_xlabel("ROI")
        ax.set_ylabel("Feature Mean")
        ax.tick_params(axis="x", rotation=15)
    axes[0].text(0.02, 0.96, "Dashed = Rest", transform=axes[0].transAxes, fontsize=10, va="top")
    axes[0].text(0.02, 0.88, "Solid = Exercise", transform=axes[0].transAxes, fontsize=10, va="top")
    fig.suptitle("ROI Profiles for Theta-Based Ratios", y=1.02)
    savefig(fig, FIGURES_DIR / "eeg_v1_ratio_roi_profiles.png")


def plot_entropy_panels(subject_df: pd.DataFrame):
    fig, axes = plt.subplots(1, 2, figsize=(10.5, 4.8), sharey=False)
    chosen_rois = ["frontal", "parieto_occipital"]
    for ax, roi_name in zip(axes, chosen_rois):
        plot_df = subject_df[subject_df["roi_name"] == roi_name].copy().sort_values("subject")
        for idx, row in enumerate(plot_df.itertuples(index=False)):
            color = SUBJECT_COLORS[idx % len(SUBJECT_COLORS)]
            ax.plot([0, 1], [row.feature_mean_rest, row.feature_mean_exercise], color=color, alpha=0.9)
            ax.scatter(0, row.feature_mean_rest, color=REST_COLOR, edgecolor=color, s=70, zorder=3)
            ax.scatter(1, row.feature_mean_exercise, color=EXERCISE_COLOR, edgecolor=color, s=70, zorder=3)
            ax.text(1.04, row.feature_mean_exercise, row.subject.replace("Subject_", ""), fontsize=9, color=color)
        ax.set_xticks([0, 1], ["Rest", "Exercise"])
        ax.set_title(f"{roi_name}\nsample_entropy")
        ax.set_ylabel("Feature Mean")
        ax.set_xlim(-0.2, 1.4)
    fig.suptitle("ROI Sample Entropy Paired Trends", y=1.02)
    savefig(fig, FIGURES_DIR / "eeg_v1_entropy_subject_panels.png")


def write_manifest(lines: list[str]):
    OUT_MANIFEST.write_text("\n".join(lines), encoding="utf-8-sig")


def main():
    ensure_dirs()
    style()

    group_df = pd.read_csv(PAIR_GROUP_CSV)
    subject_df = pd.read_csv(PAIR_SUBJECT_CSV)

    plot_delta_heatmap(group_df)
    plot_key_subject_panels(subject_df)
    plot_ratio_roi_profiles(subject_df)

    lines = []
    lines.append("# EEG Figure Manifest")
    lines.append("")
    lines.append("- `eeg_v1_frequency_delta_heatmap.png`: ROI x feature group delta heatmap (`exercise - rest`).")
    lines.append("- `eeg_v1_key_subject_panels.png`: strongest and most consistent paired subject-level trends.")
    lines.append("- `eeg_v1_ratio_roi_profiles.png`: ROI profiles of `theta_over_alpha` and `theta_over_beta`.")

    if ENTROPY_GROUP_CSV.exists() and ENTROPY_SUBJECT_CSV.exists():
        entropy_subject_df = pd.read_csv(ENTROPY_SUBJECT_CSV)
        plot_entropy_panels(entropy_subject_df)
        lines.append("- `eeg_v1_entropy_subject_panels.png`: paired ROI sample entropy subject plots.")

    write_manifest(lines)
    print(f"Figures written to: {FIGURES_DIR}")


if __name__ == "__main__":
    main()

