# 阶段样本熵结果表设计

| 表格 | 用途 | 行 | 指标 | 数据来源 | 写作角色 |
|---|---|---|---|---|---|
| Table 1 被试与数据可用性 | 说明纳入样本、阶段覆盖和计划 epoch 数 | subject-condition | R1/R2/R3 可用性、计划 epoch 数、行为 R3-R1 变化 | `stage_entropy_expansion_subject_condition_summary.csv` | 方法与样本说明 |
| Table 1b 正式 EEG 样本行为验证 | 说明正式 EEG 纳入样本中的疲劳诱导是否成立 | condition × metric 或 all × metric | S-P、PVT、1-back、Stroop 的 R3-R1 均值、95% CI、方向计数、检验结果 | `stage_sample_entropy_formal_behavior_delta_summary.csv` | 行为疲劳诱导证据 |
| Table 2 EEG 预处理质量控制 | 报告计划 epoch、clean epoch 和剔除原因 | condition × stage × ROI 或 subject-condition 汇总 | planned epoch、clean epoch、坏通道数、剔除原因 | `*_epoch_features.csv`、`*_session_features.csv` | 证明结果不是黑箱处理 |
| Table 3 阶段样本熵描述统计 | 展示 R1、R2、R3 样本熵轨迹 | condition × stage × ROI | n、mean、SD、median、clean epoch 数 | `*_group_stage_summary.csv` | 主结果表 |
| Table 4 R1-R3 样本熵变化统计 | 检验疲劳诱导前后复杂度变化 | ROI 或 condition × ROI | R3-R1 均值、95% CI、方向计数、dz、Wilcoxon p、符号检验 p | `*_stat_stage_change.csv` | 主结论依据 |
| Table 5 条件比较探索结果 | 判断运动/静息是否可能调节变化 | ROI × metric × comparison_type | exercise-rest 均值差、效应量、主检验 p、稳健检验 p | `*_stat_condition_exploratory.csv` | 扩展结果，不作强结论 |
| Table 6 行为-脑电关联 | 检查样本熵变化是否与行为疲劳变化相关 | ROI × entropy metric × behavior metric | Pearson r、Spearman r、p、n | `*_stat_behavior_entropy_association.csv` | 机制解释补充 |

## 表格使用原则

正文主表优先保留 Table 1、Table 3 和 Table 4。若篇幅有限，Table 2、Table 5 和 Table 6 可放入附录或补充材料。任何表格都不能把 epoch 当作独立被试报告样本量；样本量以 subject-condition 或配对被试数为准。

统计表中的 p 值必须配合效应量、置信区间和方向计数解释。若某个 ROI 只有 p 值接近显著但方向计数不稳定，不应作为核心发现。
