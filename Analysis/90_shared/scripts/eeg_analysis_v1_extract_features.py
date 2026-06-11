import argparse
import csv
import math
import tomllib
from collections import defaultdict
from pathlib import Path

import numpy as np


CONFIG_PATH = Path(r"D:\27004\Fatigue_Experiment_Data\Analysis\90_shared\eeg_analysis_v1_config.toml")


def read_csv_rows(path: Path):
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def write_csv(path: Path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    if not rows:
        return
    with path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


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


def load_config(config_path: Path):
    text = config_path.read_text(encoding="utf-8-sig")
    return tomllib.loads(text)


def parse_vhdr(vhdr_path: Path):
    info = {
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
            info["channels"].append(
                {
                    "name": name,
                    "resolution": resolution if resolution is not None else 1.0,
                }
            )
            continue
        if "=" not in line:
            continue
        key, value = line.split("=", 1)
        value = value.strip()
        if key == "BinaryFormat":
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


class EEGFileCache:
    def __init__(self):
        self._cache = {}

    def get(self, vhdr_path: Path):
        key = str(vhdr_path)
        if key not in self._cache:
            info = parse_vhdr(vhdr_path)
            eeg_path = vhdr_path.with_suffix(".eeg")
            dtype = binary_dtype(info["binary_format"])
            n_channels = info["number_of_channels"]
            fs = 1_000_000.0 / info["sampling_interval_us"]
            bytes_per_value = np.dtype(dtype).itemsize
            total_values = eeg_path.stat().st_size // bytes_per_value
            n_samples = total_values // n_channels
            mm = np.memmap(eeg_path, dtype=dtype, mode="r", shape=(n_samples, n_channels))
            info["eeg_path"] = eeg_path
            info["fs"] = fs
            info["memmap"] = mm
            info["n_samples"] = n_samples
            self._cache[key] = info
        return self._cache[key]


def read_epoch_uV(cache: EEGFileCache, vhdr_path: Path, epoch_start_ms: int, epoch_end_ms: int, recording_start_ms: int):
    info = cache.get(vhdr_path)
    fs = info["fs"]
    start_idx = max(0, int(round((epoch_start_ms - recording_start_ms) * fs / 1000.0)))
    end_idx = min(info["n_samples"], int(round((epoch_end_ms - recording_start_ms) * fs / 1000.0)))
    data = np.asarray(info["memmap"][start_idx:end_idx, :], dtype=np.float32).T
    resolutions = np.array([item["resolution"] for item in info["channels"]], dtype=np.float32)
    channel_names = [item["name"] for item in info["channels"]]
    return data * resolutions[:, None], channel_names, fs


def robust_bad_channels(data_uV: np.ndarray, mad_multiplier: float, low_std_scale: float):
    demeaned = data_uV - data_uV.mean(axis=1, keepdims=True)
    stds = demeaned.std(axis=1)
    med = float(np.median(stds))
    mad = float(np.median(np.abs(stds - med)))
    if mad > 0:
        high_mask = stds > (med + mad_multiplier * mad)
    else:
        high_mask = stds > (med * 5.0 if med > 0 else np.inf)
    low_mask = stds < max(0.5, med * low_std_scale)
    nan_mask = ~np.isfinite(stds)
    return stds, high_mask | low_mask | nan_mask


def average_reference(data_uV: np.ndarray, bad_mask: np.ndarray):
    reref = data_uV.copy()
    good_mask = ~bad_mask
    if np.any(good_mask):
        reref = reref - reref[good_mask].mean(axis=0, keepdims=True)
    return reref


def fft_bandpass(data_uV: np.ndarray, fs: float, low_hz: float, high_hz: float):
    n_samples = data_uV.shape[1]
    freqs = np.fft.rfftfreq(n_samples, d=1.0 / fs)
    fft_data = np.fft.rfft(data_uV, axis=1)
    mask = (freqs >= low_hz) & (freqs <= high_hz)
    fft_data *= mask[None, :]
    filtered = np.fft.irfft(fft_data, n=n_samples, axis=1)
    return filtered.astype(np.float32)


def relative_band_powers(signal_uV: np.ndarray, fs: float, bands: dict, denominator_band: tuple):
    n_samples = signal_uV.shape[0]
    freqs = np.fft.rfftfreq(n_samples, d=1.0 / fs)
    fft_data = np.fft.rfft(signal_uV)
    psd = (np.abs(fft_data) ** 2) / (fs * n_samples)
    denom_mask = (freqs >= denominator_band[0]) & (freqs < denominator_band[1])
    denom = float(psd[denom_mask].sum()) if np.any(denom_mask) else 0.0
    results = {}
    for name, bounds in bands.items():
        low, high = bounds
        mask = (freqs >= low) & (freqs < high)
        power = float(psd[mask].sum()) if np.any(mask) else 0.0
        results[name] = power / denom if denom > 0 else math.nan
    return results


def simple_downsample(signal_uV: np.ndarray, fs: float, target_fs: float):
    if target_fs >= fs:
        return signal_uV, fs
    step = max(1, int(round(fs / target_fs)))
    return signal_uV[::step], fs / step


def sample_entropy_naive(signal_uV: np.ndarray, m: int, r_scale: float):
    x = np.asarray(signal_uV, dtype=np.float64)
    if x.ndim != 1:
        raise ValueError("sample_entropy_naive expects 1D input")
    n = x.size
    if n < m + 2:
        return math.nan
    sd = np.std(x)
    if not np.isfinite(sd) or sd == 0:
        return math.nan
    r = r_scale * sd

    def _phi(order):
        count = 0
        total = 0
        for i in range(n - order):
            template = x[i : i + order]
            for j in range(i + 1, n - order + 1):
                if np.max(np.abs(template - x[j : j + order])) <= r:
                    count += 1
                total += 1
        return count, total

    count_m, _ = _phi(m)
    count_m1, _ = _phi(m + 1)
    if count_m == 0 or count_m1 == 0:
        return math.nan
    return -math.log(count_m1 / count_m)


def build_roi_index_map(channel_names, roi_config):
    indices = {}
    name_to_idx = {name: idx for idx, name in enumerate(channel_names)}
    for roi_name, members in roi_config.items():
        indices[roi_name] = [name_to_idx[name] for name in members if name in name_to_idx]
    return indices


def choose_session_rows(session_plan_rows, statuses, limit_sessions):
    rows = [row for row in session_plan_rows if row["session_status"] in statuses]
    rows.sort(key=lambda row: (row["subject"], row["condition"]))
    if limit_sessions is not None:
        rows = rows[:limit_sessions]
    return rows


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--skip-entropy", action="store_true")
    parser.add_argument("--limit-sessions", type=int, default=None)
    parser.add_argument("--limit-epochs", type=int, default=None)
    parser.add_argument(
        "--statuses",
        nargs="+",
        default=["ready_main", "ready_sensitivity"],
        choices=["ready_main", "ready_sensitivity"],
    )
    args = parser.parse_args()

    config = load_config(CONFIG_PATH)
    output_dir = Path(config["output_dir"])
    session_plan_path = output_dir / "eeg_v1_session_plan.csv"
    epoch_plan_path = output_dir / "eeg_v1_epoch_plan.csv"

    session_plan_rows = read_csv_rows(session_plan_path)
    epoch_plan_rows = read_csv_rows(epoch_plan_path)
    selected_sessions = choose_session_rows(session_plan_rows, args.statuses, args.limit_sessions)
    selected_keys = {(row["subject"], row["condition"]) for row in selected_sessions}
    selected_epochs = [
        row for row in epoch_plan_rows if (row["subject"], row["condition"]) in selected_keys
    ]
    if args.limit_epochs is not None:
        selected_epochs = selected_epochs[: args.limit_epochs]

    if args.dry_run:
        print(f"Selected sessions: {len(selected_sessions)}")
        print(f"Selected epochs: {len(selected_epochs)}")
        print(f"Entropy enabled: {not args.skip_entropy}")
        return

    inventory_rows = read_csv_rows(Path(config["inventory_csv"]))
    inventory_map = {
        (row["subject"], row["condition"], row["vhdr_file"]): row for row in inventory_rows
    }
    cache = EEGFileCache()

    epoch_feature_rows = []
    session_feature_buckets = defaultdict(list)

    for epoch in selected_epochs:
        inv = inventory_map[(epoch["subject"], epoch["condition"], epoch["vhdr_file"])]
        recording_start_ms = to_int(inv["recording_start_ms"])
        vhdr_path = Path(epoch["vhdr_path"])
        raw_uV, channel_names, fs = read_epoch_uV(
            cache,
            vhdr_path,
            to_int(epoch["epoch_start_ms"]),
            to_int(epoch["epoch_end_ms"]),
            recording_start_ms,
        )
        roi_index_map = build_roi_index_map(channel_names, config["roi"])

        stds, bad_mask = robust_bad_channels(
            raw_uV,
            config["artifact"]["bad_channel_std_mad_multiplier"],
            config["artifact"]["bad_channel_low_std_scale"],
        )
        reref = average_reference(raw_uV - raw_uV.mean(axis=1, keepdims=True), bad_mask)

        base_feature_row = {
            "subject": epoch["subject"],
            "condition": epoch["condition"],
            "window_name": epoch["window_name"],
            "epoch_index": epoch["epoch_index"],
            "vhdr_file": epoch["vhdr_file"],
            "epoch_start_iso": epoch["epoch_start_iso"],
            "epoch_end_iso": epoch["epoch_end_iso"],
            "bad_channel_count": int(bad_mask.sum()),
            "bad_channels": "; ".join(
                channel_names[idx] for idx, is_bad in enumerate(bad_mask) if is_bad
            ),
            "artifact_status": "pending",
        }

        profile_data = {}
        reject_epoch = False
        reject_reason = []
        for profile_name, profile_cfg in config["filter_profiles"].items():
            filtered = fft_bandpass(
                reref,
                fs,
                profile_cfg["low_hz"],
                profile_cfg["high_hz"],
            )
            good_mask = ~bad_mask
            if np.any(good_mask):
                median_std = float(np.median(filtered[good_mask].std(axis=1)))
                channel_ptp = np.ptp(filtered[good_mask], axis=1)
                p95_ptp = float(np.percentile(channel_ptp, 95))
            else:
                median_std = math.nan
                p95_ptp = math.nan
                reject_epoch = True
                reject_reason.append("no_good_channels")

            if int(bad_mask.sum()) > int(config["artifact"]["max_bad_channels_per_epoch"]):
                reject_epoch = True
                reject_reason.append("too_many_bad_channels")
            if np.isfinite(median_std) and median_std > float(config["artifact"]["epoch_std_uV"]):
                reject_epoch = True
                reject_reason.append(f"{profile_name}_std")
            if np.isfinite(p95_ptp) and p95_ptp > float(config["artifact"]["epoch_peak_to_peak_uV"]):
                reject_epoch = True
                reject_reason.append(f"{profile_name}_ptp")

            profile_data[profile_name] = {
                "filtered": filtered,
                "median_std": median_std,
                "p95_ptp": p95_ptp,
            }

        if reject_epoch:
            epoch_feature_rows.append(
                {
                    **base_feature_row,
                    "artifact_status": "rejected",
                    "artifact_reason": "; ".join(sorted(set(reject_reason))),
                    "filter_profile": "",
                    "roi_name": "",
                    "feature_name": "",
                    "feature_value": "",
                }
            )
            continue

        for profile_name, profile_cfg in config["filter_profiles"].items():
            filtered = profile_data[profile_name]["filtered"]
            denominator_band = tuple(config["power"]["denominator_band_hz"])
            for roi_name, roi_indices in roi_index_map.items():
                roi_good = [idx for idx in roi_indices if not bad_mask[idx]]
                if not roi_good:
                    continue
                roi_signal = filtered[roi_good].mean(axis=0)
                powers = relative_band_powers(
                    roi_signal,
                    fs,
                    config["power"]["bands"],
                    denominator_band,
                )
                feature_values = dict(powers)
                for left, right in config["power"]["ratios"]:
                    left_val = feature_values.get(left, math.nan)
                    right_val = feature_values.get(right, math.nan)
                    ratio_name = f"{left}_over_{right}"
                    feature_values[ratio_name] = left_val / right_val if right_val and np.isfinite(right_val) else math.nan

                if not args.skip_entropy and profile_name == "main":
                    entropy_signal, entropy_fs = simple_downsample(
                        roi_signal,
                        fs,
                        float(config["entropy"]["resample_hz"]),
                    )
                    feature_values[config["entropy"]["mode"]] = sample_entropy_naive(
                        entropy_signal,
                        int(config["entropy"]["embedding_dimension"]),
                        float(config["entropy"]["tolerance_scale"]),
                    )

                for feature_name, feature_value in feature_values.items():
                    row = {
                        **base_feature_row,
                        "artifact_status": "clean",
                        "artifact_reason": "",
                        "filter_profile": profile_name,
                        "roi_name": roi_name,
                        "feature_name": feature_name,
                        "feature_value": feature_value,
                    }
                    epoch_feature_rows.append(row)
                    session_feature_buckets[
                        (
                            epoch["subject"],
                            epoch["condition"],
                            epoch["window_name"],
                            profile_name,
                            roi_name,
                            feature_name,
                        )
                    ].append(feature_value)

        epoch_feature_rows.append(
            {
                **base_feature_row,
                "artifact_status": "clean",
                "artifact_reason": "",
                "filter_profile": "",
                "roi_name": "",
                "feature_name": "",
                "feature_value": "",
            }
        )

    session_feature_rows = []
    for key, values in sorted(session_feature_buckets.items()):
        subject, condition, window_name, profile_name, roi_name, feature_name = key
        clean_values = [value for value in values if value is not None and np.isfinite(value)]
        session_feature_rows.append(
            {
                "subject": subject,
                "condition": condition,
                "window_name": window_name,
                "filter_profile": profile_name,
                "roi_name": roi_name,
                "feature_name": feature_name,
                "clean_epoch_count": len(clean_values),
                "feature_mean": float(np.mean(clean_values)) if clean_values else math.nan,
                "feature_std": float(np.std(clean_values)) if clean_values else math.nan,
            }
        )

    out_dir = output_dir / "features_v1"
    write_csv(out_dir / "eeg_v1_epoch_features.csv", epoch_feature_rows)
    write_csv(out_dir / "eeg_v1_session_features.csv", session_feature_rows)

    lines = []
    lines.append("# EEG V1 Feature Extraction Summary")
    lines.append("")
    lines.append(f"- Sessions selected: {len(selected_sessions)}")
    lines.append(f"- Epochs processed: {len(selected_epochs)}")
    lines.append(f"- Entropy enabled: {not args.skip_entropy}")
    lines.append(f"- Epoch feature rows: {len(epoch_feature_rows)}")
    lines.append(f"- Session feature rows: {len(session_feature_rows)}")
    with (out_dir / "eeg_v1_feature_extraction_summary.md").open("w", encoding="utf-8-sig") as handle:
        handle.write("\n".join(lines))

    print(f"Sessions processed: {len(selected_sessions)}")
    print(f"Epochs processed: {len(selected_epochs)}")
    print(f"Epoch feature rows written: {len(epoch_feature_rows)}")
    print(f"Session feature rows written: {len(session_feature_rows)}")
    print(f"Outputs written to: {out_dir}")


if __name__ == "__main__":
    main()

