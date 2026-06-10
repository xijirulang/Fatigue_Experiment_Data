# 表格方案

## Table 1：被试与数据可用性

Purpose：说明纳入分析的被试、条件、行为数据和 EEG 数据可用性。

Rows：按 condition 或 subject 汇总。

Metrics：subject_n、session_rows、clean_epoch_total、缺失情况。

Data source：
- `sample_entropy_recovery_window_summary.csv`
- 审计表或后续生成的数据可用性表。

Replacement owner：样本熵论文分析脚本。

## Table 2：行为疲劳诱发和恢复指标

Purpose：证明任务诱发疲劳，并展示恢复趋势。

Rows：baseline、fatigue_1、fatigue_2、post_intervention；后续应增加 exercise/rest 条件分组恢复量。

Metrics：SP、PVT median RT、1-back median RT、Stroop median RT。

Data source：
- `sample_entropy_behavior_stage_context.csv`
- 后续行为分组恢复量表。
- `paper_behavior_stage_summary.csv`
- `paper_behavior_recovery_summary.csv`

Replacement owner：行为分析脚本。

## Table 3：恢复窗口 EEG SampEn 主结果

Purpose：报告 exercise vs rest 在不同 ROI 的恢复窗口样本熵。

Rows：central、frontal、midline、parieto_occipital。

Metrics：condition、subject_n、mean、sd、median、effect size、confidence interval。

Data source：
- `sample_entropy_recovery_window_summary.csv`
- `paper_eeg_sample_entropy_main_results.csv`

Replacement owner：样本熵分析脚本。

## Table 4：配对方向和稳健性检查

Purpose：说明配对子样本方向一致性和参数 / ROI 稳健性。

Rows：ROI 或参数组合。

Metrics：paired_n、exercise_minus_rest_mean、exercise_higher_n、exercise_lower_n。

Data source：
- `sample_entropy_recovery_paired_direction_summary.csv`
- 后续参数敏感性结果。

Replacement owner：样本熵分析脚本。

## Table 5：功率谱辅助解释结果

Purpose：辅助解释样本熵变化可能涉及的频段活动变化。

Rows：ROI 与 feature_name 组合。

Metrics：rest_mean、exercise_mean、exercise_minus_rest_mean、95% CI、paired p、paired dz、direction count。

Data source：
- `Analysis/eeg_v1/features_v1/eeg_v1_paired_group_summary.csv`
- `paper_eeg_power_auxiliary_results.csv`

Replacement owner：结果包生成脚本。

注意：本表仅作为辅助解释，不作为第一篇小论文主创新。

## 表格使用原则

- 不创建无法支撑论文主张的表格。
- 小样本结果优先报告效应量、置信区间和方向一致性。
- 如果表格经过人工整理，必须记录来源和整理规则。
