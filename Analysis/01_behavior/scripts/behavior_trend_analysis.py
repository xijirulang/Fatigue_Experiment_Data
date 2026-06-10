import csv
import json
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean, median


ROOT = Path(r"D:\27004\Fatigue_Experiment_Data")
OUTPUT_DIR = ROOT / "Analysis" / "01_behavior" / "data"
STAGE_MAP = {
    1: "baseline",
    2: "fatigue_1",
    3: "fatigue_2",
    4: "post_intervention",
}
TASK_ORDER = ["pvt", "1back", "stroop"]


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


def infer_condition(path: Path) -> str:
    parent = path.parent.name.lower()
    if parent.endswith("_s"):
        return "exercise"
    return "rest"


def split_blocks(entries):
    blocks = []
    current = []
    prev_trial = None
    for item in entries:
        trial = item.get("trial")
        if prev_trial is not None and trial is not None and trial <= prev_trial:
            blocks.append(current)
            current = []
        current.append(item)
        prev_trial = trial
    if current:
        blocks.append(current)
    return blocks


def choose_1back_block(entries):
    blocks = split_blocks(entries)
    exact = [block for block in blocks if len(block) == 51]
    if exact:
        return exact[-1], blocks
    return max(blocks, key=len), blocks


def safe_mean(values):
    return mean(values) if values else None


def safe_median(values):
    return median(values) if values else None


def build_task_metrics(task, entries):
    if task == "pvt":
        total = len(entries)
        correct = [
            item
            for item in entries
            if not item.get("err")
            and item.get("stimT") is not None
            and isinstance(item.get("rt"), (int, float))
        ]
        rts = [item["rt"] for item in correct]
        return {
            "n_total": total,
            "n_scored": len(correct),
            "acc_pct": len(correct) / total * 100 if total else None,
            "rt_mean_ms": safe_mean(rts),
            "rt_median_ms": safe_median(rts),
            "lapses_500": sum(1 for rt in rts if rt >= 500),
            "block_count": 1,
        }

    if task == "1back":
        selected, blocks = choose_1back_block(entries)
        scored = [item for item in selected if isinstance(item.get("corr"), bool)]
        correct = [
            item for item in scored if item.get("corr") is True and isinstance(item.get("rt"), (int, float))
        ]
        rts = [item["rt"] for item in correct]
        return {
            "n_total": len(selected),
            "n_scored": len(scored),
            "acc_pct": sum(1 for item in scored if item.get("corr") is True) / len(scored) * 100
            if scored
            else None,
            "rt_mean_ms": safe_mean(rts),
            "rt_median_ms": safe_median(rts),
            "lapses_500": None,
            "block_count": len(blocks),
        }

    if task == "stroop":
        total = len(entries)
        scored = [item for item in entries if isinstance(item.get("corr"), bool)]
        correct = [
            item for item in scored if item.get("corr") is True and isinstance(item.get("rt"), (int, float))
        ]
        rts = [item["rt"] for item in correct]
        return {
            "n_total": total,
            "n_scored": len(scored),
            "acc_pct": sum(1 for item in scored if item.get("corr") is True) / len(scored) * 100
            if scored
            else None,
            "rt_mean_ms": safe_mean(rts),
            "rt_median_ms": safe_median(rts),
            "lapses_500": None,
            "block_count": 1,
        }

    raise ValueError(f"Unexpected task: {task}")


def parse_behavior_files():
    groups = defaultdict(list)
    for subject_dir in iter_official_subject_dirs():
        for folder_name in ("behavior", "behavior_s"):
            folder = subject_dir / folder_name
            if not folder.exists():
                continue
            for path in sorted(folder.glob("*.jsonl")):
                meta = None
                summary = None
                task_entries = defaultdict(list)
                with path.open("r", encoding="utf-8") as handle:
                    for line in handle:
                        obj = json.loads(line)
                        if obj.get("info") == "meta":
                            meta = obj
                        elif obj.get("info") == "summary":
                            summary = obj
                        elif obj.get("task"):
                            task_entries[obj["task"]].append(obj)

                subject = path.parts[-3]
                condition = infer_condition(path)
                groups[(subject, condition)].append(
                    {
                        "path": path,
                        "subject": subject,
                        "condition": condition,
                        "meta": meta or {},
                        "summary": summary or {},
                        "task_entries": task_entries,
                    }
                )

    rows = []
    for _, files in groups.items():
        files.sort(
            key=lambda item: (
                item["meta"].get("startTime", 0),
                item["path"].name,
            )
        )

        used_rounds = {
            item["meta"].get("round")
            for item in files
            if isinstance(item["meta"].get("round"), int)
        }
        missing_rounds = [round_num for round_num in range(1, len(files) + 1) if round_num not in used_rounds]
        missing_idx = 0

        for item in files:
            round_num = item["meta"].get("round")
            round_inferred = False
            if not isinstance(round_num, int):
                if missing_idx < len(missing_rounds):
                    round_num = missing_rounds[missing_idx]
                else:
                    round_num = len(files)
                missing_idx += 1
                round_inferred = True

            row = {
                "subject": item["subject"],
                "condition": item["condition"],
                "file": item["path"].name,
                "file_path": str(item["path"]),
                "folder": item["path"].parent.name,
                "round": round_num,
                "stage": STAGE_MAP.get(round_num, f"round_{round_num}"),
                "round_inferred": round_inferred,
                "start_time_ms": item["meta"].get("startTime"),
                "end_time_ms": item["meta"].get("endTime"),
                "sp_fatigue_score": item["summary"].get("spFatigueScore"),
            }

            for task in TASK_ORDER:
                metrics = build_task_metrics(task, item["task_entries"][task])
                prefix = "nback" if task == "1back" else task
                for key, value in metrics.items():
                    row[f"{prefix}_{key}"] = value

            rows.append(row)

    return sorted(rows, key=lambda item: (item["subject"], item["condition"], item["round"], item["file"]))


def condition_subjects(rows):
    result = defaultdict(set)
    for row in rows:
        result[row["condition"]].add(row["subject"])
    return result


def avg_metric(rows, key):
    values = [row[key] for row in rows if isinstance(row.get(key), (int, float))]
    return safe_mean(values)


def med_metric(rows, key):
    values = [row[key] for row in rows if isinstance(row.get(key), (int, float))]
    return safe_median(values)


def fmt_number(value):
    if value is None:
        return "NA"
    if isinstance(value, int):
        return str(value)
    return f"{value:.2f}"


def write_csv(path: Path, rows):
    if not rows:
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def build_recovery_rows(rows):
    grouped = defaultdict(dict)
    for row in rows:
        grouped[(row["subject"], row["condition"])][row["round"]] = row

    recovery_rows = []
    for (subject, condition), rounds in sorted(grouped.items()):
        if 3 not in rounds or 4 not in rounds:
            continue
        row = {
            "subject": subject,
            "condition": condition,
            "pre_stage": "fatigue_2",
            "post_stage": "post_intervention",
            "sp_delta": rounds[4]["sp_fatigue_score"] - rounds[3]["sp_fatigue_score"]
            if isinstance(rounds[4]["sp_fatigue_score"], (int, float))
            and isinstance(rounds[3]["sp_fatigue_score"], (int, float))
            else None,
        }
        for task in ["pvt", "nback", "stroop"]:
            row[f"{task}_rt_median_delta_ms"] = rounds[4][f"{task}_rt_median_ms"] - rounds[3][f"{task}_rt_median_ms"]
            row[f"{task}_rt_mean_delta_ms"] = rounds[4][f"{task}_rt_mean_ms"] - rounds[3][f"{task}_rt_mean_ms"]
            row[f"{task}_acc_delta_pct"] = rounds[4][f"{task}_acc_pct"] - rounds[3][f"{task}_acc_pct"]
        recovery_rows.append(row)

    return recovery_rows


def write_summary(rows, recovery_rows, output_path: Path):
    output_path.parent.mkdir(parents=True, exist_ok=True)
    by_condition = condition_subjects(rows)
    grouped = defaultdict(dict)
    for row in rows:
        grouped[(row["subject"], row["condition"])][row["round"]] = row

    duplicated_nback = [row for row in rows if row["nback_block_count"] > 1]
    inferred_rounds = [row for row in rows if row["round_inferred"]]
    paired_subjects = sorted(by_condition["rest"] & by_condition["exercise"])

    lines = []
    lines.append("# Behavior Trend Summary")
    lines.append("")
    lines.append("## Dataset Audit")
    lines.append(f"- Session files analyzed: {len(rows)}")
    lines.append(f"- Rest condition subjects: {len(by_condition['rest'])} ({', '.join(sorted(by_condition['rest']))})")
    lines.append(f"- Exercise condition subjects: {len(by_condition['exercise'])} ({', '.join(sorted(by_condition['exercise']))})")
    lines.append(f"- Paired subjects with both conditions: {len(paired_subjects)} ({', '.join(paired_subjects)})")
    lines.append(f"- Files with inferred round labels: {len(inferred_rounds)}")
    for row in inferred_rounds:
        lines.append(f"  - {row['subject']} {row['condition']} {row['file']} -> round {row['round']}")
    lines.append(f"- Files with repeated 1-back blocks: {len(duplicated_nback)}")
    for row in duplicated_nback:
        lines.append(f"  - {row['subject']} {row['condition']} {row['file']} -> blocks {row['nback_block_count']}")
    lines.append("")

    lines.append("## Stage-Wise Median RT Trends")
    for condition in ["rest", "exercise"]:
        lines.append("")
        lines.append(f"### {condition.title()}")
        lines.append("| Round | Stage | n | SP fatigue | PVT median RT (ms) | 1-back median RT (ms) | Stroop median RT (ms) |")
        lines.append("| --- | --- | ---: | ---: | ---: | ---: | ---: |")
        for round_num in [1, 2, 3, 4]:
            subset = [row for row in rows if row["condition"] == condition and row["round"] == round_num]
            if not subset:
                continue
            lines.append(
                "| "
                + " | ".join(
                    [
                        str(round_num),
                        STAGE_MAP.get(round_num, f"round_{round_num}"),
                        str(len(subset)),
                        fmt_number(avg_metric(subset, "sp_fatigue_score")),
                        fmt_number(med_metric(subset, "pvt_rt_median_ms")),
                        fmt_number(med_metric(subset, "nback_rt_median_ms")),
                        fmt_number(med_metric(subset, "stroop_rt_median_ms")),
                    ]
                )
                + " |"
            )

    lines.append("")
    lines.append("## Recovery Focus: R4 - R3")
    lines.append("Negative RT delta means faster performance after the intervention.")
    for condition in ["rest", "exercise"]:
        subset = [row for row in recovery_rows if row["condition"] == condition]
        lines.append("")
        lines.append(f"### {condition.title()} recovery sessions: {len(subset)}")
        lines.append("| Metric | Mean delta | Median delta | Sessions improved |")
        lines.append("| --- | ---: | ---: | ---: |")
        for key, label in [
            ("sp_delta", "SP fatigue"),
            ("pvt_rt_median_delta_ms", "PVT median RT"),
            ("nback_rt_median_delta_ms", "1-back median RT"),
            ("stroop_rt_median_delta_ms", "Stroop median RT"),
        ]:
            values = [row[key] for row in subset if isinstance(row.get(key), (int, float))]
            improved = sum(1 for value in values if value < 0)
            lines.append(
                f"| {label} | {fmt_number(safe_mean(values))} | {fmt_number(safe_median(values))} | {improved}/{len(values)} |"
            )

    lines.append("")
    lines.append("## Paired Comparison on Recovery Delta")
    lines.append("Here the comparison is exercise delta minus rest delta on the same subject. Negative values favor exercise for RT metrics.")
    lines.append("")
    lines.append("| Subject | PVT diff (ms) | 1-back diff (ms) | Stroop diff (ms) | SP diff |")
    lines.append("| --- | ---: | ---: | ---: | ---: |")
    paired_diffs = {"pvt": [], "nback": [], "stroop": [], "sp": []}
    for subject in paired_subjects:
        rest_rounds = grouped[(subject, "rest")]
        exercise_rounds = grouped[(subject, "exercise")]
        if not ({3, 4} <= set(rest_rounds) and {3, 4} <= set(exercise_rounds)):
            continue

        pvt_diff = (
            (exercise_rounds[4]["pvt_rt_median_ms"] - exercise_rounds[3]["pvt_rt_median_ms"])
            - (rest_rounds[4]["pvt_rt_median_ms"] - rest_rounds[3]["pvt_rt_median_ms"])
        )
        nback_diff = (
            (exercise_rounds[4]["nback_rt_median_ms"] - exercise_rounds[3]["nback_rt_median_ms"])
            - (rest_rounds[4]["nback_rt_median_ms"] - rest_rounds[3]["nback_rt_median_ms"])
        )
        stroop_diff = (
            (exercise_rounds[4]["stroop_rt_median_ms"] - exercise_rounds[3]["stroop_rt_median_ms"])
            - (rest_rounds[4]["stroop_rt_median_ms"] - rest_rounds[3]["stroop_rt_median_ms"])
        )
        sp_diff = (
            (exercise_rounds[4]["sp_fatigue_score"] - exercise_rounds[3]["sp_fatigue_score"])
            - (rest_rounds[4]["sp_fatigue_score"] - rest_rounds[3]["sp_fatigue_score"])
        )

        paired_diffs["pvt"].append(pvt_diff)
        paired_diffs["nback"].append(nback_diff)
        paired_diffs["stroop"].append(stroop_diff)
        paired_diffs["sp"].append(sp_diff)

        lines.append(
            f"| {subject} | {fmt_number(pvt_diff)} | {fmt_number(nback_diff)} | {fmt_number(stroop_diff)} | {fmt_number(sp_diff)} |"
        )

    lines.append(
        f"| Mean | {fmt_number(safe_mean(paired_diffs['pvt']))} | {fmt_number(safe_mean(paired_diffs['nback']))} | {fmt_number(safe_mean(paired_diffs['stroop']))} | {fmt_number(safe_mean(paired_diffs['sp']))} |"
    )
    lines.append(
        f"| Median | {fmt_number(safe_median(paired_diffs['pvt']))} | {fmt_number(safe_median(paired_diffs['nback']))} | {fmt_number(safe_median(paired_diffs['stroop']))} | {fmt_number(safe_median(paired_diffs['sp']))} |"
    )
    lines.append("")

    lines.append("## Notes")
    lines.append("- 1-back was recalculated from trial-level data. The first non-scorable row with corr=None is excluded from accuracy and RT.")
    lines.append("- One file contains duplicated 1-back blocks. The analysis keeps the last complete 51-row block and records this choice in the audit section.")
    lines.append("- Subject_01gtz had missing round labels in metadata. Rounds were inferred by chronological order within the rest condition.")
    lines.append("- These results are trend summaries only, not formal inferential statistics.")

    output_path.write_text("\n".join(lines), encoding="utf-8")


def main():
    rows = parse_behavior_files()
    recovery_rows = build_recovery_rows(rows)

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    write_csv(OUTPUT_DIR / "behavior_session_metrics.csv", rows)
    write_csv(OUTPUT_DIR / "behavior_recovery_deltas.csv", recovery_rows)
    write_summary(rows, recovery_rows, OUTPUT_DIR / "behavior_trend_summary.md")

    by_condition = condition_subjects(rows)
    print(f"Analyzed {len(rows)} session files.")
    print(f"Rest subjects: {len(by_condition['rest'])}")
    print(f"Exercise subjects: {len(by_condition['exercise'])}")
    print(f"Paired subjects: {len(by_condition['rest'] & by_condition['exercise'])}")
    print(f"Outputs written to: {OUTPUT_DIR}")


if __name__ == "__main__":
    main()

