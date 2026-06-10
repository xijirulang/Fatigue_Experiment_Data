from __future__ import annotations

import csv
import math
from collections import defaultdict
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib import font_manager

import sys


# 本脚本放在独立文件夹中运行，但需要复用 Analysis 下已经验证过的 EEG 读取、
# 坏道识别、重参考、FFT 滤波和频带功率计算函数。这里显式加入父目录，
# 避免复制一份逻辑造成后续维护不一致。
SCRIPT_DIR = Path(__file__).resolve().parent
ANALYSIS_DIR = Path(r"D:\27004\Fatigue_Experiment_Data\Analysis")
ROOT = ANALYSIS_DIR.parent
sys.path.insert(0, str(ANALYSIS_DIR / "90_shared" / "scripts"))

from eeg_runtime_env import prepare_eeg_runtime_env


# MNE 会写配置文件。必须在 import mne 前把运行目录固定到工作区内部，
# 避免写入用户目录导致权限问题，也保证分析产物都在项目里可追踪。
prepare_eeg_runtime_env()
import mne

from eeg_analysis_v1_extract_features import (
    CONFIG_PATH,
    EEGFileCache,
    average_reference,
    choose_session_rows,
    fft_bandpass,
    load_config,
    read_csv_rows,
    read_epoch_uV,
    relative_band_powers,
    robust_bad_channels,
    to_int,
)


OUT_DIR = SCRIPT_DIR
FIG_DIR = OUT_DIR / "figures"
FEATURE_CSV = OUT_DIR / "eeg_channel_frequency_features.csv"
SESSION_CSV = OUT_DIR / "eeg_channel_session_features.csv"
PAIRED_CSV = OUT_DIR / "eeg_channel_paired_deltas.csv"
SUMMARY_MD = OUT_DIR / "eeg_fatigue_state_topomap_summary.md"

# 只画当前 EEG V1 主分析中最稳的配对被试。被试名单从配对结果表读取，
# 而不是手写，保证和前一轮正式 paired summary 保持一致。
PAIRED_SUBJECT_CSV = ANALYSIS_DIR / "eeg_v1" / "features_v1" / "eeg_v1_paired_subject_deltas.csv"

# 这些通道在当前 63 导体系里常见，并且 MNE standard_1020 montage 能定位。
# 若原始文件包含额外通道或非 EEG 通道，本脚本会自动跳过没有标准坐标的通道。
STANDARD_EEG_CHANNELS = [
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
    "FCz",
    "FC2",
    "FC4",
    "FC6",
    "T7",
    "C5",
    "C3",
    "C1",
    "Cz",
    "C2",
    "C4",
    "C6",
    "T8",
    "CP5",
    "CP3",
    "CP1",
    "CPz",
    "CP2",
    "CP4",
    "CP6",
    "P7",
    "P5",
    "P3",
    "P1",
    "Pz",
    "P2",
    "P4",
    "P6",
    "P8",
    "PO7",
    "PO3",
    "POz",
    "PO4",
    "PO8",
    "O1",
    "Oz",
    "O2",
]

# 先画和现有结果最一致、最容易解释的指标。
# theta/beta 是由逐电极相对功率比值计算，不是 ROI 比值。
PLOT_FEATURES = ["theta", "beta", "theta_over_beta", "theta_over_alpha"]

FEATURE_LABELS = {
    "theta": "theta 相对功率",
    "beta": "beta 相对功率",
    "theta_over_beta": "theta/beta",
    "theta_over_alpha": "theta/alpha",
}


def configure_chinese_font():
    """为图中的中文标题配置字体。

    Windows 上 Matplotlib 默认的 DejaVu Sans 不包含中文字符，会导致标题变成方框。
    这里优先使用系统常见中文字体；如果都不存在，脚本仍继续运行，只是图片标题可能缺字。
    """

    candidate_paths = [
        Path(r"C:\Windows\Fonts\msyh.ttc"),
        Path(r"C:\Windows\Fonts\simhei.ttf"),
        Path(r"C:\Windows\Fonts\NotoSansSC-VF.ttf"),
        Path(r"C:\Windows\Fonts\simsun.ttc"),
    ]
    for font_path in candidate_paths:
        if font_path.exists():
            font_manager.fontManager.addfont(str(font_path))
            font_name = font_manager.FontProperties(fname=str(font_path)).get_name()
            plt.rcParams["font.sans-serif"] = [font_name, "DejaVu Sans"]
            plt.rcParams["axes.unicode_minus"] = False
            return font_name
    return None


def write_csv(path: Path, rows: list[dict]):
    path.parent.mkdir(parents=True, exist_ok=True)
    if not rows:
        return
    with path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def load_paired_subjects() -> list[str]:
    df = pd.read_csv(PAIRED_SUBJECT_CSV, encoding="utf-8-sig")
    subjects = sorted(df["subject"].dropna().unique().tolist())
    return subjects


def make_info(channel_names: list[str]):
    info = mne.create_info(ch_names=channel_names, sfreq=250.0, ch_types="eeg")
    montage = mne.channels.make_standard_montage("standard_1020")
    info.set_montage(montage, on_missing="ignore")
    return info


def channel_has_position(info, channel_name: str) -> bool:
    pos = info.get_montage().get_positions()["ch_pos"]
    return channel_name in pos and np.all(np.isfinite(pos[channel_name]))


def select_plot_channels(channel_names: list[str]) -> list[str]:
    info = make_info([name for name in channel_names if name in STANDARD_EEG_CHANNELS])
    return [name for name in info.ch_names if channel_has_position(info, name)]


def extract_channel_features():
    config = load_config(CONFIG_PATH)
    output_dir = Path(config["output_dir"])
    session_plan_rows = read_csv_rows(output_dir / "eeg_v1_session_plan.csv")
    epoch_plan_rows = read_csv_rows(output_dir / "eeg_v1_epoch_plan.csv")
    inventory_rows = read_csv_rows(Path(config["inventory_csv"]))

    paired_subjects = load_paired_subjects()
    selected_sessions = [
        row
        for row in choose_session_rows(session_plan_rows, ["ready_main"], None)
        if row["subject"] in paired_subjects
    ]
    selected_keys = {(row["subject"], row["condition"]) for row in selected_sessions}
    selected_epochs = [
        row for row in epoch_plan_rows if (row["subject"], row["condition"]) in selected_keys
    ]

    inventory_map = {
        (row["subject"], row["condition"], row["vhdr_file"]): row for row in inventory_rows
    }
    cache = EEGFileCache()
    epoch_rows = []
    session_buckets = defaultdict(list)

    denominator_band = tuple(config["power"]["denominator_band_hz"])
    main_filter = config["filter_profiles"]["main"]

    for epoch in selected_epochs:
        inv = inventory_map[(epoch["subject"], epoch["condition"], epoch["vhdr_file"])]
        raw_uV, channel_names, fs = read_epoch_uV(
            cache,
            Path(epoch["vhdr_path"]),
            to_int(epoch["epoch_start_ms"]),
            to_int(epoch["epoch_end_ms"]),
            to_int(inv["recording_start_ms"]),
        )

        stds, bad_mask = robust_bad_channels(
            raw_uV,
            config["artifact"]["bad_channel_std_mad_multiplier"],
            config["artifact"]["bad_channel_low_std_scale"],
        )
        reref = average_reference(raw_uV - raw_uV.mean(axis=1, keepdims=True), bad_mask)
        filtered = fft_bandpass(reref, fs, main_filter["low_hz"], main_filter["high_hz"])

        # 沿用 V1 的保守 epoch 剔除逻辑：坏道过多、整体标准差过大、
        # 或 95 分位峰峰值过大时，不纳入地形图聚合。
        good_mask = ~bad_mask
        reject_epoch = False
        reject_reason = []
        if not np.any(good_mask):
            reject_epoch = True
            reject_reason.append("no_good_channels")
        else:
            median_std = float(np.median(filtered[good_mask].std(axis=1)))
            p95_ptp = float(np.percentile(np.ptp(filtered[good_mask], axis=1), 95))
            if median_std > float(config["artifact"]["epoch_std_uV"]):
                reject_epoch = True
                reject_reason.append("main_std")
            if p95_ptp > float(config["artifact"]["epoch_peak_to_peak_uV"]):
                reject_epoch = True
                reject_reason.append("main_ptp")
        if int(bad_mask.sum()) > int(config["artifact"]["max_bad_channels_per_epoch"]):
            reject_epoch = True
            reject_reason.append("too_many_bad_channels")

        if reject_epoch:
            epoch_rows.append(
                {
                    "subject": epoch["subject"],
                    "condition": epoch["condition"],
                    "epoch_index": epoch["epoch_index"],
                    "channel": "",
                    "feature_name": "",
                    "feature_value": "",
                    "artifact_status": "rejected",
                    "artifact_reason": "; ".join(sorted(set(reject_reason))),
                }
            )
            continue

        for ch_idx, ch_name in enumerate(channel_names):
            if ch_name not in STANDARD_EEG_CHANNELS or bad_mask[ch_idx]:
                continue
            powers = relative_band_powers(
                filtered[ch_idx],
                fs,
                config["power"]["bands"],
                denominator_band,
            )
            feature_values = dict(powers)
            for left, right in config["power"]["ratios"]:
                left_value = feature_values.get(left, math.nan)
                right_value = feature_values.get(right, math.nan)
                ratio_name = f"{left}_over_{right}"
                feature_values[ratio_name] = (
                    left_value / right_value
                    if right_value and np.isfinite(right_value)
                    else math.nan
                )

            for feature_name, feature_value in feature_values.items():
                if not np.isfinite(feature_value):
                    continue
                row = {
                    "subject": epoch["subject"],
                    "condition": epoch["condition"],
                    "epoch_index": epoch["epoch_index"],
                    "channel": ch_name,
                    "feature_name": feature_name,
                    "feature_value": float(feature_value),
                    "artifact_status": "clean",
                    "artifact_reason": "",
                }
                epoch_rows.append(row)
                session_buckets[
                    (epoch["subject"], epoch["condition"], ch_name, feature_name)
                ].append(float(feature_value))

    session_rows = []
    for key, values in sorted(session_buckets.items()):
        subject, condition, channel, feature_name = key
        clean_values = [value for value in values if np.isfinite(value)]
        session_rows.append(
            {
                "subject": subject,
                "condition": condition,
                "channel": channel,
                "feature_name": feature_name,
                "clean_epoch_count": len(clean_values),
                "feature_mean": float(np.mean(clean_values)) if clean_values else math.nan,
                "feature_std": float(np.std(clean_values)) if clean_values else math.nan,
            }
        )

    write_csv(FEATURE_CSV, epoch_rows)
    write_csv(SESSION_CSV, session_rows)
    return selected_sessions, selected_epochs, session_rows


def summarize_paired(session_rows: list[dict]):
    session_df = pd.DataFrame(session_rows)
    pivot = (
        session_df.pivot_table(
            index=["subject", "channel", "feature_name"],
            columns="condition",
            values=["feature_mean", "feature_std", "clean_epoch_count"],
            aggfunc="first",
        )
        .sort_index()
        .reset_index()
    )
    pivot.columns = [
        "_".join(col).strip("_") if isinstance(col, tuple) else col for col in pivot.columns
    ]
    pivot = pivot.dropna(subset=["feature_mean_exercise", "feature_mean_rest"])
    pivot["exercise_minus_rest"] = pivot["feature_mean_exercise"] - pivot["feature_mean_rest"]
    pivot["direction"] = np.where(
        pivot["exercise_minus_rest"] > 0,
        "exercise_higher",
        "exercise_lower",
    )
    pivot.to_csv(PAIRED_CSV, index=False, encoding="utf-8-sig")
    return pivot


def plot_feature_topomap(group_df: pd.DataFrame, feature_name: str, channel_order: list[str]):
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    info = make_info(channel_order)

    values = {}
    for state in ["rest", "exercise", "exercise_minus_rest"]:
        col = "feature_mean_rest" if state == "rest" else state
        if state == "exercise":
            col = "feature_mean_exercise"
        series = group_df.set_index("channel")[col]
        values[state] = np.array([series.get(ch, np.nan) for ch in channel_order], dtype=float)

    # rest/exercise 使用同一个色标，差异图使用以 0 为中心的对称色标。
    state_all = np.concatenate([values["rest"], values["exercise"]])
    state_abs = float(np.nanmax(np.abs(state_all))) if np.any(np.isfinite(state_all)) else 1.0
    delta_abs = (
        float(np.nanmax(np.abs(values["exercise_minus_rest"])))
        if np.any(np.isfinite(values["exercise_minus_rest"]))
        else 1.0
    )

    fig, axes = plt.subplots(1, 3, figsize=(10.2, 3.4), constrained_layout=True)
    titles = ["静息", "运动", "运动 - 静息"]
    states = ["rest", "exercise", "exercise_minus_rest"]
    cmaps = ["RdBu_r", "RdBu_r", "RdBu_r"]
    vlims = [(0, state_abs), (0, state_abs), (-delta_abs, delta_abs)]

    for ax, title, state, cmap, vlim in zip(axes, titles, states, cmaps, vlims):
        # MNE 的 plot_topomap 是传感器空间插值图。它只能说明头皮电极层面的
        # 空间分布，不应解释为脑源定位或皮层激活位置。
        im, _ = mne.viz.plot_topomap(
            values[state],
            info,
            axes=ax,
            show=False,
            cmap=cmap,
            vlim=vlim,
            contours=6,
            sensors=True,
            extrapolate="head",
        )
        ax.set_title(title, fontsize=11)
        cbar = fig.colorbar(im, ax=ax, shrink=0.72)
        cbar.ax.tick_params(labelsize=8)

    fig.suptitle(f"逐电极头皮地形图：{FEATURE_LABELS.get(feature_name, feature_name)}", fontsize=13)
    out_path = FIG_DIR / f"eeg_channel_topomap_{feature_name}.png"
    fig.savefig(out_path, dpi=300, facecolor="white")
    plt.close(fig)
    return out_path


def make_topomap_figures(paired_df: pd.DataFrame):
    plot_paths = []
    for feature_name in PLOT_FEATURES:
        feature_df = paired_df[paired_df["feature_name"] == feature_name].copy()
        if feature_df.empty:
            continue
        group = (
            feature_df.groupby("channel", as_index=False)
            .agg(
                feature_mean_rest=("feature_mean_rest", "mean"),
                feature_mean_exercise=("feature_mean_exercise", "mean"),
                exercise_minus_rest=("exercise_minus_rest", "mean"),
                paired_n=("subject", "nunique"),
            )
            .sort_values("channel")
        )
        channels = select_plot_channels(group["channel"].tolist())
        group = group[group["channel"].isin(channels)].copy()
        if len(group) < 8:
            continue
        plot_paths.append(plot_feature_topomap(group, feature_name, channels))
    return plot_paths


def write_summary(selected_sessions, selected_epochs, paired_df: pd.DataFrame, plot_paths: list[Path]):
    paired_subjects = sorted(paired_df["subject"].dropna().unique().tolist())
    lines = [
        "# 不同疲劳恢复状态 EEG 头皮地形图说明",
        "",
        "## 分析定位",
        "",
        "- 本文件夹用于探索性绘制不同恢复条件下的 EEG 头皮地形图。",
        "- 当前图基于 `R3 结束 -> R4 开始` 恢复窗口，比较 `exercise` 与 `rest`。",
        "- 图中数值来自逐电极相对频带功率或频带比值，先在每个被试-条件内跨 clean epoch 平均，再在配对被试间平均。",
        "- 这些图是 scalp-level topography，不是源定位图，不能表述为某个皮层脑区被激活。",
        "",
        "## 纳入范围",
        "",
        f"- 配对被试数：{len(paired_subjects)}",
        f"- 配对被试：{', '.join(paired_subjects)}",
        f"- 纳入 session 数：{len(selected_sessions)}",
        f"- 候选 epoch 数：{len(selected_epochs)}",
        "- 滤波：主分析 `1-40 Hz`",
        "- 切段：30 s，无重叠",
        "- 伪迹剔除：沿用 EEG V1 主频谱特征脚本中的坏道和 epoch 剔除规则",
        "",
        "## 输出文件",
        "",
        f"- `{FEATURE_CSV.name}`：epoch 级逐电极频谱特征",
        f"- `{SESSION_CSV.name}`：subject-condition-channel 级均值",
        f"- `{PAIRED_CSV.name}`：配对被试逐电极 exercise-rest 差异",
    ]
    for path in plot_paths:
        lines.append(f"- `figures/{path.name}`：{path.stem} 地形图")

    lines.extend(
        [
            "",
            "## 论文写法建议",
            "",
            "可以写为：为直观展示恢复窗口内 EEG 频谱特征的头皮空间分布，本研究基于标准 10-20 电极坐标绘制逐电极 scalp topography。该图仅用于传感器层面的空间可视化，不进行源定位解释。",
            "",
            "## 当前图形可读出的方向",
            "",
            "- `theta/beta` 差异图整体偏负，尤其前额区域更明显，和既有 ROI 结果中 `frontal theta_over_beta`、`parieto_occipital theta_over_beta` 在运动条件下更低的方向一致。",
            "- `beta` 图可用于辅助观察运动条件下是否存在后部区域相对升高的空间趋势；正式表述仍应以 ROI 配对摘要为主。",
            "- `theta` 与 `theta/alpha` 更适合做补充展示，避免单独拔高解释。",
            "",
            "## 解释边界",
            "",
            "- 当前样本量仍小，地形图主要用于辅助展示方向，不宜单独作为显著性证据。",
            "- 差异图为 `exercise - rest`，正值表示运动条件更高，负值表示静息条件更高。",
            "- 由于每个被试存在坏道剔除，个别电极的有效被试数可能略少于总体配对被试数。",
            "- 样本熵逐电极 topomap 本轮暂不计算；当前熵结果仍建议使用已有 ROI 投影图。",
        ]
    )
    SUMMARY_MD.write_text("\n".join(lines), encoding="utf-8-sig")


def main():
    configure_chinese_font()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    selected_sessions, selected_epochs, session_rows = extract_channel_features()
    paired_df = summarize_paired(session_rows)
    plot_paths = make_topomap_figures(paired_df)
    write_summary(selected_sessions, selected_epochs, paired_df, plot_paths)

    print(f"Topomap 工作目录: {OUT_DIR}")
    print(f"纳入 session 数: {len(selected_sessions)}")
    print(f"候选 epoch 数: {len(selected_epochs)}")
    print(f"配对差异行数: {len(paired_df)}")
    print(f"生成图片数: {len(plot_paths)}")


if __name__ == "__main__":
    main()

