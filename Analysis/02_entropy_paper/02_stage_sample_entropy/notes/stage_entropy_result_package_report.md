# 阶段样本熵结果打包报告

## 输入前缀

`stage_sample_entropy_formal_v2`

## 已生成文件

- `tables\table1_subject_condition_availability.csv`
- `tables\table1b_formal_sample_behavior_validation.csv`
- `tables\table2_epoch_quality_control.csv`
- `tables\table3_stage_entropy_descriptives.csv`
- `tables\table4_r1_r3_entropy_change.csv`
- `tables\table5_condition_exploratory.csv`
- `tables\table6_behavior_entropy_association.csv`
- `figures\data\figure3_stage_entropy_trajectory_data.csv`
- `figures\data\figure4_r3_minus_r1_distribution_data.csv`
- `figures\data\figure5_behavior_entropy_scatter_data.csv`

## 暂缺输入

- 无缺失的正式结果输入。

## 使用说明

如果正式 EEG 提取尚未执行，本脚本只会生成样本纳入表和等待状态报告。正式提取完成后重新运行本脚本，即可生成主表、补充表和主图数据文件。
