import csv
import math
import tomllib
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path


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


def iso_from_ms(value):
    if value is None:
        return ""
    from datetime import datetime

    return datetime.fromtimestamp(value / 1000.0).isoformat(sep=" ")


def overlap_ms(start_a, end_a, start_b, end_b):
    left = max(start_a, start_b)
    right = min(end_a, end_b)
    if right <= left:
        return None
    return left, right


@dataclass
class SegmentWindow:
    subject: str
    condition: str
    vhdr_file: str
    vhdr_path: str
    segment_start_ms: int
    segment_end_ms: int
    overlap_start_ms: int
    overlap_end_ms: int
    overlap_duration_s: float
    comment_descriptions: str


def load_config(config_path: Path):
    with config_path.open("rb") as handle:
        return tomllib.load(handle)


def build_inventory_map(inventory_rows):
    inventory_map = {}
    for row in inventory_rows:
        inventory_map[(row["subject"], row["condition"], row["vhdr_file"])] = row
    return inventory_map


def collect_key_windows(config, alignment_rows, inventory_map):
    key_name = config["window"]["name"]
    rows = []
    for row in alignment_rows:
        if row["window_name"] != key_name:
            continue
        subject = row["subject"]
        condition = row["condition"]
        window_start_ms = to_int(row["window_start_ms"])
        window_end_ms = to_int(row["window_end_ms"])
        overlap_files = [item.strip() for item in row["overlap_segment_files"].split(";") if item.strip()]

        segment_windows = []
        for vhdr_file in overlap_files:
            segment = inventory_map.get((subject, condition, vhdr_file))
            if not segment:
                continue
            segment_start_ms = to_int(segment["recording_start_ms"])
            segment_end_ms = to_int(segment["recording_end_ms"])
            if segment_start_ms is None or segment_end_ms is None:
                continue
            overlap = overlap_ms(window_start_ms, window_end_ms, segment_start_ms, segment_end_ms)
            if not overlap:
                continue
            overlap_start_ms, overlap_end_ms = overlap
            segment_windows.append(
                SegmentWindow(
                    subject=subject,
                    condition=condition,
                    vhdr_file=vhdr_file,
                    vhdr_path=segment["vhdr_path"],
                    segment_start_ms=segment_start_ms,
                    segment_end_ms=segment_end_ms,
                    overlap_start_ms=overlap_start_ms,
                    overlap_end_ms=overlap_end_ms,
                    overlap_duration_s=(overlap_end_ms - overlap_start_ms) / 1000.0,
                    comment_descriptions=segment["comment_descriptions"],
                )
            )

        rows.append(
            {
                "subject": subject,
                "condition": condition,
                "window_name": key_name,
                "window_start_ms": window_start_ms,
                "window_end_ms": window_end_ms,
                "window_duration_s": to_float(row["window_duration_s"]),
                "coverage_ratio": to_float(row["coverage_ratio"]),
                "coverage_status": row["coverage_status"],
                "segment_windows": sorted(
                    segment_windows,
                    key=lambda item: (item.overlap_start_ms, item.vhdr_file),
                ),
            }
        )
    return rows


def build_epoch_plan(key_windows, config):
    epoch_length_s = config["epoch"]["length_seconds"]
    min_epochs_required = config["epoch"]["min_epochs_required"]
    min_coverage_main = config["window"]["min_coverage_ratio_main"]
    min_coverage_sensitivity = config["window"]["min_coverage_ratio_sensitivity"]
    epoch_length_ms = int(round(epoch_length_s * 1000))

    session_rows = []
    epoch_rows = []

    for session in key_windows:
        candidate_epochs = []
        for segment in session["segment_windows"]:
            cursor = segment.overlap_start_ms
            while cursor + epoch_length_ms <= segment.overlap_end_ms:
                epoch_index = len(candidate_epochs) + 1
                candidate_epochs.append(
                    {
                        "subject": session["subject"],
                        "condition": session["condition"],
                        "window_name": session["window_name"],
                        "epoch_index": epoch_index,
                        "vhdr_file": segment.vhdr_file,
                        "vhdr_path": segment.vhdr_path,
                        "epoch_start_ms": cursor,
                        "epoch_end_ms": cursor + epoch_length_ms,
                        "epoch_start_iso": iso_from_ms(cursor),
                        "epoch_end_iso": iso_from_ms(cursor + epoch_length_ms),
                        "epoch_duration_s": epoch_length_s,
                        "comment_descriptions": segment.comment_descriptions,
                        "roi_feature_status": "todo",
                        "entropy_status": "todo",
                        "artifact_status": "pending",
                    }
                )
                cursor += epoch_length_ms

        coverage_ratio = session["coverage_ratio"]
        if coverage_ratio is None:
            inclusion_tier = "missing"
        elif coverage_ratio >= min_coverage_main:
            inclusion_tier = "main"
        elif coverage_ratio >= min_coverage_sensitivity:
            inclusion_tier = "sensitivity"
        else:
            inclusion_tier = "exclude"

        candidate_epoch_count = len(candidate_epochs)
        if candidate_epoch_count >= min_epochs_required and inclusion_tier == "main":
            session_status = "ready_main"
        elif candidate_epoch_count >= min_epochs_required and inclusion_tier == "sensitivity":
            session_status = "ready_sensitivity"
        elif candidate_epoch_count < min_epochs_required:
            session_status = "too_few_epochs"
        else:
            session_status = "low_coverage"

        session_rows.append(
            {
                "subject": session["subject"],
                "condition": session["condition"],
                "window_name": session["window_name"],
                "window_start_iso": iso_from_ms(session["window_start_ms"]),
                "window_end_iso": iso_from_ms(session["window_end_ms"]),
                "window_duration_s": session["window_duration_s"],
                "coverage_ratio": coverage_ratio,
                "coverage_status": session["coverage_status"],
                "segment_count": len(session["segment_windows"]),
                "candidate_epoch_count": candidate_epoch_count,
                "min_epochs_required": min_epochs_required,
                "inclusion_tier": inclusion_tier,
                "session_status": session_status,
                "overlap_files": "; ".join(item.vhdr_file for item in session["segment_windows"]),
            }
        )
        epoch_rows.extend(candidate_epochs)

    return session_rows, epoch_rows


def build_feature_long_table_template(epoch_rows, config):
    rows = []
    filter_names = sorted(config["filter_profiles"].keys())
    band_names = sorted(config["power"]["bands"].keys())
    ratio_names = [f"{left}_over_{right}" for left, right in config["power"]["ratios"]]
    roi_names = sorted(config["roi"].keys())
    feature_names = band_names + ratio_names + [config["entropy"]["mode"]]

    for epoch in epoch_rows:
        for filter_name in filter_names:
            for roi_name in roi_names:
                for feature_name in feature_names:
                    rows.append(
                        {
                            "subject": epoch["subject"],
                            "condition": epoch["condition"],
                            "window_name": epoch["window_name"],
                            "epoch_index": epoch["epoch_index"],
                            "filter_profile": filter_name,
                            "roi_name": roi_name,
                            "feature_name": feature_name,
                            "feature_value": "",
                            "feature_status": "todo",
                        }
                    )
    return rows


def write_markdown_summary(config, session_rows, epoch_rows, output_path: Path):
    output_path.parent.mkdir(parents=True, exist_ok=True)
    filter_main = config["filter_profiles"]["main"]
    filter_sensitivity = config["filter_profiles"]["sensitivity"]
    roi_names = ", ".join(sorted(config["roi"].keys()))
    lines = []
    lines.append("# EEG V1 Skeleton Summary")
    lines.append("")
    lines.append("## Fixed Decisions")
    lines.append(f"- Key window: `{config['window']['name']}`")
    lines.append(
        f"- Epoching: `{config['epoch']['length_seconds']} s` non-overlapping, minimum `{config['epoch']['min_epochs_required']}` clean epochs"
    )
    lines.append(
        f"- Main filter: `{filter_main['low_hz']}-{filter_main['high_hz']} Hz`; sensitivity filter: `{filter_sensitivity['low_hz']}-{filter_sensitivity['high_hz']} Hz`"
    )
    lines.append(f"- ROIs: `{roi_names}`")
    lines.append(
        "- Features: relative theta/alpha/beta power, theta/alpha, theta/beta, ROI-level sample entropy"
    )
    lines.append("")

    status_counter = defaultdict(int)
    for row in session_rows:
        status_counter[row["session_status"]] += 1

    lines.append("## Session Status Counts")
    for status in sorted(status_counter):
        lines.append(f"- {status}: {status_counter[status]}")
    lines.append("")

    lines.append("## Candidate Sessions")
    for row in sorted(session_rows, key=lambda item: (item["subject"], item["condition"])):
        coverage_text = f"{row['coverage_ratio']:.2%}" if row["coverage_ratio"] is not None else "NA"
        lines.append(
            f"- {row['subject']} / {row['condition']}: {row['session_status']}, "
            f"coverage={coverage_text}, "
            f"epochs={row['candidate_epoch_count']}, files={row['overlap_files'] or 'none'}"
        )

    ready_rows = [
        row
        for row in session_rows
        if row["session_status"] in {"ready_main", "ready_sensitivity"}
    ]
    lines.append("")
    lines.append("## Next Build Step")
    lines.append("- Replace the `todo` feature extraction placeholders with actual FFT-based relative power and sample entropy computation.")
    lines.append("- Add epoch-level artifact rejection so session inclusion is based on clean epochs rather than candidate epochs.")
    lines.append("- Export a subject-condition level feature matrix after ROI aggregation.")
    lines.append(f"- Sessions already eligible for the next step: {len(ready_rows)}")

    output_path.write_text("\n".join(lines), encoding="utf-8-sig")


def main():
    config = load_config(CONFIG_PATH)
    output_dir = Path(config["output_dir"])
    inventory_rows = read_csv_rows(Path(config["inventory_csv"]))
    alignment_rows = read_csv_rows(Path(config["alignment_csv"]))

    inventory_map = build_inventory_map(inventory_rows)
    key_windows = collect_key_windows(config, alignment_rows, inventory_map)
    session_rows, epoch_rows = build_epoch_plan(key_windows, config)
    feature_template_rows = build_feature_long_table_template(epoch_rows, config)

    output_dir.mkdir(parents=True, exist_ok=True)
    write_csv(output_dir / "eeg_v1_session_plan.csv", session_rows)
    write_csv(output_dir / "eeg_v1_epoch_plan.csv", epoch_rows)
    write_csv(output_dir / "eeg_v1_feature_template.csv", feature_template_rows)
    write_markdown_summary(config, session_rows, epoch_rows, output_dir / "eeg_v1_summary.md")

    ready_count = sum(
        1
        for row in session_rows
        if row["session_status"] in {"ready_main", "ready_sensitivity"}
    )
    print(f"Session plans written: {len(session_rows)}")
    print(f"Epoch plans written: {len(epoch_rows)}")
    print(f"Feature template rows written: {len(feature_template_rows)}")
    print(f"Sessions ready for next step: {ready_count}")
    print(f"Outputs written to: {output_dir}")


if __name__ == "__main__":
    main()

