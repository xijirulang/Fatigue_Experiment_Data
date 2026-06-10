import csv
import json
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from pathlib import Path
from statistics import mean


ROOT = Path(r"D:\27004\Fatigue_Experiment_Data")
OUTPUT_DIR = ROOT / "Analysis" / "00_audit" / "data"
STAGE_LABELS = {
    1: "R1_baseline_behavior",
    2: "R2_post_fatigue1_behavior",
    3: "R3_post_fatigue2_behavior",
    4: "R4_post_intervention_behavior",
}


def iter_official_subject_dirs():
    for subject_dir in sorted(ROOT.iterdir(), key=lambda path: path.name):
        if not subject_dir.is_dir():
            continue
        name = subject_dir.name
        if not name.startswith("Subject_"):
            continue
        if name.startswith("Subject_00"):
            continue
        if "副本" in name:
            continue
        yield subject_dir


def infer_condition_from_folder(path: Path) -> str:
    folder = path.parent.name.lower()
    if folder.endswith("_s"):
        return "exercise"
    return "rest"


def infer_condition_from_behavior(path: Path) -> str:
    folder = path.parent.name.lower()
    if folder.endswith("_s"):
        return "exercise"
    return "rest"


def parse_start_stamp(raw: str):
    if not raw:
        return None
    raw = raw.strip()
    if len(raw) < 14:
        return None
    try:
        dt = datetime.strptime(raw[:14], "%Y%m%d%H%M%S")
    except ValueError:
        return None
    micro = 0
    frac = raw[14:]
    if frac.isdigit():
        micro = int((frac + "000000")[:6])
    return dt.replace(microsecond=micro)


def datetime_to_ms(dt):
    return int(dt.timestamp() * 1000) if dt else None


def load_behavior_sessions():
    grouped = defaultdict(list)
    for subject_dir in iter_official_subject_dirs():
        for folder_name in ("behavior", "behavior_s"):
            folder = subject_dir / folder_name
            if not folder.exists():
                continue
            for path in sorted(folder.glob("*.jsonl")):
                meta = None
                with path.open("r", encoding="utf-8") as handle:
                    for line in handle:
                        obj = json.loads(line)
                        if obj.get("info") == "meta":
                            meta = obj
                            break

                subject = path.parts[-3]
                condition = infer_condition_from_behavior(path)
                grouped[(subject, condition)].append(
                    {
                        "path": path,
                        "meta": meta or {},
                    }
                )

    rows = []
    for (subject, condition), items in grouped.items():
        items.sort(
            key=lambda item: (
                item["meta"].get("startTime", 0),
                item["path"].name,
            )
        )

        used_rounds = {
            item["meta"].get("round")
            for item in items
            if isinstance(item["meta"].get("round"), int)
        }
        missing_rounds = [round_num for round_num in range(1, len(items) + 1) if round_num not in used_rounds]
        missing_idx = 0

        for item in items:
            round_num = item["meta"].get("round")
            round_inferred = False
            if not isinstance(round_num, int):
                round_num = missing_rounds[missing_idx] if missing_idx < len(missing_rounds) else len(items)
                missing_idx += 1
                round_inferred = True

            rows.append(
                {
                    "subject": subject,
                    "condition": condition,
                    "file": item["path"].name,
                    "file_path": str(item["path"]),
                    "round": round_num,
                    "round_inferred": round_inferred,
                    "label": STAGE_LABELS.get(round_num, f"R{round_num}"),
                    "start_ms": item["meta"].get("startTime"),
                    "end_ms": item["meta"].get("endTime"),
                }
            )

    return sorted(rows, key=lambda row: (row["subject"], row["condition"], row["round"], row["file"]))


def behavior_windows_from_sessions(behavior_rows):
    grouped = defaultdict(dict)
    for row in behavior_rows:
        grouped[(row["subject"], row["condition"])][row["round"]] = row

    window_rows = []
    for (subject, condition), rounds in sorted(grouped.items()):
        for round_num, row in sorted(rounds.items()):
            if isinstance(row["start_ms"], int) and isinstance(row["end_ms"], int) and row["end_ms"] > row["start_ms"]:
                window_rows.append(
                    {
                        "subject": subject,
                        "condition": condition,
                        "window_type": "behavior_task",
                        "window_name": STAGE_LABELS.get(round_num, f"R{round_num}"),
                        "window_round": round_num,
                        "start_ms": row["start_ms"],
                        "end_ms": row["end_ms"],
                        "duration_s": (row["end_ms"] - row["start_ms"]) / 1000.0,
                    }
                )

        transitions = [
            (1, 2, "R1_end_to_R2_start_control_window"),
            (2, 3, "R2_end_to_R3_start_control_window"),
            (3, 4, "R3_end_to_R4_start_intervention_window"),
        ]
        for left_round, right_round, label in transitions:
            left = rounds.get(left_round)
            right = rounds.get(right_round)
            if not left or not right:
                continue
            if not isinstance(left["end_ms"], int) or not isinstance(right["start_ms"], int):
                continue
            if right["start_ms"] <= left["end_ms"]:
                continue
            window_rows.append(
                {
                    "subject": subject,
                    "condition": condition,
                    "window_type": "between_rounds",
                    "window_name": label,
                    "window_round": f"{left_round}_{right_round}",
                    "start_ms": left["end_ms"],
                    "end_ms": right["start_ms"],
                    "duration_s": (right["start_ms"] - left["end_ms"]) / 1000.0,
                }
            )

    return sorted(window_rows, key=lambda row: (row["subject"], row["condition"], row["start_ms"], row["window_name"]))


def parse_vhdr(vhdr_path: Path):
    info = {
        "data_file": None,
        "marker_file": None,
        "binary_format": None,
        "number_of_channels": None,
        "sampling_interval_us": None,
    }
    with vhdr_path.open("r", encoding="utf-8", errors="ignore") as handle:
        for raw_line in handle:
            line = raw_line.strip()
            if not line or line.startswith(";") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            if key == "DataFile":
                info["data_file"] = value
            elif key == "MarkerFile":
                info["marker_file"] = value
            elif key == "BinaryFormat":
                info["binary_format"] = value
            elif key == "NumberOfChannels":
                try:
                    info["number_of_channels"] = int(value)
                except ValueError:
                    info["number_of_channels"] = None
            elif key == "SamplingInterval":
                try:
                    info["sampling_interval_us"] = float(value)
                except ValueError:
                    info["sampling_interval_us"] = None
    return info


def resolve_companion_file(vhdr_path: Path, declared_name: str, suffix: str):
    candidates = []
    if declared_name:
        candidates.append(vhdr_path.parent / declared_name)
    candidates.append(vhdr_path.with_suffix(suffix))

    seen = set()
    for candidate in candidates:
        if candidate in seen:
            continue
        seen.add(candidate)
        if candidate.exists():
            return candidate
    return candidates[0] if candidates else None


def parse_marker_line(line: str):
    if "=" not in line or not line.startswith("Mk"):
        return None
    left, right = line.split("=", 1)
    try:
        marker_id = int(left[2:])
    except ValueError:
        return None

    parts = right.strip().split(",")
    if len(parts) < 5:
        return None

    def parse_int(value):
        value = value.strip()
        if not value:
            return None
        try:
            return int(value)
        except ValueError:
            return None

    return {
        "marker_id": marker_id,
        "marker_type": parts[0].strip(),
        "description": parts[1].strip(),
        "position": parse_int(parts[2]),
        "size": parse_int(parts[3]),
        "channel": parse_int(parts[4]),
        "timestamp_raw": parts[5].strip() if len(parts) > 5 else "",
    }


def binary_bytes_per_sample(binary_format: str):
    mapping = {
        "INT_16": 2,
        "UINT_16": 2,
        "IEEE_FLOAT_32": 4,
    }
    return mapping.get(binary_format or "", None)


def safe_divide(a, b):
    if a is None or b in (None, 0):
        return None
    return a / b


def overlap_seconds(start1, end1, start2, end2):
    left = max(start1, start2)
    right = min(end1, end2)
    if right <= left:
        return 0.0
    return (right - left) / 1000.0


def collect_eeg_inventory():
    inventory_rows = []
    marker_rows = []

    for subject_dir in iter_official_subject_dirs():
        for folder_name in ("physio", "physio_s"):
            folder_dir = subject_dir / folder_name
            if not folder_dir.exists():
                continue
            for vhdr_path in sorted(folder_dir.glob("*.vhdr")):
                subject = vhdr_path.parts[-3]
                condition = infer_condition_from_folder(vhdr_path)
                folder = vhdr_path.parent.name
                header = parse_vhdr(vhdr_path)

                eeg_path = resolve_companion_file(vhdr_path, header["data_file"], ".eeg")
                vmrk_path = resolve_companion_file(vhdr_path, header["marker_file"], ".vmrk")

                eeg_exists = bool(eeg_path and eeg_path.exists())
                vmrk_exists = bool(vmrk_path and vmrk_path.exists())
                eeg_size_bytes = eeg_path.stat().st_size if eeg_exists else None
                bytes_per_sample = binary_bytes_per_sample(header["binary_format"])
                data_points = None
                duration_s = None
                sampling_rate_hz = None

                if header["sampling_interval_us"]:
                    sampling_rate_hz = 1_000_000.0 / header["sampling_interval_us"]
                if eeg_size_bytes and header["number_of_channels"] and bytes_per_sample:
                    denom = header["number_of_channels"] * bytes_per_sample
                    if denom:
                        data_points = eeg_size_bytes / denom
                if data_points and sampling_rate_hz:
                    duration_s = data_points / sampling_rate_hz

                markers = []
                if vmrk_exists:
                    with vmrk_path.open("r", encoding="utf-8", errors="ignore") as handle:
                        for raw_line in handle:
                            parsed = parse_marker_line(raw_line.strip())
                            if parsed:
                                markers.append(parsed)

                recording_start_dt = None
                new_segment_count = 0
                for marker in markers:
                    if marker["marker_type"] == "New Segment":
                        new_segment_count += 1
                        if not recording_start_dt and marker["timestamp_raw"]:
                            recording_start_dt = parse_start_stamp(marker["timestamp_raw"])

                recording_start_ms = datetime_to_ms(recording_start_dt)
                recording_end_ms = None
                if recording_start_dt and duration_s is not None:
                    recording_end_ms = recording_start_ms + int(round(duration_s * 1000))

                marker_type_counter = Counter(marker["marker_type"] for marker in markers)
                comment_descriptions = [marker["description"] for marker in markers if marker["marker_type"] == "Comment" and marker["description"]]

                for marker in markers:
                    marker_abs_ms = None
                    if recording_start_ms is not None and marker["position"] is not None and sampling_rate_hz:
                        marker_abs_ms = recording_start_ms + int(round((marker["position"] - 1) / sampling_rate_hz * 1000))
                    marker_rows.append(
                        {
                            "subject": subject,
                            "condition": condition,
                            "vhdr_file": vhdr_path.name,
                            "vmrk_file": vmrk_path.name if vmrk_path else "",
                            "marker_id": marker["marker_id"],
                            "marker_type": marker["marker_type"],
                            "description": marker["description"],
                            "position_samples": marker["position"],
                            "channel": marker["channel"],
                            "timestamp_raw": marker["timestamp_raw"],
                            "absolute_time_iso": datetime.fromtimestamp(marker_abs_ms / 1000).isoformat(sep=" ") if marker_abs_ms else "",
                            "absolute_time_ms": marker_abs_ms,
                        }
                    )

                inventory_rows.append(
                    {
                        "subject": subject,
                        "condition": condition,
                        "folder": folder,
                        "vhdr_file": vhdr_path.name,
                        "vhdr_path": str(vhdr_path),
                        "vmrk_file": vmrk_path.name if vmrk_path else "",
                        "vmrk_exists": vmrk_exists,
                        "eeg_file": eeg_path.name if eeg_path else "",
                        "eeg_exists": eeg_exists,
                        "eeg_size_bytes": eeg_size_bytes,
                        "binary_format": header["binary_format"],
                        "bytes_per_sample": bytes_per_sample,
                        "number_of_channels": header["number_of_channels"],
                        "sampling_interval_us": header["sampling_interval_us"],
                        "sampling_rate_hz": sampling_rate_hz,
                        "estimated_points": data_points,
                        "estimated_duration_s": duration_s,
                        "recording_start_iso": recording_start_dt.isoformat(sep=" ") if recording_start_dt else "",
                        "recording_start_ms": recording_start_ms,
                        "recording_end_ms": recording_end_ms,
                        "new_segment_count": new_segment_count,
                        "marker_total_count": len(markers),
                        "marker_type_counts": "; ".join(f"{key}:{value}" for key, value in sorted(marker_type_counter.items())),
                        "comment_descriptions": "; ".join(comment_descriptions),
                    }
                )

    return inventory_rows, marker_rows


def build_alignment_rows(inventory_rows, behavior_windows):
    eeg_by_subject_condition = defaultdict(list)
    for row in inventory_rows:
        eeg_by_subject_condition[(row["subject"], row["condition"])].append(row)

    alignment_rows = []
    for window in behavior_windows:
        segments = eeg_by_subject_condition.get((window["subject"], window["condition"]), [])
        overlaps = []
        for segment in segments:
            start_ms = segment["recording_start_ms"]
            end_ms = segment["recording_end_ms"]
            if not isinstance(start_ms, int) or not isinstance(end_ms, int):
                continue
            overlap_s = overlap_seconds(window["start_ms"], window["end_ms"], start_ms, end_ms)
            if overlap_s > 0:
                overlaps.append((segment, overlap_s))

        coverage_s = sum(item[1] for item in overlaps)
        duration_s = window["duration_s"]
        coverage_ratio = safe_divide(coverage_s, duration_s)
        overlap_files = "; ".join(item[0]["vhdr_file"] for item in overlaps)
        comment_pool = []
        for segment, _ in overlaps:
            if segment["comment_descriptions"]:
                comment_pool.append(f"{segment['vhdr_file']}[{segment['comment_descriptions']}]")

        if coverage_ratio is None:
            status = "no_window_duration"
        elif coverage_ratio >= 0.95:
            status = "good"
        elif coverage_ratio >= 0.5:
            status = "partial"
        elif coverage_ratio > 0:
            status = "limited"
        else:
            status = "missing"

        alignment_rows.append(
            {
                "subject": window["subject"],
                "condition": window["condition"],
                "window_type": window["window_type"],
                "window_name": window["window_name"],
                "window_round": window["window_round"],
                "window_start_ms": window["start_ms"],
                "window_end_ms": window["end_ms"],
                "window_duration_s": duration_s,
                "overlap_segment_count": len(overlaps),
                "overlap_segment_files": overlap_files,
                "coverage_s": coverage_s,
                "coverage_ratio": coverage_ratio,
                "coverage_status": status,
                "overlap_comment_hints": " | ".join(comment_pool),
            }
        )

    return alignment_rows


def write_csv(path: Path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    if not rows:
        return
    with path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def fmt_seconds(value):
    if value is None:
        return "NA"
    if value >= 3600:
        return f"{value / 3600:.2f} h"
    if value >= 60:
        return f"{value / 60:.2f} min"
    return f"{value:.1f} s"


def summarize_subject_alignment(alignment_rows):
    grouped = defaultdict(list)
    for row in alignment_rows:
        grouped[(row["subject"], row["condition"])].append(row)
    return grouped


def write_markdown_summary(inventory_rows, behavior_rows, alignment_rows, output_path: Path):
    output_path.parent.mkdir(parents=True, exist_ok=True)
    subject_condition_groups = defaultdict(list)
    for row in inventory_rows:
        subject_condition_groups[(row["subject"], row["condition"])].append(row)

    behavior_groups = defaultdict(list)
    for row in behavior_rows:
        behavior_groups[(row["subject"], row["condition"])].append(row)

    alignment_groups = summarize_subject_alignment(alignment_rows)
    all_subject_keys = sorted(set(subject_condition_groups) | set(behavior_groups))

    lines = []
    lines.append("# 脑电初步整理摘要")
    lines.append("")
    lines.append("## 总体情况")
    marker_count = sum(row["marker_total_count"] for row in inventory_rows if isinstance(row["marker_total_count"], int))
    lines.append(f"- 脑电头文件数：{len(inventory_rows)}")
    lines.append(f"- marker 记录数：{marker_count}")
    lines.append(f"- 有行为锚点的 subject-condition 组合数：{len(behavior_groups)}")
    lines.append("")

    rest_segments = [row for row in inventory_rows if row["condition"] == "rest"]
    exercise_segments = [row for row in inventory_rows if row["condition"] == "exercise"]
    lines.append("## 条件分布")
    lines.append(f"- 静息脑电段数：{len(rest_segments)}")
    lines.append(f"- 运动脑电段数：{len(exercise_segments)}")
    lines.append("")

    lines.append("## 各被试与条件可用性")
    for key in all_subject_keys:
        subject, condition = key
        eeg_rows = sorted(subject_condition_groups.get(key, []), key=lambda row: (row["recording_start_ms"] or 0, row["vhdr_file"]))
        behavior = sorted(behavior_groups.get(key, []), key=lambda row: row["round"])
        alignments = sorted(alignment_groups.get(key, []), key=lambda row: row["window_start_ms"])

        lines.append(f"### {subject} / {condition}")
        lines.append(f"- 行为 session 数：{len(behavior)}")
        lines.append(f"- EEG 段数：{len(eeg_rows)}")

        if eeg_rows:
            sample_rates = sorted({round(row["sampling_rate_hz"], 2) for row in eeg_rows if row["sampling_rate_hz"]})
            channel_counts = sorted({row["number_of_channels"] for row in eeg_rows if row["number_of_channels"]})
            total_duration = sum(row["estimated_duration_s"] for row in eeg_rows if row["estimated_duration_s"] is not None)
            lines.append(f"- 采样率：{', '.join(str(item) for item in sample_rates) if sample_rates else '未知'}")
            lines.append(f"- 通道数：{', '.join(str(item) for item in channel_counts) if channel_counts else '未知'}")
            lines.append(f"- 估算总录制时长：{fmt_seconds(total_duration) if total_duration else '未知'}")

            comment_rows = [row for row in eeg_rows if row["comment_descriptions"]]
            if comment_rows:
                lines.append("- marker 注释提示：")
                for row in comment_rows:
                    lines.append(f"  - {row['vhdr_file']}: {row['comment_descriptions']}")

        if behavior:
            key_window = [
                row for row in alignments if row["window_name"] == "R3_end_to_R4_start_intervention_window"
            ]
            if key_window:
                row = key_window[0]
                ratio = row["coverage_ratio"]
                ratio_text = f"{ratio:.2%}" if isinstance(ratio, float) else "NA"
                lines.append(
                    f"- 关键恢复窗口 `R3结束->R4开始` 覆盖：{row['coverage_status']}，覆盖率 {ratio_text}，重叠段 {row['overlap_segment_files'] or '无'}"
                )
            else:
                lines.append("- 关键恢复窗口 `R3结束->R4开始`：无行为锚点或未生成")

            partial_or_missing = [
                row for row in alignments if row["coverage_status"] in {"missing", "limited", "partial"}
            ]
            if partial_or_missing:
                lines.append("- 需要重点核查的窗口：")
                for row in partial_or_missing:
                    ratio = row["coverage_ratio"]
                    ratio_text = f"{ratio:.2%}" if isinstance(ratio, float) else "NA"
                    lines.append(f"  - {row['window_name']}: {row['coverage_status']}，覆盖率 {ratio_text}")
        else:
            lines.append("- 暂无行为锚点，当前只能做文件级台账，不能做正式阶段对齐。")

        lines.append("")

    lines.append("## 下一步建议")
    lines.append("- 优先选取 `R3结束->R4开始` 覆盖状态为 `good` 或 `partial` 的被试进入下一轮 EEG 处理。")
    lines.append("- 在读取 `.eeg` 原始数据前，先根据本摘要挑选 2 到 3 个代表性被试做试读。")
    lines.append("- 对存在 `USB Error`、多段重录或关键窗口覆盖不足的被试，后续需要单独建审计说明。")

    with output_path.open("w", encoding="utf-8-sig") as handle:
        handle.write("\n".join(lines))


def main():
    behavior_rows = load_behavior_sessions()
    behavior_windows = behavior_windows_from_sessions(behavior_rows)
    inventory_rows, marker_rows = collect_eeg_inventory()
    alignment_rows = build_alignment_rows(inventory_rows, behavior_windows)

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    write_csv(OUTPUT_DIR / "eeg_file_inventory.csv", inventory_rows)
    write_csv(OUTPUT_DIR / "eeg_marker_summary.csv", marker_rows)
    write_csv(OUTPUT_DIR / "eeg_behavior_alignment.csv", alignment_rows)
    write_markdown_summary(
        inventory_rows,
        behavior_rows,
        alignment_rows,
        OUTPUT_DIR / "eeg_usable_windows.md",
    )

    print(f"EEG files inventoried: {len(inventory_rows)}")
    print(f"Marker rows exported: {len(marker_rows)}")
    print(f"Behavior windows aligned: {len(alignment_rows)}")
    print(f"Outputs written to: {OUTPUT_DIR}")


if __name__ == "__main__":
    main()

