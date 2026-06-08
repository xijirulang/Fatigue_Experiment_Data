# EEG ICA 敏感性分析试运行说明

## 分析目的

- 本目录用于评估眼动/眨眼伪迹是否可能影响当前 EEG 频谱结果，尤其是前额 `theta/beta`。
- ICA 结果只作为敏感性分析，不覆盖主分析、不修改原始 BrainVision 文件。
- 原始 `.eeg`、`.vhdr`、`.vmrk` 均只读；本脚本只新增 CSV 和图片报告。

## 纳入 session

- Subject_04fy+ / rest
- Subject_04fy+ / exercise
- Subject_11gzc+ / rest
- Subject_11gzc+ / exercise

## 自动标记规则

- 由于当前数据没有独立 EOG 通道，本脚本使用 `Fp1/Fp2` 平均信号作为眼动 proxy。
- 若 ICA source 与 Fp proxy 相关较高，且成分空间权重集中在前额，则标记为疑似眼动成分。
- 为避免过度清洗，每个 session 最多自动剔除 2 个疑似眼动成分。
- 该流程适合做敏感性分析；正式报告前仍建议人工查看 component topomap。

## 自动剔除成分

- Subject_04fy+ / exercise: component 1, 7
- Subject_04fy+ / rest: component 1, 3
- Subject_11gzc+ / exercise: component 2, 7
- Subject_11gzc+ / rest: component 1, 2

## 前额 theta/beta 的 ICA 前后变化

- Subject_04fy+ / rest: pre=3.4976, post=1.5453, change=-1.9524
- Subject_04fy+ / exercise: pre=1.5959, post=1.0327, change=-0.5632
- Subject_11gzc+ / rest: pre=1.4040, post=0.7682, change=-0.6357
- Subject_11gzc+ / exercise: pre=1.1660, post=1.0042, change=-0.1618

## theta/beta 的 exercise-rest 差异是否保留

- Subject_04fy+ / central: pre_delta=-0.9254, post_delta=-0.3146, exercise_lower -> exercise_lower
- Subject_04fy+ / frontal: pre_delta=-1.9017, post_delta=-0.5126, exercise_lower -> exercise_lower
- Subject_04fy+ / midline: pre_delta=-1.1530, post_delta=-0.8128, exercise_lower -> exercise_lower
- Subject_04fy+ / parieto_occipital: pre_delta=-1.7945, post_delta=-0.7950, exercise_lower -> exercise_lower
- Subject_11gzc+ / central: pre_delta=0.3719, post_delta=0.4209, exercise_higher -> exercise_higher
- Subject_11gzc+ / frontal: pre_delta=-0.2380, post_delta=0.2359, exercise_lower -> exercise_higher
- Subject_11gzc+ / midline: pre_delta=-0.0394, post_delta=0.1059, exercise_lower -> exercise_higher
- Subject_11gzc+ / parieto_occipital: pre_delta=-0.2599, post_delta=0.0497, exercise_lower -> exercise_higher

## 输出文件

- `ica_exclusion_log.csv`：每个 ICA 成分的眼动 proxy 相关、前额权重比例和最终剔除状态。
- `ica_vs_noica_core_features.csv`：ICA 前后核心 ROI 频谱指标对比。
- `ica_vs_noica_paired_deltas.csv`：ICA 前后 subject 内 `exercise - rest` 差异对比。
- `ica_component_reports/`：每个 session 的 ICA component topomap，红框/标记成分需人工复核。

## 解释边界

- 没有 EOG 通道时，自动 ICA 眼动识别不是金标准。
- 如果 ICA 后核心方向保持，说明主结果不太可能完全由眼动伪迹驱动。
- 如果 ICA 后前额指标大幅改变，应在论文中弱化前额解释，优先强调后部 ROI 或把 ICA 版作为主要敏感性结果。