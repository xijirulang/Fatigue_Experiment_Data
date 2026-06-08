"""合并 EEG、行为和面部 summary，形成多模态恢复建模表。

这个脚本依赖：
1. 01_build_recovery_model_dataset.py
2. 04_aggregate_vision_recovery_window_features.py
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd


SCRIPT_DIR = Path(__file__).resolve().parent
RECOVERY_DATASET_CSV = SCRIPT_DIR / "recovery_model_dataset.csv"
VISION_FEATURES_CSV = SCRIPT_DIR / "vision_recovery_window_features.csv"
OUTPUT_CSV = SCRIPT_DIR / "multimodal_recovery_dataset.csv"


def main() -> None:
    recovery_df = pd.read_csv(RECOVERY_DATASET_CSV)
    vision_df = pd.read_csv(VISION_FEATURES_CSV)

    merged = recovery_df.merge(
        vision_df,
        on=["subject", "condition", "window_name"],
        how="left",
    )
    merged = merged.sort_values(["subject", "condition"]).reset_index(drop=True)
    merged.to_csv(OUTPUT_CSV, index=False, encoding="utf-8-sig")

    print(f"已生成多模态恢复建模表：{OUTPUT_CSV}")
    print(f"样本数：{len(merged)}")


if __name__ == "__main__":
    main()
