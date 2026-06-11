# 方法与实验证据对应表

| 论文主张 | 方法模块 | 对应实验/分析 | 输出文件 | 允许写法 | 证据状态 |
|---|---|---|---|---|---|
| 模拟空管任务能够诱发认知疲劳 | 同样本行为阶段汇总 | 正式 EEG 纳入样本中 R1 到 R3 的 S-P 疲劳评分和 PVT 中位反应时变化 | `02_stage_sample_entropy/data/stage_sample_entropy_formal_behavior_delta_summary.csv` | 主观疲劳和持续注意指标支持疲劳诱导成立 | 已完成；1-back 与 Stroop 不作为主疲劳证据 |
| 样本熵可表征疲劳相关 EEG 动态复杂度变化 | 阶段样本熵提取 | R1/R2/R3 ROI 样本熵轨迹、R3-R1 变化量、方向计数 | `02_stage_sample_entropy/data/*_session_features.csv`、`*_trend_summary.csv` | 样本熵反映疲劳诱导过程中的脑电复杂度变化 | 已有 pilot，正式全样本待用户批准读取计划 EEG |
| 模拟空管疲劳的样本熵模式可能不同于疲劳驾驶 | 文献对比 + 本研究阶段趋势 | 本研究 R1-R3 趋势与疲劳驾驶样本熵下降文献进行边界化对比 | `03_driving_vs_atc_literature/notes/sample_entropy_literature_notes.md` | 任务情境可能影响样本熵方向 | 文献笔记已有，正式引用仍需核验 |
| 运动/静息可能调节恢复窗口复杂度 | 恢复扩展分析 | R3 到 R4 或恢复窗口 ROI 样本熵比较 | `04_recovery_extension/data/*`、`04_recovery_extension/tables/*` | 作为恢复状态扩展证据 | 已有结果，非本文主创新点 |
| 条件差异不是主证据 | 统计计划约束 | 非配对与配对子样本条件比较分开报告 | `02_stage_sample_entropy/data/*_stat_condition_exploratory.csv` | 条件比较为探索性 | 脚本已准备，正式 EEG 结果待提取 |
| 样本熵不能单独线性衡量疲劳程度 | 论断边界 | 结合行为验证、ROI 差异、文献差异和统计结果限制结论 | `00_project_control/claim-boundary.md` | 候选复杂度指标，而非固定方向疲劳量尺 | 已锁定写作边界 |
