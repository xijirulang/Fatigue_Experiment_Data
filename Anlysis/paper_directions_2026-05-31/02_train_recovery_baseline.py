"""训练恢复效果基线模型。

脚本优先做两个小任务：
1. 用 EEG 特征区分 exercise / rest
2. 用 EEG 特征预测是否属于客观恢复响应者

由于样本很小，结果只用于方法可行性判断，不作为正式结论。
"""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, balanced_accuracy_score, f1_score
from sklearn.model_selection import LeaveOneGroupOut
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler


SCRIPT_DIR = Path(__file__).resolve().parent
DATASET_CSV = SCRIPT_DIR / "recovery_model_dataset.csv"
OUTPUT_JSON = SCRIPT_DIR / "recovery_baseline_metrics.json"


def evaluate_binary_task(df: pd.DataFrame, target: str, paired_only: bool = False) -> dict:
    """按留一被试法评估一个二分类任务。"""
    work_df = df.copy()
    if paired_only:
        counts = work_df.groupby("subject")["condition"].nunique()
        paired_subjects = counts[counts >= 2].index
        work_df = work_df[work_df["subject"].isin(paired_subjects)].copy()

    feature_cols = [c for c in work_df.columns if c.startswith(("eeg_", "entropy_")) and c.endswith(("_mean", "_std"))]
    work_df = work_df.dropna(subset=[target]).copy()

    if len(work_df) < 6:
        return {"status": "skipped", "reason": "样本数过少"}
    if work_df[target].nunique() < 2:
        return {"status": "skipped", "reason": "标签只有单一类别"}
    if work_df["subject"].nunique() < 3:
        return {"status": "skipped", "reason": "可用于 LOSO 的被试数不足"}

    X = work_df[feature_cols]
    y = work_df[target].astype(int)
    groups = work_df["subject"]

    model = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="median")),
            ("scaler", StandardScaler()),
            ("clf", LogisticRegression(max_iter=2000, class_weight="balanced")),
        ]
    )

    logo = LeaveOneGroupOut()
    y_true = []
    y_pred = []
    folds = []

    for fold_index, (train_idx, test_idx) in enumerate(logo.split(X, y, groups=groups), start=1):
        X_train = X.iloc[train_idx]
        X_test = X.iloc[test_idx]
        y_train = y.iloc[train_idx]
        y_test = y.iloc[test_idx]

        if y_train.nunique() < 2:
            continue

        model.fit(X_train, y_train)
        preds = model.predict(X_test)

        y_true.extend(y_test.tolist())
        y_pred.extend(preds.tolist())
        folds.append(
            {
                "fold": fold_index,
                "test_subjects": sorted(work_df.iloc[test_idx]["subject"].unique().tolist()),
                "n_test": int(len(test_idx)),
            }
        )

    if len(y_true) == 0:
        return {"status": "skipped", "reason": "各折训练集类别不完整"}

    return {
        "status": "ok",
        "n_samples": int(len(work_df)),
        "n_subjects": int(work_df["subject"].nunique()),
        "accuracy": round(float(accuracy_score(y_true, y_pred)), 4),
        "balanced_accuracy": round(float(balanced_accuracy_score(y_true, y_pred)), 4),
        "f1": round(float(f1_score(y_true, y_pred)), 4),
        "folds": folds,
    }


def main() -> None:
    if not DATASET_CSV.exists():
        raise FileNotFoundError(f"未找到数据集，请先运行：{DATASET_CSV.name}")

    df = pd.read_csv(DATASET_CSV)

    results = {
        "condition_classifier_paired_only": evaluate_binary_task(df, "condition_label", paired_only=True),
        "objective_recovery_responder": evaluate_binary_task(df, "objective_recovery_responder", paired_only=False),
        "pvt_recovered": evaluate_binary_task(df, "pvt_recovered", paired_only=False),
        "nback_recovered": evaluate_binary_task(df, "nback_recovered", paired_only=False),
        "stroop_recovered": evaluate_binary_task(df, "stroop_recovered", paired_only=False),
    }

    OUTPUT_JSON.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"已输出基线模型结果：{OUTPUT_JSON}")


if __name__ == "__main__":
    main()
