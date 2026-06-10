# 章节架构

## Draft target

本阶段目标是生成一篇中文期刊 / 会议小论文的完整故事闭环初稿，保存到 `drafts/`。由于核心文献尚未全部核验，本文档不把该初稿标记为投稿终稿。

## Required chapter files

- chapters/eeg_complexity_recovery_paper_v1.md | min_chars=9000 | agent=single-agent-degraded | placeholders=yes

## Draft mirror

- `drafts/eeg_complexity_recovery_paper_v1.md` 保留同版草稿，便于后续比较和修改。

## Section roles

- 摘要：概括场景、目的、方法、结果和保守结论。
- 引言：从模拟空管疲劳恢复场景引出 EEG 复杂度指标，说明样本熵主线和功率谱辅助的必要性。
- 1 实验设计与数据采集：说明实验流程、分组、任务和采集指标。
- 2 指标与方法：说明行为指标、EEG 样本熵、功率谱和统计口径。
- 3 结果：以行为恢复趋势、样本熵主结果和功率谱辅助结果形成证据链。
- 4 讨论：解释运动恢复、神经动态复杂度、功率谱辅助线索和指标边界。
- 5 结论：回答研究问题，明确局限和后续工作。

## Degraded mode note

`paper-orchestration` 对完整论文草稿建议使用多代理分章写作，但当前用户未明确要求多代理，工具规则也要求只有用户明确授权时才可派生子代理。因此本次采用单代理降级模式，必须在 `progress.md` 中记录，并通过自查降低风险。
