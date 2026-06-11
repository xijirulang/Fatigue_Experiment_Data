# 正式 EEG 纳入样本的行为疲劳验证

## 样本范围

本文件使用 `stage_sample_entropy_formal_v2_epoch_plan.csv` 中的 subject-condition 作为纳入范围，只读取已有行为汇总表，不读取原始行为文件或 EEG。

- subject-condition 总数：28
- exercise：17
- rest：11
- scipy 状态：可用

## 关键 R3-R1 行为变化

- PVT median RT (ms)：n=28，R3-R1 均值=16.679，95% CI [7.487, 25.871]，上升 19/28，Wilcoxon p=0.0009
- S-P fatigue score：n=28，R3-R1 均值=2.464，95% CI [2.036, 2.893]，上升 27/28，Wilcoxon p=0.0000

## 写作口径

若 S-P 疲劳评分 R3-R1 总体上升，且 PVT 中位反应时 R3-R1 总体变慢，可以写为：正式 EEG 纳入样本中，连续模拟空管任务仍表现出主观疲劳升高和持续注意表现下降，支持疲劳诱导成立。

若 PVT 方向不稳定，仍可用主观疲劳作为诱导证据，但需要把持续注意结果写成“部分支持”或“趋势不完全一致”。不能把非正式样本的行为结果直接挪用到正式 EEG 分析样本上。
