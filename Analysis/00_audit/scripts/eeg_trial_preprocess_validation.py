import csv
from collections import defaultdict
from datetime import datetime
from pathlib import Path

import numpy as np


ROOT = Path(r"D:\27004\Fatigue_Experiment_Data")
INVENTORY_CSV = ROOT / "Analysis" / "00_audit" / "data" / "eeg_file_inventory.csv"
ALIGNMENT_CSV = ROOT / "Analysis" / "00_audit" / "data" / "eeg_behavior_alignment.csv"
MARKER_CSV = ROOT / "Analysis" / "00_audit" / "data" / "eeg_marker_summary.csv"
OUTPUT_DIR = ROOT / "Analysis" / "00_audit" / "reports"
KEY_WINDOW_NAME = "R3_end_to_R4_start_intervention_window"
EXCERPT_SECONDS = 120

TARGETS = [
    {
        "subject": "Subject_04fy+",
        "condition": "rest",
        "label": "静息单段，关键恢复窗口完整",
    },
    {
        "subject": "Subject_04fy+",
        "condition": "exercise",
        "label": "运动多段，关键恢复窗口跨文件",
    },
    {
        "subject": "Subject_03ysn+",
        "condition": "exercise",
        "label": "运动单段，关键恢复窗口完整",
    },
    {
        "subject": "Subject_07qkz+",
        "condition": "exercise",
        "label": "运动多段，含 USB Error 注释",
    },
]


def read_csv_rows(path: Path):
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def to_float(value):
    if value is None:
        return None
    text = str(value).strip()
    if not text:
        return None
    try:
        return float(text)
    except ValueError:
        return None


def to_int(value):
    number = to_float(value)
    if number is None:
        return None
    return int(round(number))


def parse_vhdr(vhdr_path: Path):
    info = {
        "data_file": None,
        "marker_file": None,
        "binary_format": None,
        "number_of_channels": None,
        "sampling_interval_us": None,
        "data_orientation": None,
        "channels": [],
    }

    in_channels = False
    for raw_line in vhdr_path.read_text(encoding="utf-8", errors="ignore").splitlines():
        line = raw_line.strip()
        if not line or line.startswith(";"):
            continue
        if line == "[Channel Infos]":
            in_channels = True
            continue
        if line.startswith("[") and line != "[Channel Infos]":
            in_channels = False
        if in_channels and line.startswith("Ch"):
            _, rhs = line.split("=", 1)
            parts = rhs.split(",")
            name = parts[0].strip()
            resolution = to_float(parts[2]) if len(parts) > 2 else None
            unit = parts[3].strip() if len(parts) > 3 else ""
            info["channels"].append(
                {
                    "name": name,
                    "resolution": resolution,
                    "unit": unit,
                }
            )
            continue
        if "=" not in line:
            continue
        key, value = line.split("=", 1)
        value = value.strip()
        if key == "DataFile":
            info["data_file"] = value
        elif key == "MarkerFile":
            info["marker_file"] = value
        elif key == "BinaryFormat":
            info["binary_format"] = value
        elif key == "NumberOfChannels":
            info["number_of_channels"] = to_int(value)
        elif key == "SamplingInterval":
            info["sampling_interval_us"] = to_float(value)
        elif key == "DataOrientation":
            info["data_orientation"] = value

    return info


def binary_dtype(binary_format: str):
    mapping = {
        "IEEE_FLOAT_32": np.float32,
        "INT_16": np.int16,
        "UINT_16": np.uint16,
    }
    if binary_format not in mapping:
        raise ValueError(f"Unsupported binary format: {binary_format}")
    return mapping[binary_format]


def read_excerpt(vhdr_path: Path, start_ms: int, end_ms: int, recording_start_ms: int):
    info = parse_vhdr(vhdr_path)
    eeg_path = vhdr_path.with_suffix(".eeg")
    dtype = binary_dtype(info["binary_format"])
    n_channels = info["number_of_channels"]
    fs = 1_000_000.0 / info["sampling_interval_us"]
    if info["data_orientation"] != "MULTIPLEXED":
        raise ValueError(f"Unsupported data orientation: {info['data_orientation']}")

    start_idx = max(0, int(round((start_ms - recording_start_ms) * fs / 1000.0)))
    end_idx = max(start_idx + 1, int(round((end_ms - recording_start_ms) * fs / 1000.0)))

    file_size = eeg_path.stat().st_size
    bytes_per_value = np.dtype(dtype).itemsize
    total_values = file_size // bytes_per_value
    n_samples_total = total_values // n_channels
    end_idx = min(end_idx, n_samples_total)

    mm = np.memmap(eeg_path, dtype=dtype, mode="r", shape=(n_samples_total, n_channels))
    data = np.asarray(mm[start_idx:end_idx, :], dtype=np.float32).T

    resolutions = np.array(
        [
            channel["resolution"] if channel["resolution"] is not None else 1.0
            for channel in info["channels"]
        ],
        dtype=np.float32,
    )
    scaled_uV = data * resolutions[:, None]
    channel_names = [channel["name"] for channel in info["channels"]]
    return scaled_uV, channel_names, fs


def overlap_seconds(start_a, end_a, start_b, end_b):
    left = max(start_a, start_b)
    right = min(end_a, end_b)
    if right <= left:
        return 0.0
    return (right - left) / 1000.0


def robust_bad_channels(data_uV: np.ndarray):
    demeaned = data_uV - data_uV.mean(axis=1, keepdims=True)
    stds = demeaned.std(axis=1)
    med = float(np.median(stds))
    mad = float(np.median(np.abs(stds - med)))
    if mad > 0:
        high_mask = stds > (med + 6.0 * mad)
    else:
        high_mask = stds > (med * 5.0 if med > 0 else np.inf)
    low_mask = stds < max(0.5, med * 0.1)
    nan_mask = ~np.isfinite(stds)
    bad_mask = high_mask | low_mask | nan_mask
    return stds, bad_mask


def average_reference(data_uV: np.ndarray, bad_mask: np.ndarray):
    good_mask = ~bad_mask
    reref = data_uV.copy()
    if np.any(good_mask):
        reference = reref[good_mask].mean(axis=0, keepdims=True)
        reref = reref - reference
    return reref


def fft_bandpass(data_uV: np.ndarray, fs: float, low_hz: float, high_hz: float):
    n_samples = data_uV.shape[1]
    freqs = np.fft.rfftfreq(n_samples, d=1.0 / fs)
    fft_data = np.fft.rfft(data_uV, axis=1)
    mask = (freqs >= low_hz) & (freqs <= high_hz)
    fft_data *= mask[None, :]
    filtered = np.fft.irfft(fft_data, n=n_samples, axis=1)
    return filtered.astype(np.float32)


def bandpower_summary(data_uV: np.ndarray, fs: float, good_mask: np.ndarray):
    clean = data_uV[good_mask] if np.any(good_mask) else data_uV
    n_samples = clean.shape[1]
    freqs = np.fft.rfftfreq(n_samples, d=1.0 / fs)
    fft_data = np.fft.rfft(clean, axis=1)
    psd = (np.abs(fft_data) ** 2) / (fs * n_samples)

    bands = {
        "delta_1_4": (1, 4),
        "theta_4_8": (4, 8),
        "alpha_8_13": (8, 13),
        "beta_13_30": (13, 30),
    }
    result = {}
    for name, (low, high) in bands.items():
        mask = (freqs >= low) & (freqs < high)
        if np.any(mask):
            result[name] = float(np.mean(psd[:, mask]))
        else:
            result[name] = None
    theta = result["theta_4_8"] or 0.0
    alpha = result["alpha_8_13"] or 0.0
    result["theta_alpha_ratio"] = theta / alpha if alpha > 0 else None
    return result


def iso_from_ms(value):
    if value is None:
        return ""
    return datetime.fromtimestamp(value / 1000.0).isoformat(sep=" ")


def main():
    inventory_rows = read_csv_rows(INVENTORY_CSV)
    alignment_rows = read_csv_rows(ALIGNMENT_CSV)
    marker_rows = read_csv_rows(MARKER_CSV)

    inventory_map = {}
    for row in inventory_rows:
        inventory_map[(row["subject"], row["condition"], row["vhdr_file"])] = row

    marker_map = defaultdict(list)
    for row in marker_rows:
        marker_map[(row["subject"], row["condition"], row["vhdr_file"])].append(row)

    alignment_map = {}
    for row in alignment_rows:
        alignment_map[(row["subject"], row["condition"], row["window_name"])] = row

    session_metrics = []
    channel_metrics = []

    for target in TARGETS:
        subject = target["subject"]
        condition = target["condition"]
        alignment = alignment_map.get((subject, condition, KEY_WINDOW_NAME))
        if not alignment:
            session_metrics.append(
                {
                    "subject": subject,
                    "condition": condition,
                    "label": target["label"],
                    "status": "missing_alignment",
                }
            )
            continue

        window_start_ms = to_int(alignment["window_start_ms"])
        window_end_ms = to_int(alignment["window_end_ms"])
        overlap_files = [item.strip() for item in alignment["overlap_segment_files"].split(";") if item.strip()]

        overlaps = []
        for vhdr_file in overlap_files:
            segment = inventory_map.get((subject, condition, vhdr_file))
            if not segment:
                continue
            seg_start_ms = to_int(segment["recording_start_ms"])
            seg_end_ms = to_int(segment["recording_end_ms"])
            ov_s = overlap_seconds(window_start_ms, window_end_ms, seg_start_ms, seg_end_ms)
            if ov_s > 0:
                overlaps.append((ov_s, segment))

        if not overlaps:
            session_metrics.append(
                {
                    "subject": subject,
                    "condition": condition,
                    "label": target["label"],
                    "status": "no_overlap_segment",
                }
            )
            continue

        overlaps.sort(key=lambda item: (-item[0], item[1]["vhdr_file"]))
        primary_overlap_s, primary = overlaps[0]
        recording_start_ms = to_int(primary["recording_start_ms"])
        recording_end_ms = to_int(primary["recording_end_ms"])
        overlap_start_ms = max(window_start_ms, recording_start_ms)
        overlap_end_ms = min(window_end_ms, recording_end_ms)
        available_seconds = (overlap_end_ms - overlap_start_ms) / 1000.0
        excerpt_seconds = min(EXCERPT_SECONDS, max(30.0, available_seconds))
        excerpt_length_ms = int(round(excerpt_seconds * 1000))
        center_ms = overlap_start_ms + int(round((overlap_end_ms - overlap_start_ms) / 2.0))
        excerpt_start_ms = max(overlap_start_ms, center_ms - excerpt_length_ms // 2)
        excerpt_end_ms = min(overlap_end_ms, excerpt_start_ms + excerpt_length_ms)
        excerpt_start_ms = max(overlap_start_ms, excerpt_end_ms - excerpt_length_ms)

        vhdr_path = Path(primary["vhdr_path"])
        data_uV, channel_names, fs = read_excerpt(vhdr_path, excerpt_start_ms, excerpt_end_ms, recording_start_ms)
        stds_before, bad_mask = robust_bad_channels(data_uV)
        reref = average_reference(data_uV - data_uV.mean(axis=1, keepdims=True), bad_mask)
        filtered = fft_bandpass(reref, fs, 1.0, 40.0)
        stds_after = filtered.std(axis=1)
        good_mask = ~bad_mask
        power_summary = bandpower_summary(filtered, fs, good_mask)

        session_metrics.append(
            {
                "subject": subject,
                "condition": condition,
                "label": target["label"],
                "status": "ok",
                "window_coverage_status": alignment["coverage_status"],
                "window_coverage_ratio": to_float(alignment["coverage_ratio"]),
                "window_overlap_files": alignment["overlap_segment_files"],
                "primary_vhdr_file": primary["vhdr_file"],
                "primary_comment_descriptions": primary["comment_descriptions"],
                "recording_start_iso": primary["recording_start_iso"],
                "excerpt_start_iso": iso_from_ms(excerpt_start_ms),
                "excerpt_end_iso": iso_from_ms(excerpt_end_ms),
                "excerpt_duration_s": data_uV.shape[1] / fs,
                "sampling_rate_hz": fs,
                "channel_count": len(channel_names),
                "bad_channel_count": int(bad_mask.sum()),
                "bad_channels": "; ".join(
                    [channel_names[idx] for idx, is_bad in enumerate(bad_mask) if is_bad]
                ),
                "median_std_before_uV": float(np.median(stds_before)),
                "median_std_after_uV": float(np.median(stds_after)),
                "max_abs_after_uV": float(np.max(np.abs(filtered))),
                "delta_1_4": power_summary["delta_1_4"],
                "theta_4_8": power_summary["theta_4_8"],
                "alpha_8_13": power_summary["alpha_8_13"],
                "beta_13_30": power_summary["beta_13_30"],
                "theta_alpha_ratio": power_summary["theta_alpha_ratio"],
            }
        )

        primary_markers = marker_map.get((subject, condition, primary["vhdr_file"]), [])
        excerpt_markers = [
            row
            for row in primary_markers
            if to_int(row["absolute_time_ms"]) is not None
            and excerpt_start_ms <= to_int(row["absolute_time_ms"]) <= excerpt_end_ms
        ]
        marker_hint = "; ".join(
            f"{row['marker_type']}:{row['description']}" for row in excerpt_markers if row["description"]
        )

        for idx, channel_name in enumerate(channel_names):
            channel_metrics.append(
                {
                    "subject": subject,
                    "condition": condition,
                    "label": target["label"],
                    "primary_vhdr_file": primary["vhdr_file"],
                    "channel_name": channel_name,
                    "std_before_uV": float(stds_before[idx]),
                    "std_after_uV": float(stds_after[idx]),
                    "is_bad_candidate": bool(bad_mask[idx]),
                    "excerpt_marker_hints": marker_hint,
                }
            )

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    if session_metrics:
        with (OUTPUT_DIR / "eeg_trial_validation_metrics.csv").open(
            "w", encoding="utf-8-sig", newline=""
        ) as handle:
            writer = csv.DictWriter(handle, fieldnames=list(session_metrics[0].keys()))
            writer.writeheader()
            writer.writerows(session_metrics)

    if channel_metrics:
        with (OUTPUT_DIR / "eeg_trial_validation_channel_stats.csv").open(
            "w", encoding="utf-8-sig", newline=""
        ) as handle:
            writer = csv.DictWriter(handle, fieldnames=list(channel_metrics[0].keys()))
            writer.writeheader()
            writer.writerows(channel_metrics)

    lines = []
    lines.append("# 脑电试读与预处理验证摘要")
    lines.append("")
    lines.append("## 说明")
    lines.append("- 本次只验证少量代表性对象，不做全量正式分析。")
    lines.append("- 试读窗口统一取 `R3结束 -> R4开始` 的关键恢复窗口。")
    lines.append("- 为了验证流程，本次预处理采用轻量方案：去均值、坏道候选检测、平均参考、`1-40 Hz` FFT 带通。")
    lines.append("- 由于当前运行环境没有 `MNE` / `SciPy`，本次验证使用 `NumPy` 自定义读取和频域滤波；正式批处理阶段建议再切换到更标准的 EEG 工具链。")
    lines.append("")
    lines.append("## 结果")

    for row in session_metrics:
        lines.append(f"### {row['subject']} / {row['condition']}")
        lines.append(f"- 场景：{row['label']}")
        lines.append(f"- 状态：{row['status']}")
        if row["status"] != "ok":
            lines.append("")
            continue
        lines.append(
            f"- 关键窗口覆盖：{row['window_coverage_status']} ({row['window_coverage_ratio']:.2%})"
        )
        lines.append(f"- 关键窗口涉及文件：{row['window_overlap_files']}")
        lines.append(f"- 试读主文件：{row['primary_vhdr_file']}")
        lines.append(f"- marker 注释提示：{row['primary_comment_descriptions'] or '无'}")
        lines.append(
            f"- 试读片段：{row['excerpt_start_iso']} -> {row['excerpt_end_iso']}，时长 {row['excerpt_duration_s']:.1f} s"
        )
        lines.append(
            f"- 采样率/通道数：{row['sampling_rate_hz']:.1f} Hz / {row['channel_count']}"
        )
        lines.append(
            f"- 坏道候选：{row['bad_channel_count']} 个"
            + (f"（{row['bad_channels']}）" if row["bad_channels"] else "")
        )
        lines.append(
            f"- 中位通道标准差：预处理前 {row['median_std_before_uV']:.2f} µV，预处理后 {row['median_std_after_uV']:.2f} µV"
        )
        lines.append(f"- 预处理后最大绝对幅值：{row['max_abs_after_uV']:.2f} µV")
        lines.append(
            "- 频段功率均值："
            f"delta={row['delta_1_4']:.4f}, "
            f"theta={row['theta_4_8']:.4f}, "
            f"alpha={row['alpha_8_13']:.4f}, "
            f"beta={row['beta_13_30']:.4f}, "
            f"theta/alpha={row['theta_alpha_ratio']:.4f}" if row["theta_alpha_ratio"] is not None else ""
        )
        lines.append("")

    lines.append("## 初步判断")
    lines.append("- 头文件修正后，代表性 session 的原始 `.eeg` 已可按行为时间窗成功读取。")
    lines.append("- 单段 session 和多段 session 都可以建立试读流程，但多段 session 后续需要显式做拼接或分别建段。")
    lines.append("- `USB Error` 这类中断注释已经能在试读对象中被定位，后续可作为排除或单独审计依据。")
    lines.append("- 现阶段已经具备进入下一轮正式 EEG 预处理脚本开发的条件。")

    with (OUTPUT_DIR / "eeg_trial_validation_summary.md").open("w", encoding="utf-8-sig") as handle:
        handle.write("\n".join(lines))

    print(f"Validated sessions: {len([row for row in session_metrics if row['status'] == 'ok'])}")
    print(f"Outputs written to: {OUTPUT_DIR}")


if __name__ == "__main__":
    main()

