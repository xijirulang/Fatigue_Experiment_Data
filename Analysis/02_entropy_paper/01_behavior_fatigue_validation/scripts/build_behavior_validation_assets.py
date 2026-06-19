from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


UNIT_DIR = Path(__file__).resolve().parents[1]
PAPER_DIR = UNIT_DIR.parent
ANALYSIS_DIR = PAPER_DIR.parent

BEHAVIOR_CSV = ANALYSIS_DIR / "01_behavior" / "data" / "behavior_session_metrics.csv"
CONTEXT_CSV = UNIT_DIR / "data" / "sample_entropy_behavior_stage_context.csv"
TABLE_CSV = UNIT_DIR / "tables" / "paper_behavior_stage_summary.csv"
FIGURE_DATA_CSV = UNIT_DIR / "figures" / "data" / "figure2_behavior_stage_trend_data.csv"
FIGURE_PNG = UNIT_DIR / "figures" / "results" / "figure2_behavior_stage_trend.png"
FIGURE_SVG = UNIT_DIR / "figures" / "results" / "figure2_behavior_stage_trend.svg"

STAGE_ORDER = ["baseline", "fatigue_1", "fatigue_2", "post_intervention"]
STAGE_LABELS = ["Baseline", "Fatigue 1", "Fatigue 2", "Post"]
COLORS = {"exercise": "#0077BB", "rest": "#EE7733"}
METRICS = [
    ("S-P fatigue score", "sp_fatigue_score"),
    ("PVT median RT (ms)", "pvt_rt_median_ms"),
    ("1-back median RT (ms)", "nback_rt_median_ms"),
    ("Stroop median RT (ms)", "stroop_rt_median_ms"),
]
PLOT_METRICS = ["S-P fatigue score", "PVT median RT (ms)"]


def ensure_dirs() -> None:
    CONTEXT_CSV.parent.mkdir(parents=True, exist_ok=True)
    TABLE_CSV.parent.mkdir(parents=True, exist_ok=True)
    FIGURE_DATA_CSV.parent.mkdir(parents=True, exist_ok=True)
    FIGURE_PNG.parent.mkdir(parents=True, exist_ok=True)


def ci95(values: pd.Series) -> tuple[float, float]:
    clean = pd.to_numeric(values, errors="coerce").dropna()
    if clean.empty:
        return np.nan, np.nan
    if len(clean) == 1:
        value = float(clean.iloc[0])
        return value, value
    mean = float(clean.mean())
    sem = float(clean.std(ddof=1) / np.sqrt(len(clean)))
    margin = 1.96 * sem
    return mean - margin, mean + margin


def build_context_table(df: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for stage in STAGE_ORDER:
        stage_df = df[df["stage"] == stage]
        if stage_df.empty:
            continue
        row = {"stage": stage, "session_n": int(len(stage_df))}
        for _, column in METRICS:
            values = pd.to_numeric(stage_df[column], errors="coerce")
            row[f"{column}_mean"] = float(values.mean()) if values.notna().any() else np.nan
            row[f"{column}_median"] = float(values.median()) if values.notna().any() else np.nan
            row[f"{column}_valid_n"] = int(values.notna().sum())
        rows.append(row)
    return pd.DataFrame(rows)


def build_stage_summary(df: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for condition in ["exercise", "rest"]:
        condition_df = df[df["condition"] == condition]
        for stage in STAGE_ORDER:
            stage_df = condition_df[condition_df["stage"] == stage]
            for metric_label, column in METRICS:
                values = pd.to_numeric(stage_df[column], errors="coerce").dropna()
                low, high = ci95(values)
                rows.append(
                    {
                        "condition": condition,
                        "stage": stage,
                        "metric": metric_label,
                        "source_column": column,
                        "n": int(len(values)),
                        "mean": float(values.mean()) if len(values) else np.nan,
                        "sd": float(values.std(ddof=1)) if len(values) > 1 else (0.0 if len(values) == 1 else np.nan),
                        "median": float(values.median()) if len(values) else np.nan,
                        "ci95_low": low,
                        "ci95_high": high,
                    }
                )
    return pd.DataFrame(rows)


def save_stage_figure(stage_summary: pd.DataFrame) -> None:
    plot_df = stage_summary[stage_summary["metric"].isin(PLOT_METRICS)].copy()
    plot_df.to_csv(FIGURE_DATA_CSV, index=False, encoding="utf-8-sig")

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
            "savefig.bbox": "tight",
        }
    )

    fig, axes = plt.subplots(1, 2, figsize=(8.2, 3.4))
    for ax, metric in zip(axes, PLOT_METRICS):
        sub = plot_df[plot_df["metric"] == metric]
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
            yerr = np.vstack(
                [
                    csub["mean"].to_numpy(dtype=float) - csub["ci95_low"].to_numpy(dtype=float),
                    csub["ci95_high"].to_numpy(dtype=float) - csub["mean"].to_numpy(dtype=float),
                ]
            )
            ax.errorbar(
                range(len(STAGE_ORDER)),
                csub["mean"],
                yerr=yerr,
                fmt="none",
                ecolor=COLORS[condition],
                alpha=0.55,
                capsize=3,
            )
        ax.set_title(metric)
        ax.set_xticks(range(len(STAGE_ORDER)))
        ax.set_xticklabels(STAGE_LABELS, rotation=20)
        ax.set_ylabel("Mean with 95% CI")
    axes[0].legend(loc="upper left")

    fig.savefig(FIGURE_PNG, dpi=450)
    fig.savefig(FIGURE_SVG)
    plt.close(fig)


def main() -> None:
    ensure_dirs()
    behavior_df = pd.read_csv(BEHAVIOR_CSV)

    context_df = build_context_table(behavior_df)
    stage_summary = build_stage_summary(behavior_df)

    context_df.to_csv(CONTEXT_CSV, index=False, encoding="utf-8-sig")
    stage_summary.to_csv(TABLE_CSV, index=False, encoding="utf-8-sig")
    save_stage_figure(stage_summary)

    print(f"Behavior rows loaded: {len(behavior_df)}")
    print(f"Context rows written: {len(context_df)}")
    print(f"Stage summary rows written: {len(stage_summary)}")
    print(f"Outputs updated under: {UNIT_DIR}")


if __name__ == "__main__":
    main()
