from __future__ import annotations

import csv
import tomllib
from collections import defaultdict
from pathlib import Path


CONFIG_PATH = Path(__file__).resolve().parents[1] / "configs" / "graph_theory_v1_config.toml"


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def write_csv(path: Path, rows: list[dict[str, object]], fieldnames: list[str] | None = None) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if fieldnames is None:
        fieldnames = list(rows[0].keys()) if rows else []
    with path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def load_config() -> dict:
    with CONFIG_PATH.open("rb") as handle:
        return tomllib.load(handle)


def main() -> None:
    config = load_config()
    source = config["source"]
    out_dir = Path(config["output"]["processed_dir"])
    statuses = set(config["inclusion"]["main_statuses"])

    session_plan = read_csv(Path(source["session_plan"]))
    selected_sessions = [
        row for row in session_plan if row["session_status"] in statuses
    ]
    selected_keys = {(row["subject"], row["condition"]) for row in selected_sessions}
    paired_subjects = sorted(
        {
            subject
            for subject, condition in selected_keys
            if condition == "rest" and (subject, "exercise") in selected_keys
        }
    )

    session_rows = []
    for row in selected_sessions:
        session_rows.append(
            {
                "subject": row["subject"],
                "condition": row["condition"],
                "session_status": row["session_status"],
                "in_paired_main": row["subject"] in paired_subjects,
                "window_start_iso": row["window_start_iso"],
                "window_end_iso": row["window_end_iso"],
                "window_duration_s": row["window_duration_s"],
                "coverage_ratio": row["coverage_ratio"],
                "candidate_epoch_count": row["candidate_epoch_count"],
                "overlap_files": row["overlap_files"],
            }
        )
    write_csv(out_dir / "graph_theory_session_manifest.csv", session_rows)

    clean_epoch_lookup = {}
    for row in read_csv(Path(source["frequency_epoch_features"])):
        if row.get("artifact_status") != "clean":
            continue
        if row.get("filter_profile") not in ("", "main"):
            continue
        key = (row["subject"], row["condition"], row["epoch_index"], row["vhdr_file"])
        clean_epoch_lookup[key] = {
            "subject": row["subject"],
            "condition": row["condition"],
            "epoch_index": row["epoch_index"],
            "vhdr_file": row["vhdr_file"],
            "epoch_start_iso": row["epoch_start_iso"],
            "epoch_end_iso": row["epoch_end_iso"],
            "bad_channel_count": row["bad_channel_count"],
            "bad_channels": row["bad_channels"],
        }

    epoch_plan_by_key = {
        (row["subject"], row["condition"], row["epoch_index"], row["vhdr_file"]): row
        for row in read_csv(Path(source["epoch_plan"]))
    }

    clean_epoch_rows = []
    clean_counts = defaultdict(int)
    for key, clean_row in sorted(clean_epoch_lookup.items()):
        subject, condition, _, _ = key
        if (subject, condition) not in selected_keys:
            continue
        planned = epoch_plan_by_key.get(key, {})
        clean_counts[(subject, condition)] += 1
        clean_epoch_rows.append(
            {
                **clean_row,
                "in_paired_main": subject in paired_subjects,
                "vhdr_path": planned.get("vhdr_path", ""),
                "epoch_start_ms": planned.get("epoch_start_ms", ""),
                "epoch_end_ms": planned.get("epoch_end_ms", ""),
            }
        )
    write_csv(out_dir / "graph_theory_clean_epoch_manifest.csv", clean_epoch_rows)

    todo_rows = []
    for row in session_rows:
        subject = row["subject"]
        condition = row["condition"]
        for band in config["bands"]:
            todo_rows.append(
                {
                    "subject": subject,
                    "condition": condition,
                    "band": band,
                    "primary_method": config["connectivity"]["primary_method"],
                    "clean_epoch_count": clean_counts[(subject, condition)],
                    "in_paired_main": row["in_paired_main"],
                    "raw_eeg_permission_required": True,
                    "status": "waiting_for_explicit_raw_eeg_permission",
                }
            )
    write_csv(out_dir / "graph_theory_connectivity_todo.csv", todo_rows)

    write_summary(
        out_dir / "graph_theory_manifest_summary.md",
        session_rows,
        clean_epoch_rows,
        todo_rows,
        paired_subjects,
    )


def write_summary(
    path: Path,
    session_rows: list[dict[str, object]],
    clean_epoch_rows: list[dict[str, object]],
    todo_rows: list[dict[str, object]],
    paired_subjects: list[str],
) -> None:
    lines = [
        "# Graph Theory Manifest Summary",
        "",
        "This manifest is built from existing plans and clean epoch feature tables. It does not read raw EEG.",
        "",
        f"- Selected sessions: {len(session_rows)}",
        f"- Clean epochs queued for connectivity: {len(clean_epoch_rows)}",
        f"- Band-method todo rows: {len(todo_rows)}",
        f"- Paired main-analysis subjects: {', '.join(paired_subjects)}",
        "",
        "## Raw Data Boundary",
        "",
        "The next step, wPLI extraction, requires explicit permission to read raw BrainVision `.eeg` files.",
        "Until then, these files are only a queue and audit trail.",
    ]
    path.write_text("\n".join(lines), encoding="utf-8-sig")


if __name__ == "__main__":
    main()
