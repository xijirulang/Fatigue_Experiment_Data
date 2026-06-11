from __future__ import annotations

import json
import math
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path(r"D:\27004\Fatigue_Experiment_Data")
DATA_DIR = ROOT / "Analysis" / "01_behavior" / "data"
REPORT_DIR = ROOT / "Analysis" / "01_behavior" / "reports"

STAGE_MAP = {
    1: "baseline",
    2: "fatigue_1",
    3: "fatigue_2",
    4: "post_intervention",
}
TASK_ORDER = ["pvt", "1back", "stroop"]


@dataclass(frozen=True)
class MethodSpec:
    task: str
    method: str
    metric_label: str
    transform_family: str
    favorable_direction: str
    abs_low_ms: float
    abs_high_ms: float
    use_relative_trim: bool = False
    use_winsor: bool = False
    use_log: bool = False
    use_inverse_speed: bool = False
    use_ies: bool = False


METHOD_SPECS = [
    MethodSpec("pvt", "raw_mean", "PVT raw mean RT", "raw_rt", "lower", 0, 10000),
    MethodSpec("pvt", "raw_median", "PVT raw median RT", "raw_rt", "lower", 0, 10000),
    MethodSpec("pvt", "abs_mean_100_1000", "PVT abs-filtered mean RT", "filtered_rt", "lower", 100, 1000),
    MethodSpec("pvt", "abs_median_100_1000", "PVT abs-filtered median RT", "filtered_rt", "lower", 100, 1000),
    MethodSpec(
        "pvt",
        "trim3sd_mean_100_1000",
        "PVT abs+3SD trimmed mean RT",
        "filtered_rt",
        "lower",
        100,
        1000,
        use_relative_trim=True,
    ),
    MethodSpec(
        "pvt",
        "winsor3sd_mean_100_1000",
        "PVT abs+3SD winsorized mean RT",
        "filtered_rt",
        "lower",
        100,
        1000,
        use_relative_trim=True,
        use_winsor=True,
    ),
    MethodSpec(
        "pvt",
        "log_mean_100_1000",
        "PVT abs-filtered log mean RT",
        "log_rt",
        "lower",
        100,
        1000,
        use_log=True,
    ),
    MethodSpec(
        "pvt",
        "inv_speed_100_1000",
        "PVT abs-filtered inverse speed",
        "inverse_speed",
        "higher",
        100,
        1000,
        use_inverse_speed=True,
    ),
    MethodSpec("1back", "raw_mean", "1-back raw mean RT", "raw_rt", "lower", 0, 10000),
    MethodSpec("1back", "raw_median", "1-back raw median RT", "raw_rt", "lower", 0, 10000),
    MethodSpec("1back", "abs_mean_150_2000", "1-back abs-filtered mean RT", "filtered_rt", "lower", 150, 2000),
    MethodSpec("1back", "abs_median_150_2000", "1-back abs-filtered median RT", "filtered_rt", "lower", 150, 2000),
    MethodSpec(
        "1back",
        "trim3sd_mean_150_2000",
        "1-back abs+3SD trimmed mean RT",
        "filtered_rt",
        "lower",
        150,
        2000,
        use_relative_trim=True,
    ),
    MethodSpec(
        "1back",
        "log_mean_150_2000",
        "1-back abs-filtered log mean RT",
        "log_rt",
        "lower",
        150,
        2000,
        use_log=True,
    ),
    MethodSpec(
        "1back",
        "ies_150_2000",
        "1-back inverse efficiency score",
        "ies",
        "lower",
        150,
        2000,
        use_ies=True,
    ),
    MethodSpec("stroop", "raw_mean", "Stroop raw mean RT", "raw_rt", "lower", 0, 10000),
    MethodSpec("stroop", "raw_median", "Stroop raw median RT", "raw_rt", "lower", 0, 10000),
    MethodSpec("stroop", "abs_mean_150_2000", "Stroop abs-filtered mean RT", "filtered_rt", "lower", 150, 2000),
    MethodSpec("stroop", "abs_median_150_2000", "Stroop abs-filtered median RT", "filtered_rt", "lower", 150, 2000),
    MethodSpec(
        "stroop",
        "trim3sd_mean_150_2000",
        "Stroop abs+3SD trimmed mean RT",
        "filtered_rt",
        "lower",
        150,
        2000,
        use_relative_trim=True,
    ),
    MethodSpec(
        "stroop",
        "log_mean_150_2000",
        "Stroop abs-filtered log mean RT",
        "log_rt",
        "lower",
        150,
        2000,
        use_log=True,
    ),
    MethodSpec(
        "stroop",
        "ies_150_2000",
        "Stroop inverse efficiency score",
        "ies",
        "lower",
        150,
        2000,
        use_ies=True,
    ),
]


def iter_official_subject_dirs():
    for subject_dir in sorted(ROOT.iterdir(), key=lambda path: path.name):
        if not subject_dir.is_dir():
            continue
        name = subject_dir.name
        if not name.startswith("Subject_"):
            continue
        if name.startswith("Subject_00") or "副本" in name:
            continue
        yield subject_dir


def infer_condition(path: Path) -> str:
    return "exercise" if path.parent.name.lower().endswith("_s") else "rest"


def split_blocks(entries: list[dict]) -> list[list[dict]]:
    blocks: list[list[dict]] = []
    current: list[dict] = []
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


def choose_1back_block(entries: list[dict]) -> tuple[list[dict], list[list[dict]]]:
    blocks = split_blocks(entries)
    exact = [block for block in blocks if len(block) == 51]
    if exact:
        return exact[-1], blocks
    return max(blocks, key=len), blocks


def parse_behavior_jsonl() -> list[dict]:
    sessions: list[dict] = []
    for subject_dir in iter_official_subject_dirs():
        for folder_name in ("behavior", "behavior_s"):
            folder = subject_dir / folder_name
            if not folder.exists():
                continue
            for path in sorted(folder.glob("*.jsonl")):
                meta = {}
                summary = {}
                task_entries: dict[str, list[dict]] = {task: [] for task in TASK_ORDER}
                with path.open("r", encoding="utf-8") as handle:
                    for line in handle:
                        obj = json.loads(line)
                        if obj.get("info") == "meta":
                            meta = obj
                        elif obj.get("info") == "summary":
                            summary = obj
                        elif obj.get("task") in task_entries:
                            task_entries[obj["task"]].append(obj)

                round_num = meta.get("round")
                sessions.append(
                    {
                        "subject": subject_dir.name,
                        "condition": infer_condition(path),
                        "file": path.name,
                        "file_path": str(path),
                        "folder": path.parent.name,
                        "round": round_num,
                        "stage": STAGE_MAP.get(round_num, f"round_{round_num}"),
                        "start_time_ms": meta.get("startTime"),
                        "end_time_ms": meta.get("endTime"),
                        "sp_fatigue_score": summary.get("spFatigueScore"),
                        "task_entries": task_entries,
                    }
                )
    return sorted(sessions, key=lambda row: (row["subject"], row["condition"], row["round"], row["file"]))


def extract_task_trials(session: dict, task: str) -> tuple[pd.DataFrame, dict]:
    entries = session["task_entries"].get(task, [])
    block_count = 1
    if task == "1back":
        selected, blocks = choose_1back_block(entries)
        entries = selected
        block_count = len(blocks)

    rows = []
    for item in entries:
        if task == "pvt":
            is_correct = (not item.get("err")) and item.get("stimT") is not None and isinstance(item.get("rt"), (int, float))
            rows.append(
                {
                    "trial": item.get("trial"),
                    "rt": item.get("rt"),
                    "is_correct": is_correct,
                    "is_error": bool(item.get("err")),
                    "corr": None,
                }
            )
        else:
            corr = item.get("corr")
            is_correct = corr is True and isinstance(item.get("rt"), (int, float))
            rows.append(
                {
                    "trial": item.get("trial"),
                    "rt": item.get("rt"),
                    "is_correct": is_correct,
                    "is_error": corr is False,
                    "corr": corr,
                }
            )

    df = pd.DataFrame(rows)
    if df.empty:
        df = pd.DataFrame(columns=["trial", "rt", "is_correct", "is_error", "corr"])
    audit = {"block_count": block_count, "n_total": int(len(df))}
    return df, audit


def apply_relative_rule(values: pd.Series, winsor: bool) -> pd.Series:
    clean = pd.to_numeric(values, errors="coerce").dropna().astype(float)
    if len(clean) < 3:
        return clean
    mean = float(clean.mean())
    sd = float(clean.std(ddof=1))
    if not np.isfinite(sd) or sd == 0:
        return clean
    low = mean - 3.0 * sd
    high = mean + 3.0 * sd
    if winsor:
        return clean.clip(lower=low, upper=high)
    return clean[(clean >= low) & (clean <= high)]


def compute_method_value(rts: pd.Series, accuracy_pct: float | None, spec: MethodSpec) -> tuple[float, int]:
    base = pd.to_numeric(rts, errors="coerce").dropna().astype(float)
    if spec.method.startswith("raw_"):
        values = base
    else:
        values = base[(base >= spec.abs_low_ms) & (base <= spec.abs_high_ms)]
        if spec.use_relative_trim:
            values = apply_relative_rule(values, winsor=spec.use_winsor)

    retained_n = int(len(values))
    if retained_n == 0:
        return math.nan, 0

    if spec.use_log:
        return float(np.exp(np.log(values).mean())), retained_n
    if spec.use_inverse_speed:
        return float((1000.0 / values).mean()), retained_n
    if spec.use_ies:
        if accuracy_pct is None or not np.isfinite(accuracy_pct) or accuracy_pct <= 0:
            return math.nan, retained_n
        return float(values.mean() / (accuracy_pct / 100.0)), retained_n
    if spec.method.endswith("median") and not spec.use_relative_trim:
        return float(values.median()), retained_n
    if "median" in spec.method:
        return float(values.median()), retained_n
    return float(values.mean()), retained_n


def build_trial_method_rows(sessions: list[dict]) -> tuple[pd.DataFrame, pd.DataFrame]:
    metric_rows: list[dict] = []
    audit_rows: list[dict] = []

    task_specs: dict[str, list[MethodSpec]] = {}
    for spec in METHOD_SPECS:
        task_specs.setdefault(spec.task, []).append(spec)

    for session in sessions:
        for task in TASK_ORDER:
            trials_df, audit = extract_task_trials(session, task)
            correct_rts = pd.to_numeric(trials_df.loc[trials_df["is_correct"], "rt"], errors="coerce").dropna()
            all_rts = pd.to_numeric(trials_df["rt"], errors="coerce").dropna()
            accuracy_pct = None
            if task == "pvt":
                total_n = audit["n_total"]
                accuracy_pct = (len(correct_rts) / total_n * 100.0) if total_n else math.nan
            else:
                scored = trials_df["corr"].isin([True, False]).sum()
                correct = (trials_df["corr"] == True).sum()
                accuracy_pct = (correct / scored * 100.0) if scored else math.nan

            audit_rows.append(
                {
                    "subject": session["subject"],
                    "condition": session["condition"],
                    "round": session["round"],
                    "stage": session["stage"],
                    "task": task,
                    "file": session["file"],
                    "file_path": session["file_path"],
                    "n_total": audit["n_total"],
                    "n_correct": int(len(correct_rts)),
                    "accuracy_pct": accuracy_pct,
                    "block_count": audit["block_count"],
                    "anticipation_lt100_n": int((all_rts < 100).sum()),
                    "fast_lt150_n": int((all_rts < 150).sum()),
                    "rt_ge_500_n": int((correct_rts >= 500).sum()),
                    "rt_ge_1000_n": int((correct_rts >= 1000).sum()),
                    "rt_ge_1500_n": int((correct_rts >= 1500).sum()),
                    "correct_rt_mean_ms": float(correct_rts.mean()) if len(correct_rts) else math.nan,
                    "correct_rt_median_ms": float(correct_rts.median()) if len(correct_rts) else math.nan,
                    "correct_rt_sd_ms": float(correct_rts.std(ddof=1)) if len(correct_rts) > 1 else math.nan,
                }
            )

            for spec in task_specs[task]:
                value, retained_n = compute_method_value(correct_rts, accuracy_pct, spec)
                metric_rows.append(
                    {
                        "subject": session["subject"],
                        "condition": session["condition"],
                        "round": session["round"],
                        "stage": session["stage"],
                        "task": task,
                        "method": spec.method,
                        "metric_label": spec.metric_label,
                        "transform_family": spec.transform_family,
                        "favorable_direction": spec.favorable_direction,
                        "value": value,
                        "retained_n": retained_n,
                        "accuracy_pct": accuracy_pct,
                        "sp_fatigue_score": session["sp_fatigue_score"],
                        "file": session["file"],
                        "file_path": session["file_path"],
                    }
                )

    return pd.DataFrame(metric_rows), pd.DataFrame(audit_rows)


def summarize_stage(metric_df: pd.DataFrame) -> pd.DataFrame:
    rows: list[dict] = []
    for (task, method, condition, stage), group in metric_df.groupby(["task", "method", "condition", "stage"]):
        values = pd.to_numeric(group["value"], errors="coerce").dropna()
        rows.append(
            {
                "task": task,
                "method": method,
                "condition": condition,
                "stage": stage,
                "n": int(len(values)),
                "mean_value": float(values.mean()) if len(values) else math.nan,
                "median_value": float(values.median()) if len(values) else math.nan,
                "sd_value": float(values.std(ddof=1)) if len(values) > 1 else math.nan,
            }
        )
    return pd.DataFrame(rows)


def build_delta_summary(metric_df: pd.DataFrame) -> pd.DataFrame:
    rows: list[dict] = []
    grouped = metric_df.pivot_table(
        index=["subject", "condition", "task", "method", "favorable_direction"],
        columns="stage",
        values="value",
        aggfunc="first",
    ).reset_index()

    for (task, method, direction), group in grouped.groupby(["task", "method", "favorable_direction"]):
        group = group.copy()
        fatigue = pd.to_numeric(group.get("fatigue_2"), errors="coerce") - pd.to_numeric(group.get("baseline"), errors="coerce")
        recovery = pd.to_numeric(group.get("post_intervention"), errors="coerce") - pd.to_numeric(group.get("fatigue_2"), errors="coerce")

        expected_fatigue_positive = direction == "lower"
        expected_recovery_negative = direction == "lower"

        rows.append(
            {
                "task": task,
                "method": method,
                "scope": "all",
                "n_pairs_fatigue": int(fatigue.notna().sum()),
                "n_pairs_recovery": int(recovery.notna().sum()),
                "fatigue_delta_mean": float(fatigue.mean()) if fatigue.notna().any() else math.nan,
                "fatigue_delta_median": float(fatigue.median()) if fatigue.notna().any() else math.nan,
                "fatigue_support_n": int((fatigue > 0).sum()) if expected_fatigue_positive else int((fatigue < 0).sum()),
                "recovery_delta_mean": float(recovery.mean()) if recovery.notna().any() else math.nan,
                "recovery_delta_median": float(recovery.median()) if recovery.notna().any() else math.nan,
                "recovery_support_n": int((recovery < 0).sum()) if expected_recovery_negative else int((recovery > 0).sum()),
                "fatigue_expected_direction": "increase" if expected_fatigue_positive else "decrease",
                "recovery_expected_direction": "decrease" if expected_recovery_negative else "increase",
                "trend_score": math.nan,
            }
        )

        for condition in ["exercise", "rest"]:
            sub = group[group["condition"] == condition]
            fatigue_c = pd.to_numeric(sub.get("fatigue_2"), errors="coerce") - pd.to_numeric(sub.get("baseline"), errors="coerce")
            recovery_c = pd.to_numeric(sub.get("post_intervention"), errors="coerce") - pd.to_numeric(sub.get("fatigue_2"), errors="coerce")
            fatigue_support = int((fatigue_c > 0).sum()) if expected_fatigue_positive else int((fatigue_c < 0).sum())
            recovery_support = int((recovery_c < 0).sum()) if expected_recovery_negative else int((recovery_c > 0).sum())
            rows.append(
                {
                    "task": task,
                    "method": method,
                    "scope": condition,
                    "n_pairs_fatigue": int(fatigue_c.notna().sum()),
                    "n_pairs_recovery": int(recovery_c.notna().sum()),
                    "fatigue_delta_mean": float(fatigue_c.mean()) if fatigue_c.notna().any() else math.nan,
                    "fatigue_delta_median": float(fatigue_c.median()) if fatigue_c.notna().any() else math.nan,
                    "fatigue_support_n": fatigue_support,
                    "recovery_delta_mean": float(recovery_c.mean()) if recovery_c.notna().any() else math.nan,
                    "recovery_delta_median": float(recovery_c.median()) if recovery_c.notna().any() else math.nan,
                    "recovery_support_n": recovery_support,
                    "fatigue_expected_direction": "increase" if expected_fatigue_positive else "decrease",
                    "recovery_expected_direction": "decrease" if expected_recovery_negative else "increase",
                    "trend_score": math.nan,
                }
            )

        exercise = group[group["condition"] == "exercise"].set_index("subject")
        rest = group[group["condition"] == "rest"].set_index("subject")
        paired_subjects = sorted(set(exercise.index) & set(rest.index))
        paired_rows = []
        for subject in paired_subjects:
            ex_r = pd.to_numeric(pd.Series([exercise.loc[subject].get("post_intervention")]), errors="coerce").iloc[0] - pd.to_numeric(
                pd.Series([exercise.loc[subject].get("fatigue_2")]), errors="coerce"
            ).iloc[0]
            rest_r = pd.to_numeric(pd.Series([rest.loc[subject].get("post_intervention")]), errors="coerce").iloc[0] - pd.to_numeric(
                pd.Series([rest.loc[subject].get("fatigue_2")]), errors="coerce"
            ).iloc[0]
            paired_rows.append({"subject": subject, "exercise_minus_rest_recovery": ex_r - rest_r})
        paired_df = pd.DataFrame(paired_rows)
        paired_delta = pd.to_numeric(paired_df.get("exercise_minus_rest_recovery"), errors="coerce")
        paired_support = int((paired_delta < 0).sum()) if expected_recovery_negative else int((paired_delta > 0).sum())
        paired_n = int(paired_delta.notna().sum())

        fatigue_all = pd.to_numeric(group.get("fatigue_2"), errors="coerce") - pd.to_numeric(group.get("baseline"), errors="coerce")
        recovery_ex = pd.to_numeric(exercise.get("post_intervention"), errors="coerce") - pd.to_numeric(exercise.get("fatigue_2"), errors="coerce")
        fatigue_support_prop = (
            ((fatigue_all > 0).sum() if expected_fatigue_positive else (fatigue_all < 0).sum()) / fatigue_all.notna().sum()
            if fatigue_all.notna().sum()
            else math.nan
        )
        recovery_support_prop = (
            ((recovery_ex < 0).sum() if expected_recovery_negative else (recovery_ex > 0).sum()) / recovery_ex.notna().sum()
            if recovery_ex.notna().sum()
            else math.nan
        )
        paired_support_prop = (paired_support / paired_n) if paired_n else math.nan
        trend_score = (
            float(np.nanmean([fatigue_support_prop, recovery_support_prop, paired_support_prop]))
            if not all(np.isnan(x) for x in [fatigue_support_prop, recovery_support_prop, paired_support_prop])
            else math.nan
        )
        rows.append(
            {
                "task": task,
                "method": method,
                "scope": "paired_comparison",
                "n_pairs_fatigue": int(fatigue.notna().sum()),
                "n_pairs_recovery": paired_n,
                "fatigue_delta_mean": float(fatigue.mean()) if fatigue.notna().any() else math.nan,
                "fatigue_delta_median": float(fatigue.median()) if fatigue.notna().any() else math.nan,
                "fatigue_support_n": int((fatigue > 0).sum()) if expected_fatigue_positive else int((fatigue < 0).sum()),
                "recovery_delta_mean": float(paired_delta.mean()) if paired_n else math.nan,
                "recovery_delta_median": float(paired_delta.median()) if paired_n else math.nan,
                "recovery_support_n": paired_support,
                "fatigue_expected_direction": "increase" if expected_fatigue_positive else "decrease",
                "recovery_expected_direction": "exercise_more_recovery" if expected_recovery_negative else "exercise_more_speed_gain",
                "trend_score": trend_score,
            }
        )

    return pd.DataFrame(rows)


def build_influential_subjects(metric_df: pd.DataFrame) -> pd.DataFrame:
    rows: list[dict] = []
    subset = metric_df[metric_df["task"] == "pvt"].copy()
    grouped = subset.pivot_table(
        index=["subject", "condition", "method", "favorable_direction"],
        columns="stage",
        values="value",
        aggfunc="first",
    ).reset_index()

    for (method, direction), group in grouped.groupby(["method", "favorable_direction"]):
        exercise = group[group["condition"] == "exercise"].set_index("subject")
        rest = group[group["condition"] == "rest"].set_index("subject")
        paired_subjects = sorted(set(exercise.index) & set(rest.index))
        full_deltas = []
        for subject in paired_subjects:
            ex_r = exercise.loc[subject, "post_intervention"] - exercise.loc[subject, "fatigue_2"]
            rest_r = rest.loc[subject, "post_intervention"] - rest.loc[subject, "fatigue_2"]
            full_deltas.append(ex_r - rest_r)
        full_mean = float(np.nanmean(full_deltas)) if full_deltas else math.nan

        for subject in paired_subjects:
            reduced = [value for s, value in zip(paired_subjects, full_deltas) if s != subject]
            loo_mean = float(np.nanmean(reduced)) if reduced else math.nan
            rows.append(
                {
                    "task": "pvt",
                    "method": method,
                    "subject": subject,
                    "full_paired_recovery_mean": full_mean,
                    "leave_one_out_mean": loo_mean,
                    "influence_abs": abs(loo_mean - full_mean) if np.isfinite(full_mean) and np.isfinite(loo_mean) else math.nan,
                    "changes_sign": bool(np.sign(full_mean) != np.sign(loo_mean)) if np.isfinite(full_mean) and np.isfinite(loo_mean) else False,
                }
            )
    influential_df = pd.DataFrame(rows)
    if influential_df.empty:
        return influential_df
    return influential_df.sort_values(["task", "method", "influence_abs"], ascending=[True, True, False])


def build_bad_session_flags(audit_df: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for _, row in audit_df.iterrows():
        reasons = []
        if row["task"] == "pvt":
            if row["fast_lt150_n"] >= 2:
                reasons.append("multiple_fast_responses_lt150")
            if row["rt_ge_1000_n"] >= 2:
                reasons.append("multiple_extreme_lapses_ge1000")
            if row["accuracy_pct"] < 90:
                reasons.append("low_pvt_accuracy")
        else:
            if row["accuracy_pct"] < 85:
                reasons.append("low_accuracy")
            if row["correct_rt_median_ms"] > 1200:
                reasons.append("very_slow_median_rt")
            if row["block_count"] > 1:
                reasons.append("repeated_task_block")
        if row["correct_rt_sd_ms"] and np.isfinite(row["correct_rt_sd_ms"]) and row["correct_rt_sd_ms"] > 300:
            reasons.append("high_rt_variability")
        if reasons:
            rows.append(
                {
                    **row.to_dict(),
                    "flag_reason": ";".join(reasons),
                }
            )
    flagged_df = pd.DataFrame(rows)
    if flagged_df.empty:
        return flagged_df
    return flagged_df.sort_values(["task", "stage", "accuracy_pct"])


def fmt(value: float, digits: int = 3) -> str:
    if value is None or not np.isfinite(value):
        return "NA"
    return f"{value:.{digits}f}"


def build_report(delta_df: pd.DataFrame, influential_df: pd.DataFrame, bad_df: pd.DataFrame) -> str:
    lines = ["# RT 处理敏感性报告", ""]
    lines.append("## 结论先行")

    for task in ["pvt", "1back", "stroop"]:
        paired = delta_df[(delta_df["task"] == task) & (delta_df["scope"] == "paired_comparison")].copy()
        paired = paired.sort_values("trend_score", ascending=False)
        if paired.empty:
            continue
        top = paired.iloc[0]
        lines.append(
            f"- `{task}` 最稳的方法是 `{top['method']}`，综合趋势分数 {fmt(top['trend_score'])}。"
        )

    lines.append("")
    lines.append("## 如何判断“方法好不好”")
    lines.append("- 同时看三件事：`R1 -> R3` 是否朝疲劳方向变化、`R3 -> R4` 在运动组是否回到更好方向、配对比较里运动是否比静息更有利。")
    lines.append("- 对 RT 指标，理想方向是 `R1 -> R3` 变慢，`R3 -> R4` 变快，且运动组回落幅度更大。")
    lines.append("- 对 `1/RT` 速度指标，方向相反：疲劳阶段应下降，恢复阶段应回升。")
    lines.append("")

    lines.append("## 方法比较")
    for task in ["pvt", "1back", "stroop"]:
        lines.append(f"### {task}")
        paired = delta_df[(delta_df["task"] == task) & (delta_df["scope"] == "paired_comparison")].copy()
        paired = paired.sort_values("trend_score", ascending=False)
        for _, row in paired.head(4).iterrows():
            lines.append(
                "- "
                + f"`{row['method']}`: fatigue mean {fmt(row['fatigue_delta_mean'])}, "
                + f"paired recovery mean {fmt(row['recovery_delta_mean'])}, "
                + f"fatigue support {int(row['fatigue_support_n'])}/{int(row['n_pairs_fatigue']) if row['n_pairs_fatigue'] else 0}, "
                + f"exercise-favored paired support {int(row['recovery_support_n'])}/{int(row['n_pairs_recovery']) if row['n_pairs_recovery'] else 0}, "
                + f"score {fmt(row['trend_score'])}."
            )
        lines.append("")

    lines.append("## 最影响趋势的被试")
    if influential_df.empty:
        lines.append("- 当前没有形成可报告的 leave-one-out 结果。")
    else:
        top_influential = influential_df.sort_values("influence_abs", ascending=False).head(8)
        for _, row in top_influential.iterrows():
            lines.append(
                "- "
                + f"`{row['method']}` 中 `{row['subject']}` 的影响值最大，完整均值 {fmt(row['full_paired_recovery_mean'])}，"
                + f"剔除后 {fmt(row['leave_one_out_mean'])}，绝对改变量 {fmt(row['influence_abs'])}，"
                + ("会改方向。" if row["changes_sign"] else "不改方向。")
            )
    lines.append("")

    lines.append("## 可疑坏数据")
    if bad_df.empty:
        lines.append("- 当前没有命中预设异常规则的 session。")
    else:
        top_bad = bad_df.head(12)
        for _, row in top_bad.iterrows():
            lines.append(
                "- "
                + f"`{row['subject']} {row['condition']} {row['task']} {row['stage']}`: "
                + f"acc={fmt(row['accuracy_pct'], 1)}%, median={fmt(row['correct_rt_median_ms'], 1)} ms, "
                + f"sd={fmt(row['correct_rt_sd_ms'], 1)} ms, reasons=`{row['flag_reason']}`."
            )
    lines.append("")

    lines.append("## 建议口径")
    lines.append("- `PVT` 优先用绝对阈值清洗后的 `median RT` 或 `log mean RT`，因为它们最能压住长尾 lapse，同时保留疲劳和恢复趋势。")
    lines.append("- `1-back` 和 `Stroop` 不建议只看 raw mean RT；更稳的是 `median RT` 或带准确率惩罚的 `IES`。")
    lines.append("- 对论文主结论，建议把 `PVT` 作为主行为证据，再把 `1-back`/`Stroop` 作为趋势支持。")
    lines.append("- 对明显崩坏的 session，不要直接静默删除，建议先在审计表中说明，再做敏感性分析展示“含/不含该 session”结果是否改变方向。")
    lines.append("")

    return "\n".join(lines)


def main() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    REPORT_DIR.mkdir(parents=True, exist_ok=True)

    sessions = parse_behavior_jsonl()
    metric_df, audit_df = build_trial_method_rows(sessions)
    stage_df = summarize_stage(metric_df)
    delta_df = build_delta_summary(metric_df)
    influential_df = build_influential_subjects(metric_df)
    bad_df = build_bad_session_flags(audit_df)

    metric_df.to_csv(DATA_DIR / "rt_method_session_metrics.csv", index=False, encoding="utf-8-sig")
    stage_df.to_csv(DATA_DIR / "rt_method_stage_summary.csv", index=False, encoding="utf-8-sig")
    delta_df.to_csv(DATA_DIR / "rt_method_delta_summary.csv", index=False, encoding="utf-8-sig")
    audit_df.to_csv(DATA_DIR / "rt_session_trial_audit.csv", index=False, encoding="utf-8-sig")
    influential_df.to_csv(DATA_DIR / "rt_influential_subjects.csv", index=False, encoding="utf-8-sig")
    bad_df.to_csv(DATA_DIR / "rt_flagged_sessions.csv", index=False, encoding="utf-8-sig")
    (REPORT_DIR / "rt_processing_sensitivity_report.md").write_text(
        build_report(delta_df, influential_df, bad_df),
        encoding="utf-8",
    )

    print(f"Sessions parsed: {len(sessions)}")
    print(f"Method rows written: {len(metric_df)}")
    print(f"Flagged sessions: {len(bad_df)}")
    print(f"Outputs written under: {DATA_DIR}")


if __name__ == "__main__":
    main()
