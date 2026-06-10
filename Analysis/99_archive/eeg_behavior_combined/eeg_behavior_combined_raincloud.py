from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from scipy import stats
from matplotlib.lines import Line2D


ROOT = Path(r"D:\27004\Fatigue_Experiment_Data")
Analysis_DIR = ROOT / "Analysis"
BEHAVIOR_CSV = Analysis_DIR / "01_behavior" / "data" / "behavior_recovery_deltas.csv"
FEATURES_DIR = Analysis_DIR / "eeg_v1" / "features_v1"
FREQ_SESSION_CSV = FEATURES_DIR / "eeg_v1_session_features.csv"
ENTROPY_SESSION_CSV = FEATURES_DIR / "eeg_v1_entropy_session_features.csv"
OUT_DIR = Analysis_DIR / "99_archive" / "eeg_behavior_combined"

PAIRED_SUBJECTS = [
    "Subject_03ysn+",
    "Subject_04fy+",
    "Subject_07qkz+",
    "Subject_11gzc+",
    "Subject_12wgl+",
]

CONDITION_ORDER = ["rest", "exercise"]
CONDITION_LABELS = {"rest": "Rest", "exercise": "Exercise"}
COLORS = {"rest": "#3b6ea8", "exercise": "#d9781f"}
LIGHT_COLORS = {"rest": "#dbe9f6", "exercise": "#fae1bf"}
NEUTRAL = "#4a4a4a"


@dataclass(frozen=True)
class PlotSpec:
    source: str
    roi_name: str
    feature_name: str
    behavior_col: str
    behavior_label: str
    eeg_label: str
    output_stem: str


PLOT_SPECS = [
    PlotSpec(
        source="frequency",
        roi_name="parieto_occipital",
        feature_name="theta_over_beta",
        behavior_col="pvt_rt_median_delta_ms",
        behavior_label="PVT median RT change (R4 - R3, ms)",
        eeg_label="Parieto-occipital theta/beta",
        output_stem="pvt_parieto_occipital_theta_over_beta",
    ),
    PlotSpec(
        source="entropy",
        roi_name="parieto_occipital",
        feature_name="sample_entropy",
        behavior_col="pvt_rt_median_delta_ms",
        behavior_label="PVT median RT change (R4 - R3, ms)",
        eeg_label="Parieto-occipital sample entropy",
        output_stem="pvt_parieto_occipital_sample_entropy",
    ),
]


def ensure_dirs() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)


def style() -> None:
    sns.set_theme(style="whitegrid", context="paper")
    plt.rcParams["figure.dpi"] = 140
    plt.rcParams["savefig.dpi"] = 220
    plt.rcParams["font.family"] = "DejaVu Sans"
    plt.rcParams["axes.unicode_minus"] = False
    plt.rcParams["axes.titlesize"] = 11
    plt.rcParams["axes.labelsize"] = 10
    plt.rcParams["xtick.labelsize"] = 9
    plt.rcParams["ytick.labelsize"] = 9
    plt.rcParams["legend.fontsize"] = 8
    plt.rcParams["grid.color"] = "#dddddd"
    plt.rcParams["grid.linewidth"] = 0.7
    plt.rcParams["axes.spines.top"] = False
    plt.rcParams["axes.spines.right"] = False


def load_feature_table(source: str) -> pd.DataFrame:
    if source == "frequency":
        df = pd.read_csv(FREQ_SESSION_CSV)
        return df[df["filter_profile"].eq("main")].copy()
    if source == "entropy":
        return pd.read_csv(ENTROPY_SESSION_CSV)
    raise ValueError(f"Unknown feature source: {source}")


def build_plot_dataset(spec: PlotSpec) -> pd.DataFrame:
    behavior = pd.read_csv(BEHAVIOR_CSV)
    features = load_feature_table(spec.source)
    features = features[
        features["roi_name"].eq(spec.roi_name) & features["feature_name"].eq(spec.feature_name)
    ].copy()

    merged = behavior.merge(
        features[
            [
                "subject",
                "condition",
                "window_name",
                "roi_name",
                "feature_name",
                "clean_epoch_count",
                "feature_mean",
                "feature_std",
            ]
        ],
        on=["subject", "condition"],
        how="inner",
    )
    merged["is_paired_main_subject"] = merged["subject"].isin(PAIRED_SUBJECTS)
    paired_counts = merged.groupby("subject")["condition"].nunique()
    merged["has_both_conditions_in_plot"] = merged["subject"].map(paired_counts).eq(2)
    merged["condition_label"] = merged["condition"].map(CONDITION_LABELS)
    return merged.sort_values(["is_paired_main_subject", "subject", "condition"], ascending=[False, True, True])


def regression_label(df: pd.DataFrame, x_col: str, y_col: str) -> str:
    clean = df[[x_col, y_col]].dropna()
    if len(clean) < 3:
        return "n < 3"
    result = stats.linregress(clean[x_col], clean[y_col])
    r2 = result.rvalue**2
    return f"R2={r2:.2f}, p={result.pvalue:.3f}, n={len(clean)}"


def direction_summary(spec: PlotSpec, wide: pd.DataFrame) -> tuple[str, int, float]:
    deltas = wide["exercise"] - wide["rest"]
    if "theta_over" in spec.feature_name:
        return "Exercise < Rest", int((deltas < 0).sum()), float(deltas.mean())
    return "Exercise > Rest", int((deltas > 0).sum()), float(deltas.mean())


def draw_regression_panel(ax: plt.Axes, df: pd.DataFrame, spec: PlotSpec) -> None:
    stat_lines = []
    for condition in CONDITION_ORDER:
        sub = df[df["condition"].eq(condition)].copy()
        marker = "o" if condition == "rest" else "s"
        paired = sub[sub["is_paired_main_subject"]]
        unpaired = sub[~sub["is_paired_main_subject"]]
        ax.scatter(
            unpaired[spec.behavior_col],
            unpaired["feature_mean"],
            s=30,
            marker=marker,
            facecolor="white",
            edgecolor=COLORS[condition],
            linewidth=1.1,
            alpha=0.55,
        )
        ax.scatter(
            paired[spec.behavior_col],
            paired["feature_mean"],
            s=48,
            marker=marker,
            facecolor=COLORS[condition],
            edgecolor="white",
            linewidth=0.8,
            alpha=0.95,
        )
        if len(sub) >= 3:
            sns.regplot(
                data=sub,
                x=spec.behavior_col,
                y="feature_mean",
                scatter=False,
                ci=None,
                color=COLORS[condition],
                line_kws={"linewidth": 1.8, "alpha": 0.95},
                ax=ax,
            )
        stat_lines.append(f"{CONDITION_LABELS[condition]}: {regression_label(sub, spec.behavior_col, 'feature_mean')}")

    ax.axvline(0, color="#777777", linestyle=":", linewidth=0.9)
    ax.set_xlabel(spec.behavior_label)
    ax.set_ylabel(spec.eeg_label)
    ax.set_title("A. Session-level exploratory association", loc="left", fontweight="bold")
    ax.text(
        0.02,
        0.98,
        "\n".join(stat_lines),
        transform=ax.transAxes,
        ha="left",
        va="top",
        fontsize=8,
        color="#333333",
        bbox={"boxstyle": "round,pad=0.25", "facecolor": "white", "edgecolor": "#eeeeee", "alpha": 0.88},
    )
    handles = [
        Line2D([0], [0], marker="o", color="none", markerfacecolor=COLORS["rest"], markeredgecolor="white", markersize=6, label="Rest"),
        Line2D([0], [0], marker="s", color="none", markerfacecolor=COLORS["exercise"], markeredgecolor="white", markersize=6, label="Exercise"),
        Line2D([0], [0], marker="o", color="none", markerfacecolor="white", markeredgecolor="#777777", markersize=5, label="open: single-condition"),
    ]
    ax.legend(handles=handles, loc="lower right", frameon=True, borderpad=0.5, handletextpad=0.5)
    ax.annotate(
        "Negative values indicate faster responses at R4.",
        xy=(0.5, -0.17),
        xycoords="axes fraction",
        ha="center",
        va="top",
        fontsize=7.5,
        color="#555555",
    )


def draw_raincloud_panel(ax: plt.Axes, df: pd.DataFrame, spec: PlotSpec) -> None:
    paired = df[df["is_paired_main_subject"] & df["has_both_conditions_in_plot"]].copy()
    paired["condition"] = pd.Categorical(paired["condition"], categories=CONDITION_ORDER, ordered=True)

    subject_order = sorted(paired["subject"].unique())
    offsets = np.linspace(-0.055, 0.055, max(len(subject_order), 1))
    offset_map = dict(zip(subject_order, offsets))

    for subject, sub in paired.groupby("subject", sort=True):
        sub = sub.set_index("condition").reindex(CONDITION_ORDER)
        xs = np.array([0, 1], dtype=float) + offset_map[subject]
        ys = sub["feature_mean"].to_numpy(dtype=float)
        ax.plot(xs, ys, color="#8a8a8a", linewidth=1.15, alpha=0.75, zorder=3)
        ax.scatter(
            xs[0],
            ys[0],
            color=COLORS["rest"],
            edgecolor="white",
            linewidth=0.8,
            s=48,
            zorder=4,
        )
        ax.scatter(
            xs[1],
            ys[1],
            color=COLORS["exercise"],
            edgecolor="white",
            linewidth=0.8,
            s=48,
            zorder=4,
        )

    for x_pos, condition in enumerate(CONDITION_ORDER):
        vals = paired.loc[paired["condition"].eq(condition), "feature_mean"].dropna()
        mean = vals.mean()
        sem = vals.sem()
        median = vals.median()
        ax.hlines(
            median,
            x_pos - 0.17,
            x_pos + 0.17,
            color="#111111",
            linewidth=1.6,
            zorder=5,
        )
        ax.errorbar(
            x_pos + 0.25,
            mean,
            yerr=sem,
            color=NEUTRAL,
            marker="D",
            markersize=4.5,
            capsize=3,
            linewidth=1.1,
            zorder=5,
        )

    wide = paired.pivot(index="subject", columns="condition", values="feature_mean").dropna()
    if {"exercise", "rest"}.issubset(wide.columns):
        direction_text, direction_count, mean_delta = direction_summary(spec, wide)
        ax.text(
            0.03,
            0.98,
            f"{direction_text} in {direction_count}/{len(wide)} subjects\nmean Exercise-Rest={mean_delta:.3f}",
            ha="left",
            va="top",
            fontsize=8,
            transform=ax.transAxes,
            color="#333333",
            bbox={"boxstyle": "round,pad=0.25", "facecolor": "white", "edgecolor": "#eeeeee", "alpha": 0.9},
        )

    ax.set_xticks([0, 1], [CONDITION_LABELS[c] for c in CONDITION_ORDER])
    ax.set_xlim(-0.28, 1.36)
    ax.set_xlabel("")
    ax.set_ylabel("")
    ax.set_title("B. Paired comparison (n=5)", loc="left", fontweight="bold")
    ax.text(
        0.98,
        0.05,
        "bars: median; diamonds: mean +/- SEM",
        transform=ax.transAxes,
        ha="right",
        va="bottom",
        fontsize=7.5,
        color="#555555",
    )


def save_combined_figure(df: pd.DataFrame, spec: PlotSpec) -> Path:
    fig, axes = plt.subplots(
        1,
        2,
        figsize=(9.6, 4.4),
        sharey=True,
        gridspec_kw={"width_ratios": [1.55, 1.0], "wspace": 0.16},
    )
    draw_regression_panel(axes[0], df, spec)
    draw_raincloud_panel(axes[1], df, spec)
    fig.suptitle(f"PVT RT change and {spec.eeg_label}", y=1.01, fontsize=11.5, fontweight="bold")
    out_path = OUT_DIR / f"{spec.output_stem}_polished.png"
    fig.savefig(out_path, bbox_inches="tight")
    plt.close(fig)
    return out_path


def write_manifest(outputs: list[tuple[PlotSpec, pd.DataFrame, Path]]) -> None:
    lines = [
        "# EEG-Behavior Combined Figure Trial",
        "",
        "Data source: previously generated summary CSV files under `Analysis/`; no raw EEG or raw behavior files were read.",
        "",
    ]
    for spec, df, path in outputs:
        paired_n = (
            df[df["is_paired_main_subject"] & df["has_both_conditions_in_plot"]]["subject"].nunique()
        )
        lines.append(f"- `{path.name}`: `{spec.behavior_col}` vs `{spec.roi_name} {spec.feature_name}`; paired main-analysis subjects n={paired_n}.")
    lines.extend(
        [
            "",
            "Interpretation note: regression and p-values are exploratory because the paired main-analysis sample is small.",
            "For thesis wording, emphasize within-subject direction consistency rather than significance stars.",
        ]
    )
    (OUT_DIR / "figure_manifest.md").write_text("\n".join(lines), encoding="utf-8-sig")


def main() -> None:
    ensure_dirs()
    style()

    outputs: list[tuple[PlotSpec, pd.DataFrame, Path]] = []
    all_data = []
    for spec in PLOT_SPECS:
        df = build_plot_dataset(spec)
        df["plot_source"] = spec.source
        df["plot_output_stem"] = spec.output_stem
        df.to_csv(OUT_DIR / f"{spec.output_stem}_plot_data.csv", index=False, encoding="utf-8-sig")
        all_data.append(df)
        outputs.append((spec, df, save_combined_figure(df, spec)))

    pd.concat(all_data, ignore_index=True).to_csv(
        OUT_DIR / "eeg_behavior_combined_plot_data.csv", index=False, encoding="utf-8-sig"
    )
    write_manifest(outputs)
    print(f"Wrote {len(outputs)} figures to {OUT_DIR}")


if __name__ == "__main__":
    main()

