# 初稿 v1 自查记录

## 检查对象

- `drafts/eeg_complexity_recovery_paper_v1.md`
- `chapters/eeg_complexity_recovery_paper_v1.md`

## 结构检查

- 初稿包含摘要、引言、实验设计与数据采集、指标与方法、结果、讨论、结论和参考文献占位。
- 章节结构与 `plan/outline.md` 一致。
- 正文围绕“模拟空管任务后，中等强度有氧运动是否改变 EEG 神经动态复杂度”展开，没有把图论、深度学习或多模态框架扩展成第一篇主线。

## 证据检查

- 行为结果使用 `paper_behavior_recovery_summary.csv` 和阶段汇总结果。
- EEG 样本熵结果使用 `paper_eeg_sample_entropy_main_results.csv`。
- 功率谱辅助结果使用 `paper_eeg_power_auxiliary_results.csv`。
- 正文保留了关键限制：PVT 恢复量不能写成显著优于静息；样本熵不能写成直接疲劳程度量尺；功率谱是辅助解释。

## 风险检查

- 参考文献仍未全部核验，草稿中保留“参考文献占位”。
- 当前配对子样本较小，正文使用“可能”“提示”“初步证据”等保守表述。
- 投稿前需要补齐核心文献 DOI、统一图表编号、确认 EEG 预处理细节和样本纳入标准。

## 验证记录

- `research_quality_gate.ps1`：通过。
- `style_check.ps1`：初次检查发现“最后一轮”触发机械过渡词规则，已改为“干预后认知任务复测”。

## 结论

该版本可作为完整故事闭环初稿进入导师审阅或下一轮修改，但还不能作为投稿终稿。
