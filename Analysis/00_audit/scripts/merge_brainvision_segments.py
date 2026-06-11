from __future__ import annotations

import argparse
import csv
import re
import shutil
import sys
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path


ROOT = Path(r"D:\27004\Fatigue_Experiment_Data")
SHARED_SCRIPTS = ROOT / "Analysis" / "90_shared" / "scripts"
DATA_DIR = ROOT / "Analysis" / "00_audit" / "data"
REPORT_DIR = ROOT / "Analysis" / "00_audit" / "reports"

MNE_IMPORTED = False
mne = None


@dataclass
class Marker:
    kind: str
    description: str
    position: int
    size: int
    channel: str
    date: str = ""

    @classmethod
    def from_payload(cls, payload: str) -> "Marker | None":
        parts = payload.split(",")
        if len(parts) < 5:
            return None
        try:
            position = int(float(parts[2]))
            size = int(float(parts[3]))
        except ValueError:
            return None
        date = parts[5].strip() if len(parts) > 5 else ""
        return cls(
            kind=parts[0].strip(),
            description=parts[1].strip(),
            position=position,
            size=size,
            channel=parts[4].strip(),
            date=date,
        )

    def shifted(self, offset: int) -> "Marker":
        return Marker(
            kind=self.kind,
            description=self.description,
            position=self.position + offset,
            size=self.size,
            channel=self.channel,
            date=self.date,
        )

    def to_payload(self) -> str:
        fields = [
            self.kind,
            self.description,
            str(self.position),
            str(self.size),
            self.channel or "0",
        ]
        if self.date:
            fields.append(self.date)
        return ",".join(fields)


@dataclass
class Segment:
    vhdr_path: Path
    data_file: str
    marker_file: str
    eeg_path: Path
    vmrk_path: Path
    binary_format: str
    data_orientation: str
    number_of_channels: int
    sampling_interval_us: float
    channel_lines: list[str]
    markers: list[Marker]
    n_samples: int
    start_date: str
    start_sort_key: tuple[int, str]
    mne_n_times: int | None = None
    mne_ok: bool = False
    mne_error: str = ""


def load_mne():
    global MNE_IMPORTED, mne
    if MNE_IMPORTED:
        return
    sys.path.insert(0, str(SHARED_SCRIPTS))
    from eeg_runtime_env import prepare_eeg_runtime_env

    prepare_eeg_runtime_env()
    import mne as imported_mne

    mne = imported_mne
    MNE_IMPORTED = True


def parse_brainvision_datetime(value: str) -> datetime | None:
    text = (value or "").strip()
    if not re.fullmatch(r"\d{14,20}", text):
        return None
    base = text[:14]
    frac = text[14:]
    try:
        dt = datetime.strptime(base, "%Y%m%d%H%M%S")
    except ValueError:
        return None
    micro = int((frac + "000000")[:6]) if frac else 0
    return dt.replace(microsecond=micro)


def format_date_sort_key(value: str) -> tuple[int, str]:
    dt = parse_brainvision_datetime(value)
    if dt is None:
        return (1, value)
    return (0, dt.isoformat())


def parse_vhdr(vhdr_path: Path) -> dict:
    info = {
        "data_file": "",
        "marker_file": "",
        "binary_format": "",
        "data_orientation": "",
        "number_of_channels": 0,
        "sampling_interval_us": 0.0,
        "channel_lines": [],
        "raw_lines": [],
    }
    in_channels = False
    for raw_line in vhdr_path.read_text(encoding="utf-8", errors="ignore").splitlines():
        info["raw_lines"].append(raw_line)
        line = raw_line.strip()
        if line == "[Channel Infos]":
            in_channels = True
            continue
        if line.startswith("[") and line != "[Channel Infos]":
            in_channels = False
        if in_channels and line.startswith("Ch") and "=" in line:
            info["channel_lines"].append(line)
        if not line or line.startswith(";") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        value = value.strip()
        if key == "DataFile":
            info["data_file"] = value
        elif key == "MarkerFile":
            info["marker_file"] = value
        elif key == "BinaryFormat":
            info["binary_format"] = value
        elif key == "DataOrientation":
            info["data_orientation"] = value
        elif key == "NumberOfChannels":
            info["number_of_channels"] = int(value)
        elif key == "SamplingInterval":
            info["sampling_interval_us"] = float(value)
    return info


def parse_vmrk(vmrk_path: Path) -> list[Marker]:
    markers: list[Marker] = []
    for raw_line in vmrk_path.read_text(encoding="utf-8", errors="ignore").splitlines():
        line = raw_line.strip()
        if not line.startswith("Mk") or "=" not in line:
            continue
        _, payload = line.split("=", 1)
        marker = Marker.from_payload(payload)
        if marker is not None:
            markers.append(marker)
    return markers


def bytes_per_sample(binary_format: str) -> int:
    mapping = {
        "IEEE_FLOAT_32": 4,
        "INT_16": 2,
        "UINT_16": 2,
    }
    if binary_format not in mapping:
        raise ValueError(f"Unsupported binary format: {binary_format}")
    return mapping[binary_format]


def resolve_companion(vhdr_path: Path, declared_name: str, suffix: str) -> Path:
    candidates = []
    if declared_name:
        candidates.append(vhdr_path.parent / declared_name)
    candidates.append(vhdr_path.with_suffix(suffix))
    for candidate in candidates:
        if candidate.exists():
            return candidate
    return candidates[0]


def build_segment(vhdr_path: Path) -> Segment:
    info = parse_vhdr(vhdr_path)
    eeg_path = resolve_companion(vhdr_path, info["data_file"], ".eeg")
    vmrk_path = resolve_companion(vhdr_path, info["marker_file"], ".vmrk")
    markers = parse_vmrk(vmrk_path) if vmrk_path.exists() else []
    new_segments = [marker for marker in markers if marker.kind == "New Segment"]
    start_date = new_segments[0].date if new_segments else ""
    bps = bytes_per_sample(info["binary_format"])
    n_samples = eeg_path.stat().st_size // (bps * info["number_of_channels"])
    return Segment(
        vhdr_path=vhdr_path,
        data_file=info["data_file"],
        marker_file=info["marker_file"],
        eeg_path=eeg_path,
        vmrk_path=vmrk_path,
        binary_format=info["binary_format"],
        data_orientation=info["data_orientation"],
        number_of_channels=info["number_of_channels"],
        sampling_interval_us=info["sampling_interval_us"],
        channel_lines=info["channel_lines"],
        markers=markers,
        n_samples=n_samples,
        start_date=start_date,
        start_sort_key=format_date_sort_key(start_date),
    )


def iter_subject_dirs(root: Path):
    for path in sorted(root.iterdir(), key=lambda item: item.name):
        if not path.is_dir():
            continue
        name = path.name
        if not name.startswith("Subject_"):
            continue
        if name.startswith("Subject_0#") or "副本" in name:
            continue
        yield path


def candidate_folders(root: Path, folders: list[str], exclude_subjects: set[str]):
    for subject_dir in iter_subject_dirs(root):
        if subject_dir.name in exclude_subjects:
            continue
        for folder_name in folders:
            folder = subject_dir / folder_name
            if folder.exists() and folder.is_dir():
                yield folder


def validate_segments(segments: list[Segment]) -> list[str]:
    errors = []
    first = segments[0]
    for segment in segments[1:]:
        if segment.binary_format != first.binary_format:
            errors.append(f"{segment.vhdr_path.name}: binary format differs")
        if segment.data_orientation != first.data_orientation:
            errors.append(f"{segment.vhdr_path.name}: data orientation differs")
        if segment.number_of_channels != first.number_of_channels:
            errors.append(f"{segment.vhdr_path.name}: channel count differs")
        if segment.sampling_interval_us != first.sampling_interval_us:
            errors.append(f"{segment.vhdr_path.name}: sampling interval differs")
        if segment.channel_lines != first.channel_lines:
            errors.append(f"{segment.vhdr_path.name}: channel definitions differ")
    return errors


def mne_check_segments(segments: list[Segment]):
    load_mne()
    raws = []
    for segment in segments:
        try:
            raw = mne.io.read_raw_brainvision(segment.vhdr_path, preload=False, verbose="ERROR")
            segment.mne_n_times = int(raw.n_times)
            segment.mne_ok = segment.mne_n_times == segment.n_samples
            if not segment.mne_ok:
                segment.mne_error = f"MNE n_times {segment.mne_n_times} != binary samples {segment.n_samples}"
            raws.append(raw)
        except Exception as exc:
            segment.mne_ok = False
            segment.mne_error = str(exc)
    if any(not segment.mne_ok for segment in segments):
        return
    try:
        concatenated = mne.concatenate_raws(raws, preload=False, verbose="ERROR")
        expected = sum(segment.n_samples for segment in segments)
        boundary_count = sum(desc == "BAD boundary" for desc in concatenated.annotations.description)
        edge_count = sum(desc == "EDGE boundary" for desc in concatenated.annotations.description)
        if int(concatenated.n_times) != expected:
            raise ValueError(f"concatenated n_times {concatenated.n_times} != expected {expected}")
        if len(segments) > 1 and (boundary_count < len(segments) - 1 or edge_count < len(segments) - 1):
            raise ValueError("MNE concatenate did not create the expected boundary annotations")
    except Exception as exc:
        for segment in segments:
            segment.mne_ok = False
            segment.mne_error = f"mne_concatenate_error: {exc}"


def merged_stem_for_folder(folder: Path) -> str:
    return f"{folder.name}_merged"


def write_vhdr(template: Path, output_vhdr: Path, output_eeg: Path, output_vmrk: Path):
    lines = []
    for raw_line in template.read_text(encoding="utf-8", errors="ignore").splitlines():
        if raw_line.startswith("DataFile="):
            lines.append(f"DataFile={output_eeg.name}")
        elif raw_line.startswith("MarkerFile="):
            lines.append(f"MarkerFile={output_vmrk.name}")
        else:
            lines.append(raw_line)
    output_vhdr.write_text("\n".join(lines) + "\n", encoding="utf-8")


def copy_binary_segments(segments: list[Segment], output_eeg: Path):
    with output_eeg.open("wb") as target:
        for segment in segments:
            with segment.eeg_path.open("rb") as source:
                shutil.copyfileobj(source, target, length=32 * 1024 * 1024)


def merged_markers(segments: list[Segment], folder_name: str) -> list[Marker]:
    output: list[Marker] = []
    offset = 0
    for segment in segments:
        source_label = f"{folder_name}/{segment.vhdr_path.stem}"
        output.append(
            Marker(
                kind="New Segment",
                description=source_label,
                position=offset + 1,
                size=1,
                channel="0",
                date=segment.start_date,
            )
        )
        for marker in segment.markers:
            if marker.kind == "New Segment":
                continue
            output.append(marker.shifted(offset))
        offset += segment.n_samples
    output.sort(key=lambda marker: (marker.position, 0 if marker.kind == "New Segment" else 1))
    return output


def write_vmrk(output_vmrk: Path, output_eeg: Path, markers: list[Marker], source_order: list[str]):
    lines = [
        "BrainVision Data Exchange Marker File Version 1.0",
        "",
        "[Common Infos]",
        "Codepage=UTF-8",
        f"DataFile={output_eeg.name}",
        "",
        "[Marker Infos]",
        "; Merged derivative file. New Segment markers record original segment starts.",
        f"; Original source order: {', '.join(source_order)}.",
    ]
    for index, marker in enumerate(markers, start=1):
        lines.append(f"Mk{index}={marker.to_payload()}")
    output_vmrk.write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_folder_note(folder: Path, segments: list[Segment], output_stem: str, overwrite: bool):
    note_path = folder / "说明.txt"
    if note_path.exists() and not overwrite:
        return
    source_lines = [
        f"{idx}. {folder.name}/{segment.vhdr_path.name}, {folder.name}/{segment.eeg_path.name}, {folder.name}/{segment.vmrk_path.name}"
        for idx, segment in enumerate(segments, start=1)
    ]
    text = "\n".join(
        [
            f"本目录保存 {folder.parent.name} 的 {folder.name} EEG 合并版派生文件。",
            "",
            "合并来源和顺序：",
            *source_lines,
            "",
            "处理原则：",
            "1. 原始文件保留不动。",
            "2. 合并版仅按 BrainVision 二进制数据顺序拼接，不做滤波、重采样、插值或信号修正。",
            "3. 新的 marker 文件保留各分段起点，并保留原始非 New Segment marker，用于后续识别拼接边界和异常注释。",
            "4. 该合并版不能视为完全无缝连续 EEG；正式分析前仍需结合行为时间戳和实验阶段确认有效窗口。",
            "",
            f"合并输出：{output_stem}.vhdr / {output_stem}.vmrk / {output_stem}.eeg",
        ]
    )
    note_path.write_text(text + "\n", encoding="utf-8")


def merge_folder(folder: Path, overwrite: bool, dry_run: bool, mne_check: bool) -> dict:
    output_stem = merged_stem_for_folder(folder)
    output_vhdr = folder / f"{output_stem}.vhdr"
    output_vmrk = folder / f"{output_stem}.vmrk"
    output_eeg = folder / f"{output_stem}.eeg"
    vhdr_paths = sorted(
        [
            path
            for path in folder.glob("*.vhdr")
            if not path.stem.lower().endswith("_merged") and path.stem.lower() != output_stem.lower()
        ],
        key=lambda path: path.name.lower(),
    )
    row = {
        "subject": folder.parent.name,
        "folder": folder.name,
        "status": "skipped",
        "reason": "",
        "source_count": len(vhdr_paths),
        "source_order": "",
        "output_vhdr": str(output_vhdr),
        "output_eeg": str(output_eeg),
        "total_samples": 0,
        "duration_s": 0.0,
        "mne_check": "not_run",
    }
    if len(vhdr_paths) < 2:
        row["reason"] = "fewer_than_two_segments"
        return row
    if (output_vhdr.exists() or output_vmrk.exists() or output_eeg.exists()) and not overwrite:
        row["reason"] = "merged_output_exists"
        return row

    try:
        segments = [build_segment(path) for path in vhdr_paths]
    except Exception as exc:
        row["status"] = "failed"
        row["reason"] = f"build_segment_error: {exc}"
        return row

    missing = [
        str(segment.vhdr_path.name)
        for segment in segments
        if not segment.eeg_path.exists() or not segment.vmrk_path.exists()
    ]
    if missing:
        row["status"] = "failed"
        row["reason"] = "missing_companion_files: " + "; ".join(missing)
        return row

    segments.sort(key=lambda segment: (segment.start_sort_key, segment.vhdr_path.name.lower()))
    row["source_order"] = "; ".join(segment.vhdr_path.name for segment in segments)
    errors = validate_segments(segments)
    if errors:
        row["status"] = "failed"
        row["reason"] = "; ".join(errors)
        return row

    if mne_check:
        mne_check_segments(segments)
        bad = [f"{segment.vhdr_path.name}: {segment.mne_error}" for segment in segments if not segment.mne_ok]
        row["mne_check"] = "ok" if not bad else "failed"
        if bad:
            row["status"] = "failed"
            row["reason"] = "; ".join(bad)
            return row

    total_samples = sum(segment.n_samples for segment in segments)
    duration_s = total_samples * segments[0].sampling_interval_us / 1_000_000.0
    row["total_samples"] = total_samples
    row["duration_s"] = round(duration_s, 3)
    if dry_run:
        row["status"] = "dry_run"
        row["reason"] = "ready"
        return row

    try:
        copy_binary_segments(segments, output_eeg)
        write_vhdr(segments[0].vhdr_path, output_vhdr, output_eeg, output_vmrk)
        source_order = [f"{folder.name}/{segment.vhdr_path.stem}" for segment in segments]
        write_vmrk(output_vmrk, output_eeg, merged_markers(segments, folder.name), source_order)
        write_folder_note(folder, segments, output_stem, overwrite=False)
    except Exception as exc:
        row["status"] = "failed"
        row["reason"] = f"write_error: {exc}"
        return row

    row["status"] = "merged"
    row["reason"] = "ok"
    return row


def write_manifest(rows: list[dict]):
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    manifest_path = DATA_DIR / "physio_segment_merge_manifest.csv"
    fieldnames = [
        "subject",
        "folder",
        "status",
        "reason",
        "source_count",
        "source_order",
        "output_vhdr",
        "output_eeg",
        "total_samples",
        "duration_s",
        "mne_check",
    ]
    with manifest_path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    summary_path = REPORT_DIR / "physio_segment_merge_summary.md"
    counts = {}
    for row in rows:
        counts[row["status"]] = counts.get(row["status"], 0) + 1
    lines = [
        "# 多段原始生理数据合并摘要",
        "",
        "## 处理原则",
        "",
        "- 仅处理正式 `Subject_*` 目录，跳过副本和测试目录。",
        "- 对每个 `physio` / `physio_s` 目录内的多个 BrainVision 段，按原始 `New Segment` 时间排序后拼接。",
        "- 合并不做滤波、重采样、插值或信号修正。",
        "- 合并后的 marker 保留各原始段起点作为边界，并保留原始非 `New Segment` marker。",
        "- 后续切窗仍需按行为时间戳确认有效窗口，不能把拼接点视为无缝连续信号。",
        "",
        "## 状态计数",
        "",
    ]
    for status, count in sorted(counts.items()):
        lines.append(f"- `{status}`: {count}")
    lines.extend(["", "## 明细", ""])
    for row in rows:
        if row["status"] in {"merged", "dry_run", "failed"}:
            lines.append(
                f"- `{row['subject']}/{row['folder']}`: {row['status']}，"
                f"来源 {row['source_count']} 段，顺序 `{row['source_order']}`，原因 `{row['reason']}`"
            )
    summary_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return manifest_path, summary_path


def parse_args():
    parser = argparse.ArgumentParser(description="Merge multi-segment BrainVision physio folders.")
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--folders", nargs="+", default=["physio", "physio_s"])
    parser.add_argument("--exclude-subjects", nargs="*", default=[])
    parser.add_argument("--overwrite", action="store_true")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--skip-mne-check", action="store_true")
    return parser.parse_args()


def main():
    args = parse_args()
    rows = []
    exclude_subjects = set(args.exclude_subjects)
    for folder in candidate_folders(args.root, args.folders, exclude_subjects):
        rows.append(
            merge_folder(
                folder=folder,
                overwrite=args.overwrite,
                dry_run=args.dry_run,
                mne_check=not args.skip_mne_check,
            )
        )
    manifest_path, summary_path = write_manifest(rows)
    print(f"wrote {manifest_path}")
    print(f"wrote {summary_path}")
    for row in rows:
        if row["status"] in {"merged", "dry_run", "failed"}:
            print(f"{row['status']}: {row['subject']}/{row['folder']} {row['reason']}")


if __name__ == "__main__":
    main()
