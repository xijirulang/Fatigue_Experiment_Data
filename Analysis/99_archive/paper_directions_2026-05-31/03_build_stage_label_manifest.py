"""生成分阶段建模清单。

这个脚本不读取原始 EEG，只利用 behavior 阶段时间戳，
为后续的 R1/R2/R3/R4 认知负荷分类准备一个窗口和标签清单。
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd


SCRIPT_DIR = Path(__file__).resolve().parent
ROOT_DIR = SCRIPT_DIR.parents[1]
ANALYSIS_DIR = ROOT_DIR / "Analysis"

BEHAVIOR_METRICS_CSV = ANALYSIS_DIR / "01_behavior" / "data" / "behavior_session_metrics.csv"
OUTPUT_CSV = SCRIPT_DIR / "stage_label_manifest.csv"
OUTPUT_MD = SCRIPT_DIR / "stage_label_manifest_summary.md"


def make_binary_fatigue_label(stage: str) -> str:
    """把四阶段映射成更粗粒度的疲劳状态。"""
    if stage == "baseline":
        return "low_load"
    if stage in {"fatigue_1", "fatigue_2"}:
        return "fatigue"
    return "post_intervention"


def main() -> None:
    df = pd.read_csv(BEHAVIOR_METRICS_CSV)
    manifest = df[
        [
            "subject",
            "condition",
            "round",
            "stage",
            "file",
            "start_time_ms",
            "end_time_ms",
            "sp_fatigue_score",
            "pvt_rt_median_ms",
            "nback_rt_median_ms",
            "stroop_rt_median_ms",
        ]
    ].copy()

    manifest["stage_label_4class"] = manifest["stage"]
    manifest["stage_label_3class"] = manifest["stage"].map(make_binary_fatigue_label)
    manifest["suggested_eeg_window_name"] = manifest["stage"].map(
        {
            "baseline": "R1_behavior_window",
            "fatigue_1": "R2_behavior_window",
            "fatigue_2": "R3_behavior_window",
            "post_intervention": "R4_behavior_window",
        }
    )
    manifest["modeling_note"] = manifest["stage"].map(
        {
            "baseline": "适合做低负荷/基线类",
            "fatigue_1": "适合做中等疲劳类",
            "fatigue_2": "适合做高疲劳类",
            "post_intervention": "适合做恢复后类别",
        }
    )

    manifest = manifest.sort_values(["subject", "condition", "round"]).reset_index(drop=True)
    manifest.to_csv(OUTPUT_CSV, index=False, encoding="utf-8-sig")

    summary = []
    summary.append("# 分阶段建模清单摘要")
    summary.append("")
    summary.append(f"- 总 session 数：{len(manifest)}")
    summary.append(f"- 被试数：{manifest['subject'].nunique()}")
    summary.append(f"- 条件数：{manifest['condition'].nunique()}")
    summary.append("")
    summary.append("## 各阶段数量")
    for stage, count in manifest["stage"].value_counts().sort_index().items():
        summary.append(f"- {stage}: {count}")
    summary.append("")
    summary.append("## 建议")
    summary.append("- 该清单可直接作为后续 R1/R2/R3/R4 EEG 窗口特征补提取的主索引。")
    summary.append("- 当前已有 EEG 特征仅覆盖恢复窗口，因此阶段分类论文仍需补提对应窗口。")
    OUTPUT_MD.write_text("\n".join(summary), encoding="utf-8")

    print(f"已生成阶段标签清单：{OUTPUT_CSV}")
    print(f"已生成摘要：{OUTPUT_MD}")


if __name__ == "__main__":
    main()

