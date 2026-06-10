"""生成连接度分析候选清单。

该脚本不读取原始 EEG，只根据现有 session plan 和完成度审计，
筛出后续最值得做功能连接/图模型的 subject-condition 组合。
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd


SCRIPT_DIR = Path(__file__).resolve().parent
ROOT_DIR = SCRIPT_DIR.parents[1]
ANALYSIS_DIR = ROOT_DIR / "Analysis"

SESSION_PLAN_CSV = ANALYSIS_DIR / "eeg_v1" / "eeg_v1_session_plan.csv"
AUDIT_CSV = ANALYSIS_DIR / "00_audit" / "reports" / "subject_completion_overview.csv"
OUTPUT_CSV = SCRIPT_DIR / "connectivity_candidate_manifest.csv"
OUTPUT_MD = SCRIPT_DIR / "connectivity_candidate_manifest.md"


def assign_priority(subject: str, condition_count: int, status_set: set[str]) -> str:
    """给后续连接分析排优先级。"""
    if condition_count >= 2 and status_set == {"ready_main"}:
        return "highest"
    if condition_count >= 2 and "ready_main" in status_set:
        return "medium"
    return "low"


def main() -> None:
    session_df = pd.read_csv(SESSION_PLAN_CSV)
    audit_df = pd.read_csv(AUDIT_CSV)

    usable = session_df[session_df["session_status"].isin(["ready_main", "ready_sensitivity"])].copy()
    summary = (
        usable.groupby("subject")
        .agg(
            condition_count=("condition", "nunique"),
            status_list=("session_status", lambda x: sorted(set(x))),
            overlap_files=("overlap_files", lambda x: " | ".join(sorted(set(map(str, x))))),
            mean_coverage=("coverage_ratio", "mean"),
        )
        .reset_index()
    )

    summary["connectivity_priority"] = summary.apply(
        lambda row: assign_priority(row["subject"], int(row["condition_count"]), set(row["status_list"])),
        axis=1,
    )

    merged = summary.merge(audit_df, on="subject", how="left", suffixes=("", "_audit"))
    merged = merged.sort_values(["connectivity_priority", "subject"], ascending=[True, True]).reset_index(drop=True)
    merged.to_csv(OUTPUT_CSV, index=False, encoding="utf-8-sig")

    lines = []
    lines.append("# 连接度分析候选清单")
    lines.append("")
    lines.append("## 最高优先级")
    for _, row in merged[merged["connectivity_priority"] == "highest"].iterrows():
        lines.append(
            f"- {row['subject']}: 双条件均可进入主分析，平均覆盖率 {row['mean_coverage']:.3f}，建议后续优先做连接度分析。"
        )
    lines.append("")
    lines.append("## 中等优先级")
    for _, row in merged[merged["connectivity_priority"] == "medium"].iterrows():
        lines.append(
            f"- {row['subject']}: 已形成双条件，但至少一侧需要敏感性分析或后续核查。"
        )
    lines.append("")
    lines.append("## 说明")
    lines.append("- 本清单只做后续连接分析排队，不代表已可直接读原始 EEG。")
    lines.append("- 若要正式做功能连接/图模型，仍需先获得原始 `.eeg` 读取许可。")
    OUTPUT_MD.write_text("\n".join(lines), encoding="utf-8")

    print(f"已生成连接度候选清单：{OUTPUT_CSV}")
    print(f"已生成说明文档：{OUTPUT_MD}")


if __name__ == "__main__":
    main()

