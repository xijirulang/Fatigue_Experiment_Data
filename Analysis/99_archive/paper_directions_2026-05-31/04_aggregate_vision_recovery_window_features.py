"""聚合恢复窗口内的面部疲劳 summary 特征。

脚本会根据 EEG 恢复窗口的开始/结束时间，
在 vision summary JSONL 里找到对应时间段的 perSecond 记录并做统计汇总。
"""

from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from statistics import mean, median, pstdev

import pandas as pd


SCRIPT_DIR = Path(__file__).resolve().parent
ROOT_DIR = SCRIPT_DIR.parents[1]
ANALYSIS_DIR = ROOT_DIR / "Analysis"

SESSION_PLAN_CSV = ANALYSIS_DIR / "eeg_v1" / "eeg_v1_session_plan.csv"
OUTPUT_CSV = SCRIPT_DIR / "vision_recovery_window_features.csv"

VISION_METRICS = [
    "earAvg",
    "marAvg",
    "closedRatio",
    "blinkDelta",
    "headMovePeak",
    "headMoveAvg",
    "perclos",
    "blinkRate",
    "eyeAlerts",
    "yawnAlerts",
    "headMoveAlerts",
]


def parse_iso(text: str) -> datetime:
    """解析当前项目里的时间字符串。"""
    return datetime.fromisoformat(str(text))


def read_summary_header(path: Path) -> dict | None:
    """读取 summary 文件首行元数据。"""
    with path.open("r", encoding="utf-8") as f:
        first_line = f.readline().strip()
    if not first_line:
        return None
    return json.loads(first_line)


def overlap_seconds(start_a: datetime, end_a: datetime, start_b: datetime, end_b: datetime) -> float:
    """计算两个时间段的重叠秒数。"""
    start = max(start_a, start_b)
    end = min(end_a, end_b)
    if end <= start:
        return 0.0
    return (end - start).total_seconds()


def choose_best_summary_file(subject_dir: Path, condition: str, window_start: datetime, window_end: datetime) -> Path | None:
    """为某个 subject-condition 选择与恢复窗口重叠最多的 summary 文件。"""
    vision_dir = subject_dir / ("vision_s" if condition == "exercise" else "vision")
    if not vision_dir.exists():
        return None

    candidates = list(vision_dir.glob("*_summary.jsonl"))
    best_path = None
    best_overlap = 0.0

    for path in candidates:
        header = read_summary_header(path)
        if not header:
            continue
        logging_start = parse_iso(header["loggingStartTime"])
        logging_end = parse_iso(header["loggingEndTime"])
        overlap = overlap_seconds(window_start, window_end, logging_start, logging_end)
        if overlap > best_overlap:
            best_overlap = overlap
            best_path = path

    return best_path


def safe_stats(values: list[float]) -> dict[str, float | int | None]:
    """对单个指标做基础统计。"""
    if not values:
        return {
            "count": 0,
            "mean": None,
            "median": None,
            "std": None,
            "min": None,
            "max": None,
        }

    if len(values) == 1:
        return {
            "count": 1,
            "mean": values[0],
            "median": values[0],
            "std": 0.0,
            "min": values[0],
            "max": values[0],
        }

    return {
        "count": len(values),
        "mean": mean(values),
        "median": median(values),
        "std": pstdev(values),
        "min": min(values),
        "max": max(values),
    }


def aggregate_window_records(summary_path: Path, window_start: datetime, window_end: datetime) -> dict[str, float | int | str | None]:
    """聚合某个恢复窗口内的 perSecond 面部疲劳记录。"""
    rows: list[dict] = []
    with summary_path.open("r", encoding="utf-8") as f:
        for line_index, line in enumerate(f):
            record = json.loads(line)
            if line_index == 0:
                continue
            if record.get("type") != "perSecond":
                continue
            record_time = datetime.fromtimestamp(record["timestampMs"] / 1000)
            if window_start <= record_time <= window_end:
                rows.append(record)

    result: dict[str, float | int | str | None] = {
        "vision_file": summary_path.name,
        "vision_per_second_count": len(rows),
    }

    for metric in VISION_METRICS:
        values = [float(row.get(metric, 0.0)) for row in rows if row.get(metric) is not None]
        stats = safe_stats(values)
        for suffix, value in stats.items():
            result[f"vision_{metric}_{suffix}"] = value
    return result


def main() -> None:
    session_plan = pd.read_csv(SESSION_PLAN_CSV)
    session_plan = session_plan[session_plan["session_status"].isin(["ready_main", "ready_sensitivity"])].copy()

    output_rows = []
    for _, row in session_plan.iterrows():
        subject = row["subject"]
        condition = row["condition"]
        subject_dir = ROOT_DIR / subject
        window_start = parse_iso(row["window_start_iso"])
        window_end = parse_iso(row["window_end_iso"])

        summary_path = choose_best_summary_file(subject_dir, condition, window_start, window_end)
        base = {
            "subject": subject,
            "condition": condition,
            "window_name": row["window_name"],
            "session_status": row["session_status"],
        }

        if summary_path is None:
            base["vision_match_status"] = "missing_summary"
            output_rows.append(base)
            continue

        base["vision_match_status"] = "matched"
        base.update(aggregate_window_records(summary_path, window_start, window_end))
        output_rows.append(base)

    out_df = pd.DataFrame(output_rows).sort_values(["subject", "condition"]).reset_index(drop=True)
    out_df.to_csv(OUTPUT_CSV, index=False, encoding="utf-8-sig")
    print(f"已生成恢复窗口面部特征表：{OUTPUT_CSV}")


if __name__ == "__main__":
    main()

