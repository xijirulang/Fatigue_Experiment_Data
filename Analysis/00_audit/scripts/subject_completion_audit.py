import csv
import json
import re
from collections import defaultdict
from pathlib import Path


ROOT = Path(r"D:\27004\Fatigue_Experiment_Data")
OUTPUT_DIR = ROOT / "Analysis" / "00_audit" / "reports"
EEG_V1_SESSION_PLAN = ROOT / "Analysis" / "eeg_v1" / "eeg_v1_session_plan.csv"
EEG_INVENTORY = ROOT / "Analysis" / "00_audit" / "data" / "eeg_file_inventory.csv"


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


def infer_behavior_condition(path: Path) -> str:
    folder = path.parent.name.lower()
    if folder.endswith("_s"):
        return "exercise"
    return "rest"


def read_behavior_sessions():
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
                condition = infer_behavior_condition(path)
                grouped[(subject, condition)].append({"path": path, "meta": meta or {}})

    rows = []
    for (subject, condition), items in grouped.items():
        items.sort(key=lambda item: (item["meta"].get("startTime", 0), item["path"].name))
        used_rounds = {
            item["meta"].get("round")
            for item in items
            if isinstance(item["meta"].get("round"), int)
        }
        missing_rounds = [round_num for round_num in range(1, len(items) + 1) if round_num not in used_rounds]
        missing_idx = 0

        for item in items:
            round_num = item["meta"].get("round")
            if not isinstance(round_num, int):
                round_num = missing_rounds[missing_idx] if missing_idx < len(missing_rounds) else len(items)
                missing_idx += 1
            rows.append(
                {
                    "subject": subject,
                    "condition": condition,
                    "file": item["path"].name,
                    "round": round_num,
                    "start_ms": item["meta"].get("startTime"),
                }
            )
    return rows


def read_csv_rows(path: Path):
    if not path.exists():
        return []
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


def subject_sort_key(name: str):
    match = re.match(r"Subject_(\d+)", name)
    if match:
        return int(match.group(1)), name
    return 9999, name


def write_csv(path: Path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    if not rows:
        return
    with path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def summarize_subjects():
    behavior_rows = read_behavior_sessions()
    eeg_rows = read_csv_rows(EEG_V1_SESSION_PLAN)
    inventory_rows = read_csv_rows(EEG_INVENTORY)

    behavior_map = defaultdict(list)
    for row in behavior_rows:
        behavior_map[(row["subject"], row["condition"])].append(row)

    eeg_map = {}
    for row in eeg_rows:
        eeg_map[(row["subject"], row["condition"])] = row

    inventory_count = defaultdict(int)
    for row in inventory_rows:
        inventory_count[(row["subject"], row["condition"])] += 1

    all_subjects = sorted(
        {
            subject
            for subject, _ in set(behavior_map) | set(eeg_map) | set(inventory_count)
        },
        key=subject_sort_key,
    )

    rows = []
    for subject in all_subjects:
        rest_behavior = behavior_map.get((subject, "rest"), [])
        exercise_behavior = behavior_map.get((subject, "exercise"), [])
        rest_rounds = sorted({row["round"] for row in rest_behavior})
        exercise_rounds = sorted({row["round"] for row in exercise_behavior})
        rest_complete = rest_rounds == [1, 2, 3, 4]
        exercise_complete = exercise_rounds == [1, 2, 3, 4]

        rest_eeg = eeg_map.get((subject, "rest"))
        exercise_eeg = eeg_map.get((subject, "exercise"))
        rest_status = rest_eeg["session_status"] if rest_eeg else ""
        exercise_status = exercise_eeg["session_status"] if exercise_eeg else ""
        rest_epochs = int(float(rest_eeg["candidate_epoch_count"])) if rest_eeg else 0
        exercise_epochs = int(float(exercise_eeg["candidate_epoch_count"])) if exercise_eeg else 0
        rest_cov = to_float(rest_eeg["coverage_ratio"]) if rest_eeg else None
        exercise_cov = to_float(exercise_eeg["coverage_ratio"]) if exercise_eeg else None

        if rest_complete and exercise_complete:
            if rest_status == "ready_main" and exercise_status == "ready_main":
                pair_status = "paired_ready_main"
                next_action = "可进入配对EEG主分析"
                priority = "done_core"
            elif rest_status in {"ready_main", "ready_sensitivity"} and exercise_status in {"ready_main", "ready_sensitivity"}:
                pair_status = "paired_ready_with_sensitivity"
                next_action = "可进入配对敏感性分析，后续优先补强关键窗口"
                priority = "high"
            else:
                pair_status = "paired_behavior_complete_eeg_pending"
                next_action = "已配对完成行为实验，优先核查脑电关键窗口和数据质量"
                priority = "high"
        elif rest_complete and not exercise_complete:
            pair_status = "missing_exercise_session"
            next_action = "优先补运动条件"
            priority = "highest"
        elif exercise_complete and not rest_complete:
            pair_status = "missing_rest_session"
            next_action = "优先补静息条件"
            priority = "highest"
        elif rest_behavior or exercise_behavior:
            pair_status = "incomplete_behavior"
            next_action = "继续补齐当前被试的四阶段行为实验"
            priority = "high"
        else:
            pair_status = "no_behavior_anchor"
            next_action = "仅保留历史数据，不进入本轮配对主分析"
            priority = "low"

        rows.append(
            {
                "subject": subject,
                "rest_behavior_files": len(rest_behavior),
                "rest_rounds": ";".join(str(item) for item in rest_rounds),
                "rest_behavior_complete": rest_complete,
                "exercise_behavior_files": len(exercise_behavior),
                "exercise_rounds": ";".join(str(item) for item in exercise_rounds),
                "exercise_behavior_complete": exercise_complete,
                "rest_eeg_segments": inventory_count.get((subject, "rest"), 0),
                "rest_eeg_session_status": rest_status,
                "rest_key_window_coverage_ratio": rest_cov if rest_cov is not None else "",
                "rest_candidate_epochs": rest_epochs,
                "exercise_eeg_segments": inventory_count.get((subject, "exercise"), 0),
                "exercise_eeg_session_status": exercise_status,
                "exercise_key_window_coverage_ratio": exercise_cov if exercise_cov is not None else "",
                "exercise_candidate_epochs": exercise_epochs,
                "pair_status": pair_status,
                "priority": priority,
                "next_action": next_action,
            }
        )

    return rows


def write_markdown(rows, output_path: Path):
    output_path.parent.mkdir(parents=True, exist_ok=True)
    lines = []
    lines.append("# 被试完成度总表摘要")
    lines.append("")
    lines.append("## 状态分布")
    status_counter = defaultdict(int)
    for row in rows:
        status_counter[row["pair_status"]] += 1
    for status in sorted(status_counter):
        lines.append(f"- {status}: {status_counter[status]}")
    lines.append("")

    lines.append("## 优先补实验对象")
    for row in rows:
        if row["priority"] == "highest":
            lines.append(
                f"- {row['subject']}: {row['pair_status']}，建议 `{row['next_action']}`"
            )
    lines.append("")

    lines.append("## 已可进入配对EEG主分析")
    for row in rows:
        if row["pair_status"] == "paired_ready_main":
            lines.append(
                f"- {row['subject']}: 静息 `{row['rest_eeg_session_status']}` / 运动 `{row['exercise_eeg_session_status']}`"
            )
    lines.append("")

    lines.append("## 已完成配对但仍需核查或仅适合敏感性分析")
    for row in rows:
        if row["pair_status"] in {"paired_ready_with_sensitivity", "paired_behavior_complete_eeg_pending"}:
            lines.append(
                f"- {row['subject']}: {row['pair_status']}，建议 `{row['next_action']}`"
            )

    with output_path.open("w", encoding="utf-8-sig") as handle:
        handle.write("\n".join(lines))


def main():
    rows = summarize_subjects()
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    write_csv(OUTPUT_DIR / "subject_completion_overview.csv", rows)
    write_markdown(rows, OUTPUT_DIR / "subject_completion_overview.md")
    print(f"Subjects summarized: {len(rows)}")
    print(f"Outputs written to: {OUTPUT_DIR}")


if __name__ == "__main__":
    main()

