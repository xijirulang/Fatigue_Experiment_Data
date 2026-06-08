from __future__ import annotations

from pathlib import Path

import pandas as pd


ROOT = Path(r"D:\27004\Fatigue_Experiment_Data")
FEATURES_DIR = ROOT / "Analysis" / "eeg_v1" / "features_v1"
SESSION_FEATURES_CSV = FEATURES_DIR / "eeg_v1_session_features.csv"
OUT_SUBJECT_CSV = FEATURES_DIR / "eeg_v1_paired_subject_deltas.csv"
OUT_GROUP_CSV = FEATURES_DIR / "eeg_v1_paired_group_summary.csv"
OUT_MD = FEATURES_DIR / "eeg_v1_paired_summary.md"


def main():
    df = pd.read_csv(SESSION_FEATURES_CSV)
    df = df[df["filter_profile"] == "main"].copy()

    rest_subjects = set(df.loc[df["condition"] == "rest", "subject"])
    exercise_subjects = set(df.loc[df["condition"] == "exercise", "subject"])
    paired_subjects = sorted(rest_subjects & exercise_subjects)

    paired_df = df[df["subject"].isin(paired_subjects)].copy()
    paired_df = paired_df[
        [
            "subject",
            "condition",
            "roi_name",
            "feature_name",
            "clean_epoch_count",
            "feature_mean",
            "feature_std",
        ]
    ]

    pivot = (
        paired_df.pivot_table(
            index=["subject", "roi_name", "feature_name"],
            columns="condition",
            values=["feature_mean", "feature_std", "clean_epoch_count"],
            aggfunc="first",
        )
        .sort_index()
        .reset_index()
    )
    pivot.columns = [
        "_".join(col).strip("_") if isinstance(col, tuple) else col for col in pivot.columns
    ]

    pivot["exercise_minus_rest"] = pivot["feature_mean_exercise"] - pivot["feature_mean_rest"]
    pivot["direction"] = pivot["exercise_minus_rest"].map(
        lambda value: "exercise_higher" if value > 0 else "exercise_lower"
    )
    pivot.to_csv(OUT_SUBJECT_CSV, index=False, encoding="utf-8-sig")

    group = (
        pivot.groupby(["roi_name", "feature_name"], as_index=False)
        .agg(
            paired_n=("subject", "nunique"),
            rest_mean=("feature_mean_rest", "mean"),
            exercise_mean=("feature_mean_exercise", "mean"),
            delta_mean=("exercise_minus_rest", "mean"),
            delta_std=("exercise_minus_rest", "std"),
            exercise_higher_n=("direction", lambda s: int((s == "exercise_higher").sum())),
            exercise_lower_n=("direction", lambda s: int((s == "exercise_lower").sum())),
        )
        .sort_values(["roi_name", "feature_name"])
    )
    group.to_csv(OUT_GROUP_CSV, index=False, encoding="utf-8-sig")

    lines = []
    lines.append("# EEG V1 Paired Summary")
    lines.append("")
    lines.append("## Scope")
    lines.append("")
    lines.append("- Source: `eeg_v1_session_features.csv`")
    lines.append("- Filter profile: `main (1-40 Hz)`")
    lines.append("- Condition pairing rule: same subject has both `rest` and `exercise` session features")
    lines.append(f"- Paired subjects ({len(paired_subjects)}): {', '.join(paired_subjects)}")
    lines.append("- This is a descriptive pilot summary only; no inferential statistics are applied here.")
    lines.append("")
    lines.append("## Group Direction")
    lines.append("")
    lines.append("| ROI | Feature | N | Rest mean | Exercise mean | Exercise-Rest | Higher in exercise | Lower in exercise |")
    lines.append("| --- | --- | --- | --- | --- | --- | --- | --- |")
    for row in group.itertuples(index=False):
        lines.append(
            f"| {row.roi_name} | {row.feature_name} | {row.paired_n} | "
            f"{row.rest_mean:.6f} | {row.exercise_mean:.6f} | {row.delta_mean:.6f} | "
            f"{row.exercise_higher_n} | {row.exercise_lower_n} |"
        )

    lines.append("")
    lines.append("## Notes")
    lines.append("")
    lines.append("- Positive `Exercise-Rest` means the feature is higher in exercise.")
    lines.append("- Negative `Exercise-Rest` means the feature is lower in exercise.")
    lines.append("- Unpaired sessions are excluded from this summary.")

    OUT_MD.write_text("\n".join(lines), encoding="utf-8-sig")

    print(f"Paired subjects: {paired_subjects}")
    print(f"Subject delta rows: {len(pivot)}")
    print(f"Group summary rows: {len(group)}")
    print(f"Outputs written to: {FEATURES_DIR}")


if __name__ == "__main__":
    main()

