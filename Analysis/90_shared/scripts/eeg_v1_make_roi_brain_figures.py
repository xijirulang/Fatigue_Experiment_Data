from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.lines import Line2D
from matplotlib.patches import Arc, Circle, Polygon

from eeg_runtime_env import prepare_eeg_runtime_env


prepare_eeg_runtime_env()
import mne


ROOT = Path(r"D:\27004\Fatigue_Experiment_Data")
Analysis_DIR = ROOT / "Analysis"
FIGURES_DIR = Analysis_DIR / "eeg_v1" / "figures_v1"
FEATURES_DIR = Analysis_DIR / "eeg_v1" / "features_v1"
CONFIG_PATH = Analysis_DIR / "90_shared" / "eeg_analysis_v1_config.toml"

PAIR_GROUP_CSV = FEATURES_DIR / "eeg_v1_paired_group_summary.csv"
ENTROPY_GROUP_CSV = FEATURES_DIR / "eeg_v1_entropy_paired_group_summary.csv"
MANIFEST_PATH = FIGURES_DIR / "figure_manifest.md"

ROI_ORDER = ["frontal", "central", "parieto_occipital", "midline"]
ROI_COLORS = {
    "frontal": "#d55e00",
    "central": "#009e73",
    "parieto_occipital": "#0072b2",
    "midline": "#f0a202",
}
BACKGROUND_DOT = "#d9d9d9"
TEXT_COLOR = "#1f2937"
OFF_WHITE = "#fbfaf7"
ALL_CHANNELS = [
    "Fp1",
    "Fp2",
    "F7",
    "F3",
    "Fz",
    "F4",
    "F8",
    "FC5",
    "FC3",
    "FC1",
    "FC2",
    "FC4",
    "FC6",
    "T7",
    "C3",
    "C1",
    "Cz",
    "C2",
    "C4",
    "T8",
    "CP5",
    "CP3",
    "CP1",
    "CPz",
    "CP2",
    "CP4",
    "CP6",
    "P7",
    "P3",
    "P1",
    "Pz",
    "P2",
    "P4",
    "P8",
    "PO3",
    "POz",
    "PO4",
    "O1",
    "Oz",
    "O2",
]


def load_roi_config():
    import tomllib

    with CONFIG_PATH.open("rb") as handle:
        config = tomllib.load(handle)
    return config["roi"]


def make_positions():
    info = mne.create_info(ch_names=ALL_CHANNELS, sfreq=250.0, ch_types="eeg")
    montage = mne.channels.make_standard_montage("standard_1020")
    info.set_montage(montage)
    pos = np.array([info.get_montage().get_positions()["ch_pos"][ch][:2] for ch in ALL_CHANNELS], dtype=float)
    return info, pos


def _draw_head_outline(ax):
    head = Circle((0, 0), 0.115, edgecolor="#4b5563", facecolor="none", lw=2.0)
    nose = Polygon([(-0.02, 0.11), (0.0, 0.135), (0.02, 0.11)], closed=False, fill=False, edgecolor="#4b5563", lw=2.0)
    ear_left = Arc((-0.12, 0), 0.03, 0.07, theta1=270, theta2=90, edgecolor="#4b5563", lw=2.0)
    ear_right = Arc((0.12, 0), 0.03, 0.07, theta1=90, theta2=270, edgecolor="#4b5563", lw=2.0)
    for patch in (head, nose, ear_left, ear_right):
        ax.add_patch(patch)
    ax.set_xlim(-0.16, 0.16)
    ax.set_ylim(-0.15, 0.16)
    ax.set_aspect("equal")
    ax.axis("off")


def _roi_membership_map(roi_config):
    membership = {ch: [] for ch in ALL_CHANNELS}
    for roi_name, members in roi_config.items():
        for ch in members:
            if ch in membership:
                membership[ch].append(roi_name)
    return membership


def make_combined_roi_layout(roi_config, pos):
    fig, ax = plt.subplots(figsize=(6.8, 6.8), facecolor=OFF_WHITE)
    ax.set_facecolor(OFF_WHITE)
    _draw_head_outline(ax)
    membership = _roi_membership_map(roi_config)
    ax.scatter(pos[:, 0], pos[:, 1], s=110, c=BACKGROUND_DOT, edgecolors="white", linewidths=1.0, zorder=2)
    for idx, ch in enumerate(ALL_CHANNELS):
        rois = membership[ch]
        if not rois:
            continue
        base_roi = rois[0]
        ax.scatter(
            pos[idx, 0],
            pos[idx, 1],
            s=170,
            c=ROI_COLORS[base_roi],
            edgecolors="white",
            linewidths=1.2,
            zorder=3,
        )
        if "midline" in rois:
            ax.scatter(
                pos[idx, 0],
                pos[idx, 1],
                s=270,
                facecolors="none",
                edgecolors=ROI_COLORS["midline"],
                linewidths=2.0,
                zorder=4,
            )
        ax.text(pos[idx, 0], pos[idx, 1] + 0.0105, ch, ha="center", va="bottom", fontsize=8, color=TEXT_COLOR)

    handles = [
        Line2D([0], [0], marker="o", color="w", label="Frontal", markerfacecolor=ROI_COLORS["frontal"], markersize=10),
        Line2D([0], [0], marker="o", color="w", label="Central", markerfacecolor=ROI_COLORS["central"], markersize=10),
        Line2D([0], [0], marker="o", color="w", label="Parieto-occipital", markerfacecolor=ROI_COLORS["parieto_occipital"], markersize=10),
        Line2D([0], [0], marker="o", color=ROI_COLORS["midline"], label="Midline overlay", markerfacecolor="none", markersize=12, lw=0),
    ]
    ax.legend(handles=handles, loc="lower center", bbox_to_anchor=(0.5, -0.08), ncol=2, frameon=False, fontsize=10)
    ax.set_title("EEG ROI Sensor Layout", fontsize=18, color=TEXT_COLOR, pad=16)
    fig.tight_layout()
    fig.savefig(FIGURES_DIR / "eeg_roi_sensor_layout.png", dpi=220, bbox_inches="tight", facecolor=OFF_WHITE)
    plt.close(fig)


def make_roi_masks_grid(roi_config, pos):
    fig, axes = plt.subplots(2, 2, figsize=(9.6, 9.2), facecolor=OFF_WHITE)
    axes = axes.ravel()
    membership = _roi_membership_map(roi_config)
    for ax, roi_name in zip(axes, ROI_ORDER):
        ax.set_facecolor(OFF_WHITE)
        _draw_head_outline(ax)
        ax.scatter(pos[:, 0], pos[:, 1], s=90, c="#e5e7eb", edgecolors="white", linewidths=1.0, zorder=1)
        selected = [idx for idx, ch in enumerate(ALL_CHANNELS) if roi_name in membership[ch]]
        ax.scatter(
            pos[selected, 0],
            pos[selected, 1],
            s=180,
            c=ROI_COLORS[roi_name],
            edgecolors="white",
            linewidths=1.2,
            zorder=2,
        )
        for idx in selected:
            ax.text(pos[idx, 0], pos[idx, 1] + 0.0105, ALL_CHANNELS[idx], ha="center", va="bottom", fontsize=8, color=TEXT_COLOR)
        ax.set_title(roi_name.replace("_", "-").title(), fontsize=15, color=TEXT_COLOR, pad=10)
    fig.suptitle("ROI-by-ROI EEG Sensor Masks", fontsize=20, color=TEXT_COLOR, y=0.98)
    fig.tight_layout()
    fig.savefig(FIGURES_DIR / "eeg_roi_masks_grid.png", dpi=220, bbox_inches="tight", facecolor=OFF_WHITE)
    plt.close(fig)


def _roi_projection_values(metric_map: dict[str, float], roi_config):
    values = []
    membership = _roi_membership_map(roi_config)
    for ch in ALL_CHANNELS:
        rois = membership[ch]
        projected = [metric_map[roi] for roi in rois if roi in metric_map]
        values.append(float(np.mean(projected)) if projected else np.nan)
    return np.array(values, dtype=float)


def make_result_projection_maps(info, pos, roi_config):
    pair_group = pd.read_csv(PAIR_GROUP_CSV)
    entropy_group = pd.read_csv(ENTROPY_GROUP_CSV)
    metric_specs = [
        ("theta_over_beta", "ROI-projected theta/beta delta", "RdBu_r"),
        ("beta", "ROI-projected beta delta", "RdBu_r"),
        ("theta", "ROI-projected theta delta", "RdBu_r"),
    ]

    fig, axes = plt.subplots(1, 3, figsize=(12.6, 4.5), facecolor=OFF_WHITE)
    for ax, (feature_name, title, cmap) in zip(axes, metric_specs):
        metric_df = pair_group[pair_group["feature_name"] == feature_name]
        metric_map = {row.roi_name: row.delta_mean for row in metric_df.itertuples(index=False)}
        data = _roi_projection_values(metric_map, roi_config)
        vmax = np.nanmax(np.abs(data))
        mne.viz.plot_topomap(
            data,
            pos,
            axes=ax,
            show=False,
            cmap=cmap,
            vlim=(-vmax, vmax),
            contours=6,
            extrapolate="head",
            sphere=0.115,
            sensors=True,
            names=None,
        )
        ax.set_title(title, fontsize=13, color=TEXT_COLOR)
    fig.suptitle("Key EEG Frequency Results as ROI-Based Scalp Projections", fontsize=18, color=TEXT_COLOR, y=0.98)
    fig.tight_layout()
    fig.savefig(FIGURES_DIR / "eeg_v1_roi_projection_frequency.png", dpi=220, bbox_inches="tight", facecolor=OFF_WHITE)
    plt.close(fig)

    fig, axes = plt.subplots(1, 2, figsize=(8.8, 4.5), facecolor=OFF_WHITE)
    entropy_df = entropy_group[entropy_group["feature_name"] == "sample_entropy"]
    entropy_map = {row.roi_name: row.delta_mean for row in entropy_df.itertuples(index=False)}
    data = _roi_projection_values(entropy_map, roi_config)
    vmax = np.nanmax(np.abs(data))
    mne.viz.plot_topomap(
        data,
        pos,
        axes=axes[0],
        show=False,
        cmap="RdBu_r",
        vlim=(-vmax, vmax),
        contours=6,
        extrapolate="head",
        sphere=0.115,
        sensors=True,
        names=None,
    )
    axes[0].set_title("ROI-projected sample entropy delta", fontsize=13, color=TEXT_COLOR)

    focus_map = {
        "frontal": entropy_map.get("frontal", 0.0),
        "parieto_occipital": entropy_map.get("parieto_occipital", 0.0),
        "central": 0.0,
        "midline": entropy_map.get("midline", 0.0),
    }
    focus_data = _roi_projection_values(focus_map, roi_config)
    vmax_focus = np.nanmax(np.abs(focus_data))
    mne.viz.plot_topomap(
        focus_data,
        pos,
        axes=axes[1],
        show=False,
        cmap="RdBu_r",
        vlim=(-vmax_focus, vmax_focus),
        contours=6,
        extrapolate="head",
        sphere=0.115,
        sensors=True,
        names=None,
    )
    axes[1].set_title("Entropy emphasis in posterior ROI", fontsize=13, color=TEXT_COLOR)
    fig.suptitle("Sample Entropy Scalp Projection", fontsize=18, color=TEXT_COLOR, y=0.98)
    fig.tight_layout()
    fig.savefig(FIGURES_DIR / "eeg_v1_roi_projection_entropy.png", dpi=220, bbox_inches="tight", facecolor=OFF_WHITE)
    plt.close(fig)


def update_manifest():
    old = MANIFEST_PATH.read_text(encoding="utf-8-sig") if MANIFEST_PATH.exists() else "# EEG Figure Manifest\n"
    extra_lines = [
        "- `eeg_roi_sensor_layout.png`: all EEG ROI sensors on one scalp layout, with midline shown as overlay rings.",
        "- `eeg_roi_masks_grid.png`: four-panel ROI mask figure for frontal, central, parieto-occipital, and midline sensors.",
        "- `eeg_v1_roi_projection_frequency.png`: ROI-level frequency results projected back onto the scalp for visual interpretation.",
        "- `eeg_v1_roi_projection_entropy.png`: ROI-level sample entropy deltas projected onto the scalp.",
        "- Note: projection figures are schematic scalp projections based on ROI averages, not source localization maps.",
    ]
    lines = old.strip().splitlines()
    for line in extra_lines:
        if line not in lines:
            lines.append(line)
    MANIFEST_PATH.write_text("\n".join(lines) + "\n", encoding="utf-8-sig")


def main():
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    plt.style.use("default")
    roi_config = load_roi_config()
    info, pos = make_positions()
    make_combined_roi_layout(roi_config, pos)
    make_roi_masks_grid(roi_config, pos)
    make_result_projection_maps(info, pos, roi_config)
    update_manifest()
    print(f"ROI figures written to: {FIGURES_DIR}")


if __name__ == "__main__":
    main()

