from __future__ import annotations

import csv
import math
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats


PROJECT_DIR = Path(__file__).resolve().parents[1]
ROOT_DIR = PROJECT_DIR.parent
PROCESSED_DIR = PROJECT_DIR / "data" / "processed"
PROJECT_FIG_DIR = PROJECT_DIR / "figures"
Analysis_FIG_DIR = ROOT_DIR / "Analysis" / "03_graph_paper" / "figures"


PALETTE = {
    "blue": "#2F5D8C",
    "orange": "#C96F2D",
    "green": "#3A7D44",
    "purple": "#6E5A9A",
    "gray": "#6B7280",
    "light_gray": "#D1D5DB",
    "dark": "#111827",
}


METRIC_LABELS = {
    "global_efficiency": "Global efficiency",
    "local_efficiency": "Local efficiency",
    "node_strength_mean": "Node strength",
    "characteristic_path_length": "Path length",
    "clustering_coefficient": "Clustering",
    "nodal_efficiency_mean": "Nodal efficiency",
}


SUBJECT_LABELS = {
    "Subject_03ysn+": "S03",
    "Subject_04fy+": "S04",
    "Subject_07qkz+": "S07",
    "Subject_11gzc+": "S11",
    "Subject_12wgl+": "S12",
}


def ensure_dirs() -> None:
    PROJECT_FIG_DIR.mkdir(parents=True, exist_ok=True)
    Analysis_FIG_DIR.mkdir(parents=True, exist_ok=True)


def style_axes(ax: plt.Axes) -> None:
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color("#9CA3AF")
    ax.spines["bottom"].set_color("#9CA3AF")
    ax.tick_params(colors="#374151", labelsize=9)
    ax.yaxis.label.set_color("#111827")
    ax.xaxis.label.set_color("#111827")
    ax.title.set_color("#111827")
    ax.grid(axis="y", color="#E5E7EB", linewidth=0.8, zorder=0)


def save_figure(fig: plt.Figure, stem: str) -> list[Path]:
    paths = []
    for out_dir in [PROJECT_FIG_DIR, Analysis_FIG_DIR]:
        for suffix in [".png", ".svg", ".pdf"]:
            path = out_dir / f"{stem}{suffix}"
            kwargs = {"bbox_inches": "tight"}
            if suffix == ".png":
                kwargs["dpi"] = 450
            fig.savefig(path, **kwargs)
            paths.append(path)
    plt.close(fig)
    return paths


def read_density() -> pd.DataFrame:
    df = pd.read_csv(PROCESSED_DIR / "density_sweep_alpha_graph_summary.csv")
    df["density"] = df["density"].astype(float)
    df["delta_mean"] = df["delta_mean"].astype(float)
    return df


def read_node_scope() -> pd.DataFrame:
    df = pd.read_csv(PROCESSED_DIR / "node_scope_sensitivity_graph_comparison.csv")
    df["density"] = df["density"].astype(float)
    df["variable_delta_mean"] = df["variable_delta_mean"].astype(float)
    df["fixed_delta_mean"] = df["fixed_delta_mean"].astype(float)
    return df


def read_behavior_subjects() -> pd.DataFrame:
    df = pd.read_csv(PROCESSED_DIR / "graph_behavior_subject_table.csv")
    df["density"] = df["density"].astype(float)
    return df


def figure_density_sweep() -> list[Path]:
    df = read_density()
    metrics = [
        "global_efficiency",
        "local_efficiency",
        "node_strength_mean",
        "characteristic_path_length",
    ]
    colors = [PALETTE["blue"], PALETTE["green"], PALETTE["orange"], PALETTE["purple"]]
    fig, axes = plt.subplots(2, 2, figsize=(7.2, 5.4), constrained_layout=True)
    for ax, metric, color in zip(axes.ravel(), metrics, colors):
        sub = df[df["metric_name"] == metric].sort_values("density")
        ax.axhline(0, color="#9CA3AF", linewidth=1.0, zorder=1)
        ax.plot(
            sub["density"],
            sub["delta_mean"],
            marker="o",
            color=color,
            linewidth=2.2,
            markersize=5.5,
            zorder=3,
        )
        ax.set_title(METRIC_LABELS[metric], fontsize=11, fontweight="bold")
        ax.set_xlabel("Graph density", fontsize=9.5)
        ax.set_ylabel("Exercise - Rest", fontsize=9.5)
        ax.set_xticks([0.15, 0.20, 0.25, 0.30])
        style_axes(ax)
    fig.suptitle("Alpha Graph Metrics Across Density Thresholds", fontsize=13, fontweight="bold")
    return save_figure(fig, "graph_density_sweep_alpha")


def figure_node_scope_comparison() -> list[Path]:
    df = read_node_scope()
    df = df[(df["band"] == "alpha") & (df["method"] == "debiased_wpli")]
    metrics = [
        "global_efficiency",
        "local_efficiency",
        "node_strength_mean",
        "characteristic_path_length",
    ]
    fig, axes = plt.subplots(2, 2, figsize=(7.2, 5.4), constrained_layout=True)
    for ax, metric in zip(axes.ravel(), metrics):
        row = df[df["metric_name"] == metric].iloc[0]
        values = [row["variable_delta_mean"], row["fixed_delta_mean"]]
        colors = [PALETTE["gray"], PALETTE["blue"]]
        ax.axhline(0, color="#9CA3AF", linewidth=1.0, zorder=1)
        bars = ax.bar(["Variable nodes", "Fixed nodes"], values, color=colors, width=0.58, zorder=3)
        for bar, value in zip(bars, values):
            ax.text(
                bar.get_x() + bar.get_width() / 2,
                value,
                f"{value:.3f}",
                ha="center",
                va="bottom" if value >= 0 else "top",
                fontsize=8,
            )
        ax.set_title(METRIC_LABELS[metric], fontsize=11, fontweight="bold")
        ax.set_ylabel("Exercise - Rest", fontsize=9.5)
        style_axes(ax)
    fig.suptitle("Alpha Graph Metrics: Variable vs Fixed Nodes", fontsize=13, fontweight="bold")
    return save_figure(fig, "graph_node_scope_alpha")


def annotate_subjects(ax: plt.Axes, x: pd.Series, y: pd.Series, subjects: pd.Series) -> None:
    for xi, yi, subject in zip(x, y, subjects):
        label = SUBJECT_LABELS.get(subject, subject.replace("Subject_", "S"))
        ax.annotate(label, (xi, yi), xytext=(4, 4), textcoords="offset points", fontsize=7.5, color=PALETTE["dark"])


def add_regression(ax: plt.Axes, x: pd.Series, y: pd.Series, color: str) -> tuple[float, float]:
    mask = np.isfinite(x) & np.isfinite(y)
    xs = x[mask].astype(float)
    ys = y[mask].astype(float)
    if len(xs) >= 2:
        slope, intercept = np.polyfit(xs, ys, 1)
        x_line = np.linspace(xs.min(), xs.max(), 100)
        ax.plot(x_line, slope * x_line + intercept, color=color, linewidth=1.6, alpha=0.85)
    if len(xs) >= 3:
        spearman = stats.spearmanr(xs, ys)
        return float(spearman.statistic), float(spearman.pvalue)
    return math.nan, math.nan


def figure_behavior_scatter() -> list[Path]:
    df = read_behavior_subjects()
    df = df[np.isclose(df["density"], 0.20)].copy()
    panels = [
        (
            "alpha_graph_shift_score_z",
            "rt_composite_exercise_advantage_z",
            "Graph shift score",
            "RT recovery advantage (z)",
            PALETTE["blue"],
        ),
        (
            "alpha_graph_shift_score_z",
            "stroop_acc_delta_pct_exercise_advantage",
            "Graph shift score",
            "Stroop accuracy advantage (%)",
            PALETTE["green"],
        ),
        (
            "characteristic_path_length_delta",
            "rt_composite_exercise_advantage_z",
            "Path length delta",
            "RT recovery advantage (z)",
            PALETTE["purple"],
        ),
    ]
    fig, axes = plt.subplots(1, 3, figsize=(10.6, 3.35), constrained_layout=True)
    for ax, (x_col, y_col, x_label, y_label, color) in zip(axes, panels):
        x = df[x_col].astype(float)
        y = df[y_col].astype(float)
        ax.scatter(x, y, s=58, color=color, edgecolor="white", linewidth=0.8, zorder=4)
        annotate_subjects(ax, x, y, df["subject"])
        rho, p_value = add_regression(ax, x, y, color)
        ax.axhline(0, color="#D1D5DB", linewidth=0.9, zorder=1)
        ax.axvline(0, color="#D1D5DB", linewidth=0.9, zorder=1)
        ax.set_title(f"Spearman rho={rho:.2f}, n=5", fontsize=10, fontweight="bold")
        ax.set_xlabel(x_label, fontsize=9.5)
        ax.set_ylabel(y_label, fontsize=9.5)
        style_axes(ax)
    fig.suptitle("Alpha Graph Reorganization and Behavioral Recovery", fontsize=13, fontweight="bold")
    return save_figure(fig, "graph_behavior_coupling_scatter")


def figure_subject_heatmap() -> list[Path]:
    df = read_behavior_subjects()
    df = df[np.isclose(df["density"], 0.20)].copy()
    metrics = [
        "global_efficiency_delta",
        "local_efficiency_delta",
        "node_strength_mean_delta",
        "characteristic_path_length_delta",
        "rt_composite_exercise_advantage_z",
        "acc_composite_exercise_advantage_z",
    ]
    labels = [
        "Global eff.",
        "Local eff.",
        "Node strength",
        "Path length",
        "RT advantage",
        "Acc. advantage",
    ]
    matrix = df[metrics].astype(float).to_numpy()
    z_matrix = np.zeros_like(matrix, dtype=float)
    for idx in range(matrix.shape[1]):
        col = matrix[:, idx]
        sd = np.nanstd(col, ddof=1)
        z_matrix[:, idx] = (col - np.nanmean(col)) / sd if sd > 0 else 0
    subjects = [SUBJECT_LABELS.get(subject, subject) for subject in df["subject"]]
    fig, ax = plt.subplots(figsize=(7.4, 3.6), constrained_layout=True)
    im = ax.imshow(z_matrix, cmap="RdBu_r", vmin=-1.8, vmax=1.8, aspect="auto")
    ax.set_xticks(np.arange(len(labels)), labels=labels, rotation=35, ha="right", fontsize=9)
    ax.set_yticks(np.arange(len(subjects)), labels=subjects, fontsize=9)
    ax.set_title("Subject-Level Graph and Behavior Patterns", fontsize=13, fontweight="bold")
    for i in range(z_matrix.shape[0]):
        for j in range(z_matrix.shape[1]):
            ax.text(j, i, f"{z_matrix[i, j]:.1f}", ha="center", va="center", fontsize=7.5, color="#111827")
    cbar = fig.colorbar(im, ax=ax, shrink=0.82)
    cbar.set_label("Column z-score", fontsize=9)
    ax.tick_params(length=0)
    for spine in ax.spines.values():
        spine.set_visible(False)
    return save_figure(fig, "graph_subject_pattern_heatmap")


def write_manifest(saved: dict[str, list[Path]]) -> None:
    lines = [
        "# Graph Theory Figure Manifest",
        "",
        "All figures are generated from processed CSV outputs only.",
        "",
        "## Figures",
        "",
    ]
    descriptions = {
        "graph_density_sweep_alpha": "Alpha graph metrics across density thresholds.",
        "graph_node_scope_alpha": "Variable-node versus fixed-node alpha graph metric comparison.",
        "graph_behavior_coupling_scatter": "Subject-level coupling between alpha graph shift and behavioral recovery.",
        "graph_subject_pattern_heatmap": "Subject-level z-scored graph and behavior pattern heatmap.",
    }
    for stem, paths in saved.items():
        lines.append(f"### `{stem}`")
        lines.append("")
        lines.append(descriptions.get(stem, "Generated figure."))
        lines.append("")
        for path in paths:
            if path.suffix == ".png":
                lines.append(f"- PNG: `{path}`")
            elif path.suffix == ".svg":
                lines.append(f"- SVG: `{path}`")
            elif path.suffix == ".pdf":
                lines.append(f"- PDF: `{path}`")
        lines.append("")
    for out_dir in [PROJECT_FIG_DIR, Analysis_FIG_DIR]:
        (out_dir / "figure_manifest.md").write_text("\n".join(lines), encoding="utf-8-sig")


def write_captions() -> None:
    lines = [
        "# 图论分析图表建议图注",
        "",
        "## graph_density_sweep_alpha",
        "",
        "图 X. 固定节点集条件下 alpha 频段图论指标在不同网络密度阈值下的运动-静息差异。纵轴为 exercise - rest。全局效率、局部效率和节点强度在 0.15、0.20、0.25、0.30 四个密度下均低于静息，特征路径长度在四个密度下均高于静息，提示 alpha 频段图层级拓扑方向不依赖单一阈值。",
        "",
        "## graph_node_scope_alpha",
        "",
        "图 X. alpha 频段图论指标在 variable-node 与 fixed-node 两种节点定义下的运动-静息差异比较。固定节点分析用于控制 epoch 级坏道导致的节点集合变化。全局效率、局部效率、节点强度和特征路径长度在两种节点定义下方向一致，说明 alpha 图层级结果具有一定稳健性。",
        "",
        "## graph_behavior_coupling_scatter",
        "",
        "图 X. alpha 图拓扑重构指标与行为恢复优势的被试水平关系。每个点代表 1 名配对被试。正的行为恢复优势表示运动相对静息恢复更好。该图用于展示探索性趋势：alpha 图重构与反应时恢复优势呈负相关倾向，而与 Stroop 准确率恢复优势呈正相关倾向。由于样本量为 n=5，相关结果仅作为假设生成。",
        "",
        "## graph_subject_pattern_heatmap",
        "",
        "图 X. 5 名配对被试在 alpha 图指标和行为恢复优势上的标准化模式。颜色表示每列内 z 分数，用于展示被试间差异和图论-行为关系的异质性。该图不用于显著性检验，仅作为探索性个体差异展示。",
        "",
    ]
    for out_dir in [PROJECT_FIG_DIR, Analysis_FIG_DIR]:
        (out_dir / "figure_captions_zh.md").write_text("\n".join(lines), encoding="utf-8-sig")


def main() -> None:
    plt.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "axes.titlesize": 11,
            "axes.labelsize": 9.5,
            "figure.facecolor": "white",
            "axes.facecolor": "white",
            "savefig.facecolor": "white",
            "svg.fonttype": "none",
            "pdf.fonttype": 42,
        }
    )
    ensure_dirs()
    saved = {
        "graph_density_sweep_alpha": figure_density_sweep(),
        "graph_node_scope_alpha": figure_node_scope_comparison(),
        "graph_behavior_coupling_scatter": figure_behavior_scatter(),
        "graph_subject_pattern_heatmap": figure_subject_heatmap(),
    }
    write_manifest(saved)
    write_captions()


if __name__ == "__main__":
    main()

