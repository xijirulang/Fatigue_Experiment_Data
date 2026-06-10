# 实验与结果推进协议

## 数据来源

优先使用已生成的轻量级汇总表：
- `Analysis/02_entropy_paper/data/sample_entropy_behavior_stage_context.csv`
- `Analysis/02_entropy_paper/data/sample_entropy_recovery_window_summary.csv`
- `Analysis/02_entropy_paper/data/sample_entropy_recovery_paired_direction_summary.csv`
- `Analysis/02_entropy_paper/data/sample_entropy_recovery_epoch_trend_summary.csv`

未经用户明确批准，不重新批量读取原始 `.eeg`、`.xls`、`.xlsx`。

## 主分析

### 行为层

主指标：
- `PVT median RT`
- 重点比较疲劳末期到恢复后的变化，即 `R3 -> R4` 或对应阶段恢复量。

支持指标：
- `1-back RT`
- `Stroop RT`

谨慎指标：
- 主观疲劳 `SP` 可证明疲劳诱发，但不宜作为运动优于静息的主证据。
- 多数准确率指标可能存在天花板效应，不宜作为核心证据。

### EEG 层

主指标：
- `parieto_occipital sample_entropy`

主比较：
- 恢复窗口中 exercise vs rest 的样本熵差异。

辅助比较：
- central、frontal、midline 作为 ROI 对照。
- 配对方向检查用于补充个体一致性。
- epoch slope 用于检查恢复窗口内趋势，但不作为主结论。

### 功率谱辅助层

辅助指标：
- theta、alpha、beta 等常用 EEG 频段功率。
- 可根据结果考虑 theta/beta、(theta+alpha)/beta 等疲劳相关功率比。

分析目的：
- 不把功率谱作为第一篇小论文的主创新点。
- 用功率谱帮助解释样本熵差异可能对应的觉醒、注意或皮层激活变化。
- 如果功率谱结果不稳定，则只作为探索性结果或讨论边界。

## 统计策略

当前样本量较小，推荐采用保守报告：
- 均值和标准差。
- 中位数。
- 效应量。
- 置信区间。
- 配对方向计数。
- 小样本统计检验作为辅助，不把 p 值作为唯一判断依据。

如果配对样本不足：
- 主文使用描述性和方向性证据。
- 讨论中明确“初步证据”和“需要扩大样本”。

## 稳健性分析

优先级从高到低：
1. 行为恢复量按条件重新汇总。
2. 主 EEG 指标增加置信区间和效应量。
3. ROI 对照，确认结果是否主要集中在枕顶区。
4. 参数敏感性分析：`r=0.15σ/0.2σ/0.25σ`，如需读取原始 EEG 则先获得批准。
5. 若结果允许，再考虑频段 SampEn；否则不把频段作为第一篇主线。

## 允许的结论

- 模拟空管任务后出现疲劳诱发和恢复趋势。
- 中等强度有氧运动可能改变模拟空管任务后认知疲劳恢复过程中的 EEG 神经动态复杂度。
- 样本熵是疲劳恢复状态评估的候选 EEG 复杂度表征指标。
- 功率谱可以作为辅助解释，帮助理解复杂度变化可能涉及的频段活动。

## 禁止的结论

- 运动干预已经被证明显著优于静息。
- 样本熵可以单独判断疲劳程度。
- 样本熵越高一定代表越不疲劳。
- 当前结果已经揭示完整脑网络机制。
- 深度学习或图论模型已经被本研究验证。
- 功率谱结果可以替代行为和样本熵成为主结论。
