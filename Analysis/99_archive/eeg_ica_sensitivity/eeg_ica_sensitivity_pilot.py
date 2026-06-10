from __future__ import annotations

import math
import sys
from collections import defaultdict
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib import font_manager


SCRIPT_DIR = Path(__file__).resolve().parent
ANALYSIS_DIR = Path(r"D:\27004\Fatigue_Experiment_Data\Analysis")
ROOT = ANALYSIS_DIR.parent
sys.path.insert(0, str(ANALYSIS_DIR / "90_shared" / "scripts"))

from eeg_runtime_env import prepare_eeg_runtime_env


# 注意：MNE 需要在 import 前准备工作区内的运行目录，避免写入用户目录。
prepare_eeg_runtime_env()
import mne
from mne.preprocessing import ICA

from eeg_analysis_v1_extract_features import (
    CONFIG_PATH,
    EEGFileCache,
    average_reference,
    fft_bandpass,
    load_config,
    read_csv_rows,
    read_epoch_uV,
    relative_band_powers,
    robust_bad_channels,
    to_int,
)


OUT_DIR = SCRIPT_DIR
FIG_DIR = OUT_DIR / "ica_component_reports"
LOG_CSV = OUT_DIR / "ica_exclusion_log.csv"
COMPARISON_CSV = OUT_DIR / "ica_vs_noica_core_features.csv"
DELTA_CSV = OUT_DIR / "ica_vs_noica_paired_deltas.csv"
SUMMARY_MD = OUT_DIR / "ica_sensitivity_summary.md"

# 先做小样本敏感性分析，不直接全量替换主结果。
# Subject_04fy+ 前额 theta/beta 差异最明显；Subject_11gzc+ 是单段、覆盖较高的对照。
PILOT_SESSIONS = [
    ("Subject_04fy+", "rest"),
    ("Subject_04fy+", "exercise"),
    ("Subject_11gzc+", "rest"),
    ("Subject_11gzc+", "exercise"),
]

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

ROI_ORDER = ["frontal", "central", "parieto_occipital", "midline"]
CORE_FEATURES = ["theta", "beta", "theta_over_beta", "theta_over_alpha"]


def configure_chinese_font():
    """配置中文字体，保证 summary 图或后续扩展图能正常显示中文。"""

    for font_path in [
        Path(r"C:\Windows\Fonts\msyh.ttc"),
        Path(r"C:\Windows\Fonts\simhei.ttf"),
        Path(r"C:\Windows\Fonts\NotoSansSC-VF.ttf"),
        Path(r"C:\Windows\Fonts\simsun.ttc"),
    ]:
        if font_path.exists():
            font_manager.fontManager.addfont(str(font_path))
            font_name = font_manager.FontProperties(fname=str(font_path)).get_name()
            plt.rcParams["font.sans-serif"] = [font_name, "DejaVu Sans"]
            plt.rcParams["axes.unicode_minus"] = False
            return font_name
    return None


def make_info(channel_names: list[str], sfreq: float):
    info = mne.create_info(channel_names, sfreq=sfreq, ch_types="eeg")
    montage = mne.channels.make_standard_montage("standard_1020")
    info.set_montage(montage, on_missing="ignore")
    return info


def channel_has_position(info, channel_name: str) -> bool:
    pos = info.get_montage().get_positions()["ch_pos"]
    return channel_name in pos and np.all(np.isfinite(pos[channel_name]))


def load_session_epochs(config: dict, subject: str, condition: str):
    """读取一个 subject-condition 的 clean epoch。

    原始 BrainVision 文件只读，不会写回或覆盖。这里沿用 V1 的坏道和 epoch
    剔除规则；ICA 仅在这些 clean epoch 上拟合。
    """

    output_dir = Path(config["output_dir"])
    epoch_rows = [
        row
        for row in read_csv_rows(output_dir / "eeg_v1_epoch_plan.csv")
        if row["subject"] == subject and row["condition"] == condition
    ]
    inventory_rows = read_csv_rows(Path(config["inventory_csv"]))
    inventory_map = {
        (row["subject"], row["condition"], row["vhdr_file"]): row for row in inventory_rows
    }

    cache = EEGFileCache()
    data_epochs = []
    bad_masks = []
    epoch_meta = []
    channel_names = None
    sfreq = None
    main_filter = config["filter_profiles"]["main"]

    for epoch in epoch_rows:
        inv = inventory_map[(epoch["subject"], epoch["condition"], epoch["vhdr_file"])]
        raw_uV, names, fs = read_epoch_uV(
            cache,
            Path(epoch["vhdr_path"]),
            to_int(epoch["epoch_start_ms"]),
            to_int(epoch["epoch_end_ms"]),
            to_int(inv["recording_start_ms"]),
        )
        if channel_names is None:
            channel_names = names
            sfreq = fs
        if names != channel_names:
            continue

        stds, bad_mask = robust_bad_channels(
            raw_uV,
            config["artifact"]["bad_channel_std_mad_multiplier"],
            config["artifact"]["bad_channel_low_std_scale"],
        )
        reref = average_reference(raw_uV - raw_uV.mean(axis=1, keepdims=True), bad_mask)
        filtered = fft_bandpass(reref, fs, main_filter["low_hz"], main_filter["high_hz"])

        good_mask = ~bad_mask
        reject_epoch = False
        if not np.any(good_mask):
            reject_epoch = True
        else:
            median_std = float(np.median(filtered[good_mask].std(axis=1)))
            p95_ptp = float(np.percentile(np.ptp(filtered[good_mask], axis=1), 95))
            if median_std > float(config["artifact"]["epoch_std_uV"]):
                reject_epoch = True
            if p95_ptp > float(config["artifact"]["epoch_peak_to_peak_uV"]):
                reject_epoch = True
        if int(bad_mask.sum()) > int(config["artifact"]["max_bad_channels_per_epoch"]):
            reject_epoch = True
        if reject_epoch:
            continue

        data_epochs.append(filtered)
        bad_masks.append(bad_mask)
        epoch_meta.append(epoch)

    if not data_epochs or channel_names is None or sfreq is None:
        raise RuntimeError(f"No clean epochs for {subject} {condition}")

    data = np.stack(data_epochs, axis=0)
    bad_masks_arr = np.stack(bad_masks, axis=0)
    return data, bad_masks_arr, channel_names, float(sfreq), epoch_meta


def choose_ica_channels(data_uV: np.ndarray, bad_masks: np.ndarray, channel_names: list[str], sfreq: float):
    """选择用于 ICA 的通道。

    频繁坏道会破坏 ICA 稳定性，因此这里剔除坏道比例超过 20% 的通道；
    没有标准 10-20 坐标的通道也不进入 ICA。
    """

    info_all = make_info([ch for ch in channel_names if ch in STANDARD_EEG_CHANNELS], sfreq)
    keep = []
    keep_indices = []
    for idx, ch_name in enumerate(channel_names):
        if ch_name not in STANDARD_EEG_CHANNELS:
            continue
        if ch_name not in info_all.ch_names or not channel_has_position(info_all, ch_name):
            continue
        bad_fraction = float(bad_masks[:, idx].mean())
        if bad_fraction <= 0.20:
            keep.append(ch_name)
            keep_indices.append(idx)

    if len(keep) < 16:
        raise RuntimeError(f"Too few ICA channels after bad-channel screening: {len(keep)}")

    kept_data = data_uV[:, keep_indices, :].copy()
    kept_bad = bad_masks[:, keep_indices]
    # 个别 epoch 中的零星坏道用 0 填充。由于数据已平均参考并去均值，
    # 0 近似表示该通道在该 epoch 不贡献独立结构；同时会在日志中保留坏道比例。
    kept_data[kept_bad] = 0.0
    return kept_data, keep, keep_indices


def fit_and_mark_ica(epochs: mne.EpochsArray):
    """拟合 ICA，并用 Fp1/Fp2 proxy 自动标记疑似眼动成分。

    当前数据没有独立 EOG 通道，所以这里不是“金标准自动眼电识别”。
    判断规则：
    1. ICA source 与 Fp1/Fp2 平均信号相关较高；
    2. 成分空间权重在前额通道相对集中。
    满足二者之一且相关达到阈值时，作为疑似眼动成分纳入敏感性分析。
    """

    n_components = min(20, len(epochs.ch_names) - 1)
    ica = ICA(n_components=n_components, method="fastica", random_state=97, max_iter="auto")
    ica.fit(epochs, decim=5, verbose="ERROR")

    sources = ica.get_sources(epochs).get_data(copy=True)
    source_flat = sources.transpose(1, 0, 2).reshape(n_components, -1)

    data = epochs.get_data(copy=True)
    proxy_channels = [ch for ch in ["Fp1", "Fp2"] if ch in epochs.ch_names]
    if proxy_channels:
        proxy_idx = [epochs.ch_names.index(ch) for ch in proxy_channels]
    else:
        proxy_idx = [epochs.ch_names.index(ch) for ch in ["F7", "F8"] if ch in epochs.ch_names]
    proxy = data[:, proxy_idx, :].mean(axis=1).reshape(-1)

    components = ica.get_components()
    frontal_channels = [ch for ch in ["Fp1", "Fp2", "F7", "F8", "F3", "F4", "Fz"] if ch in epochs.ch_names]
    frontal_idx = [epochs.ch_names.index(ch) for ch in frontal_channels]

    rows = []
    exclude = []
    for comp_idx in range(n_components):
        source = source_flat[comp_idx]
        if np.std(source) == 0 or np.std(proxy) == 0:
            corr = math.nan
        else:
            corr = float(np.corrcoef(source, proxy)[0, 1])

        weights = np.abs(components[:, comp_idx])
        total_weight = float(weights.sum()) if weights.sum() > 0 else math.nan
        frontal_fraction = (
            float(weights[frontal_idx].sum() / total_weight)
            if np.isfinite(total_weight) and frontal_idx
            else math.nan
        )
        max_channel = epochs.ch_names[int(np.argmax(weights))]
        marked = (
            np.isfinite(corr)
            and abs(corr) >= 0.30
            and (
                frontal_fraction >= 0.30
                or max_channel in frontal_channels
            )
        )
        if marked:
            exclude.append(comp_idx)
        rows.append(
            {
                "component": comp_idx,
                "fp_proxy_corr": corr,
                "frontal_weight_fraction": frontal_fraction,
                "max_weight_channel": max_channel,
                "auto_marked_eog_like": marked,
            }
        )

    # 防止自动规则过度剔除：每个 session 最多剔除相关最高的 2 个疑似眼动成分。
    marked_rows = [row for row in rows if row["auto_marked_eog_like"]]
    marked_rows.sort(key=lambda row: abs(row["fp_proxy_corr"]), reverse=True)
    exclude = [int(row["component"]) for row in marked_rows[:2]]
    for row in rows:
        row["final_excluded"] = int(row["component"]) in exclude

    return ica, rows, exclude


def summarize_roi_features(data_uV: np.ndarray, channel_names: list[str], sfreq: float, config: dict):
    """计算 ICA 前后可比的 ROI 核心频谱指标。"""

    name_to_idx = {name: idx for idx, name in enumerate(channel_names)}
    denominator_band = tuple(config["power"]["denominator_band_hz"])
    buckets = defaultdict(list)
    for epoch_data in data_uV:
        for roi_name in ROI_ORDER:
            roi_channels = [ch for ch in config["roi"][roi_name] if ch in name_to_idx]
            if not roi_channels:
                continue
            roi_signal = epoch_data[[name_to_idx[ch] for ch in roi_channels]].mean(axis=0)
            powers = relative_band_powers(
                roi_signal,
                sfreq,
                config["power"]["bands"],
                denominator_band,
            )
            features = dict(powers)
            for left, right in config["power"]["ratios"]:
                left_value = features.get(left, math.nan)
                right_value = features.get(right, math.nan)
                features[f"{left}_over_{right}"] = (
                    left_value / right_value
                    if right_value and np.isfinite(right_value)
                    else math.nan
                )
            for feature_name in CORE_FEATURES:
                value = features.get(feature_name, math.nan)
                if np.isfinite(value):
                    buckets[(roi_name, feature_name)].append(float(value))

    rows = []
    for (roi_name, feature_name), values in sorted(buckets.items()):
        rows.append(
            {
                "roi_name": roi_name,
                "feature_name": feature_name,
                "epoch_count": len(values),
                "feature_mean": float(np.mean(values)) if values else math.nan,
                "feature_std": float(np.std(values)) if values else math.nan,
            }
        )
    return rows


def save_ica_component_figure(ica: ICA, epochs: mne.EpochsArray, subject: str, condition: str, exclude: list[int]):
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    ica.exclude = exclude
    fig = ica.plot_components(show=False, picks=range(ica.n_components_), inst=epochs)
    if isinstance(fig, list):
        for idx, one_fig in enumerate(fig):
            one_fig.savefig(FIG_DIR / f"{subject}_{condition}_ica_components_{idx + 1}.png", dpi=200)
            plt.close(one_fig)
    else:
        fig.savefig(FIG_DIR / f"{subject}_{condition}_ica_components.png", dpi=200)
        plt.close(fig)


def run_one_session(config: dict, subject: str, condition: str):
    data_uV, bad_masks, all_channels, sfreq, epoch_meta = load_session_epochs(config, subject, condition)
    ica_data_uV, ica_channels, keep_indices = choose_ica_channels(data_uV, bad_masks, all_channels, sfreq)
    info = make_info(ica_channels, sfreq)
    epochs = mne.EpochsArray(ica_data_uV * 1e-6, info, verbose="ERROR")

    ica, component_rows, exclude = fit_and_mark_ica(epochs)
    cleaned_epochs = epochs.copy()
    ica.apply(cleaned_epochs, exclude=exclude, verbose="ERROR")

    before_uV = epochs.get_data(copy=True) * 1e6
    after_uV = cleaned_epochs.get_data(copy=True) * 1e6
    before_rows = summarize_roi_features(before_uV, ica_channels, sfreq, config)
    after_rows = summarize_roi_features(after_uV, ica_channels, sfreq, config)

    before_df = pd.DataFrame(before_rows).set_index(["roi_name", "feature_name"])
    after_df = pd.DataFrame(after_rows).set_index(["roi_name", "feature_name"])
    comparison_rows = []
    for key in sorted(set(before_df.index) & set(after_df.index)):
        roi_name, feature_name = key
        before = before_df.loc[key]
        after = after_df.loc[key]
        comparison_rows.append(
            {
                "subject": subject,
                "condition": condition,
                "roi_name": roi_name,
                "feature_name": feature_name,
                "clean_epoch_count": int(before["epoch_count"]),
                "pre_ica_mean": float(before["feature_mean"]),
                "post_ica_mean": float(after["feature_mean"]),
                "post_minus_pre": float(after["feature_mean"] - before["feature_mean"]),
                "relative_change": (
                    float((after["feature_mean"] - before["feature_mean"]) / before["feature_mean"])
                    if before["feature_mean"] not in (0, math.nan) and np.isfinite(before["feature_mean"])
                    else math.nan
                ),
            }
        )

    log_rows = []
    for row in component_rows:
        log_rows.append(
            {
                "subject": subject,
                "condition": condition,
                "clean_epoch_count": len(epoch_meta),
                "ica_channel_count": len(ica_channels),
                "component": row["component"],
                "fp_proxy_corr": row["fp_proxy_corr"],
                "frontal_weight_fraction": row["frontal_weight_fraction"],
                "max_weight_channel": row["max_weight_channel"],
                "auto_marked_eog_like": row["auto_marked_eog_like"],
                "final_excluded": row["final_excluded"],
                "excluded_components": ";".join(str(item) for item in exclude),
            }
        )

    save_ica_component_figure(ica, epochs, subject, condition, exclude)
    return log_rows, comparison_rows


def make_delta_df(comparison_df: pd.DataFrame):
    """把 ICA 前后的 subject 内 exercise-rest 差异也算出来。

    这个表比单个 session 的 pre/post 更接近论文关心的问题：
    ICA 后“运动 - 静息”的方向是否还保留。
    """

    rows = []
    grouped = comparison_df.groupby(["subject", "roi_name", "feature_name"])
    for (subject, roi_name, feature_name), group in grouped:
        rest = group[group["condition"] == "rest"]
        exercise = group[group["condition"] == "exercise"]
        if rest.empty or exercise.empty:
            continue
        rest_row = rest.iloc[0]
        exercise_row = exercise.iloc[0]
        pre_delta = float(exercise_row["pre_ica_mean"] - rest_row["pre_ica_mean"])
        post_delta = float(exercise_row["post_ica_mean"] - rest_row["post_ica_mean"])
        rows.append(
            {
                "subject": subject,
                "roi_name": roi_name,
                "feature_name": feature_name,
                "pre_ica_exercise_minus_rest": pre_delta,
                "post_ica_exercise_minus_rest": post_delta,
                "post_minus_pre_delta": post_delta - pre_delta,
                "pre_direction": "exercise_higher" if pre_delta > 0 else "exercise_lower",
                "post_direction": "exercise_higher" if post_delta > 0 else "exercise_lower",
            }
        )
    return pd.DataFrame(rows)


def write_summary(log_df: pd.DataFrame, comparison_df: pd.DataFrame, delta_df: pd.DataFrame):
    excluded = (
        log_df[log_df["final_excluded"]]
        .groupby(["subject", "condition"])["component"]
        .apply(lambda s: ", ".join(str(int(x)) for x in s))
        .reset_index()
    )
    if excluded.empty:
        excluded_lines = ["- 自动规则未标记需要剔除的疑似眼动 ICA 成分。"]
    else:
        excluded_lines = [
            f"- {row.subject} / {row.condition}: component {row.component}"
            for row in excluded.itertuples(index=False)
        ]

    key = comparison_df[
        (comparison_df["roi_name"] == "frontal")
        & (comparison_df["feature_name"] == "theta_over_beta")
    ].copy()
    key_lines = []
    for row in key.itertuples(index=False):
        key_lines.append(
            f"- {row.subject} / {row.condition}: pre={row.pre_ica_mean:.4f}, "
            f"post={row.post_ica_mean:.4f}, change={row.post_minus_pre:.4f}"
        )

    delta_key = delta_df[delta_df["feature_name"] == "theta_over_beta"].copy()
    delta_lines = []
    for row in delta_key.itertuples(index=False):
        delta_lines.append(
            f"- {row.subject} / {row.roi_name}: pre_delta={row.pre_ica_exercise_minus_rest:.4f}, "
            f"post_delta={row.post_ica_exercise_minus_rest:.4f}, "
            f"{row.pre_direction} -> {row.post_direction}"
        )

    lines = [
        "# EEG ICA 敏感性分析试运行说明",
        "",
        "## 分析目的",
        "",
        "- 本目录用于评估眼动/眨眼伪迹是否可能影响当前 EEG 频谱结果，尤其是前额 `theta/beta`。",
        "- ICA 结果只作为敏感性分析，不覆盖主分析、不修改原始 BrainVision 文件。",
        "- 原始 `.eeg`、`.vhdr`、`.vmrk` 均只读；本脚本只新增 CSV 和图片报告。",
        "",
        "## 纳入 session",
        "",
    ]
    for subject, condition in PILOT_SESSIONS:
        lines.append(f"- {subject} / {condition}")
    lines.extend(
        [
            "",
            "## 自动标记规则",
            "",
            "- 由于当前数据没有独立 EOG 通道，本脚本使用 `Fp1/Fp2` 平均信号作为眼动 proxy。",
            "- 若 ICA source 与 Fp proxy 相关较高，且成分空间权重集中在前额，则标记为疑似眼动成分。",
            "- 为避免过度清洗，每个 session 最多自动剔除 2 个疑似眼动成分。",
            "- 该流程适合做敏感性分析；正式报告前仍建议人工查看 component topomap。",
            "",
            "## 自动剔除成分",
            "",
            *excluded_lines,
            "",
            "## 前额 theta/beta 的 ICA 前后变化",
            "",
            *key_lines,
            "",
            "## theta/beta 的 exercise-rest 差异是否保留",
            "",
            *delta_lines,
            "",
            "## 输出文件",
            "",
            f"- `{LOG_CSV.name}`：每个 ICA 成分的眼动 proxy 相关、前额权重比例和最终剔除状态。",
            f"- `{COMPARISON_CSV.name}`：ICA 前后核心 ROI 频谱指标对比。",
            f"- `{DELTA_CSV.name}`：ICA 前后 subject 内 `exercise - rest` 差异对比。",
            "- `ica_component_reports/`：每个 session 的 ICA component topomap，红框/标记成分需人工复核。",
            "",
            "## 解释边界",
            "",
            "- 没有 EOG 通道时，自动 ICA 眼动识别不是金标准。",
            "- 如果 ICA 后核心方向保持，说明主结果不太可能完全由眼动伪迹驱动。",
            "- 如果 ICA 后前额指标大幅改变，应在论文中弱化前额解释，优先强调后部 ROI 或把 ICA 版作为主要敏感性结果。",
        ]
    )
    SUMMARY_MD.write_text("\n".join(lines), encoding="utf-8-sig")


def main():
    configure_chinese_font()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    config = load_config(CONFIG_PATH)

    all_logs = []
    all_comparisons = []
    for subject, condition in PILOT_SESSIONS:
        print(f"Running ICA sensitivity: {subject} / {condition}")
        log_rows, comparison_rows = run_one_session(config, subject, condition)
        all_logs.extend(log_rows)
        all_comparisons.extend(comparison_rows)

    log_df = pd.DataFrame(all_logs)
    comparison_df = pd.DataFrame(all_comparisons)
    delta_df = make_delta_df(comparison_df)
    log_df.to_csv(LOG_CSV, index=False, encoding="utf-8-sig")
    comparison_df.to_csv(COMPARISON_CSV, index=False, encoding="utf-8-sig")
    delta_df.to_csv(DELTA_CSV, index=False, encoding="utf-8-sig")
    write_summary(log_df, comparison_df, delta_df)

    print(f"ICA 敏感性分析目录: {OUT_DIR}")
    print(f"session 数: {len(PILOT_SESSIONS)}")
    print(f"component 日志行数: {len(log_df)}")
    print(f"指标对比行数: {len(comparison_df)}")
    print(f"配对差异行数: {len(delta_df)}")


if __name__ == "__main__":
    main()
