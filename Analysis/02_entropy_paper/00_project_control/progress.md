# 推进记录

## 2026-06-10：重构小论文项目结构

### Stage detection

当前阶段属于 S0 Scope + S3 Experiments：用户确认希望把“模拟空管疲劳诱导阶段样本熵变化及其与疲劳驾驶差异”作为一篇有价值的小论文方向，因此先重构项目结构，避免旧的“运动恢复优于静息”主线继续干扰。

### Actions

- 建立 `00_project_control`、`01_behavior_fatigue_validation`、`02_stage_sample_entropy`、`03_driving_vs_atc_literature`、`04_recovery_extension`、`05_manuscript`、`99_archive`。
- 为每个新建文件夹补充中文 `说明.txt`。
- 将阶段样本熵数据和脚本移动到 `02_stage_sample_entropy`。
- 将行为疲劳验证表和图移动到 `01_behavior_fatigue_validation`。
- 将运动/静息恢复窗口结果移动到 `04_recovery_extension`。
- 将旧版运动恢复故事线草稿、计划和脚本归档到 `99_archive/recovery_story_v1`。
- 写入新的论文定位、研究问题和论断边界文件。

### Current decision

本篇小论文主线调整为：

模拟空管任务诱发认知疲劳过程中 EEG 样本熵的复杂度变化，尤其关注其与疲劳驾驶常见样本熵下降模式的差异。

运动与静息恢复窗口结果保留为扩展证据，不再作为第一创新点。

### Next actions

1. 扩展阶段样本熵分析，从 3 名 pilot 被试推进到更多被试。
2. 生成阶段样本熵正式主结果表和主结果图。
3. 建立疲劳驾驶 vs 模拟空管疲劳的 evidence map。
4. 重写小论文大纲和章节架构。
5. 之后再进入正式正文写作。

### Capability-use audit

- Required skills: paper-orchestration。
- Skills actually used: paper-orchestration。
- Inputs consumed: 现有 `02_entropy_paper` 文件结构、pilot 阶段样本熵结果、行为汇总结果、旧版恢复故事线草稿和计划。
- Inputs not used and why: 未读取原始 `.eeg`、`.xls`、`.xlsx`，因为本轮是项目结构整理，不需要触碰原始生理数据。
- Artifacts produced: 新目录结构、中文说明文件、项目定位、研究问题、论断边界、推进记录。
- Verification run: 已执行文件移动预检，确认无目标冲突和缺失源文件。
- Remaining risk: 脚本路径已做初步修正，但正式复跑前仍需小范围验证；阶段样本熵仍是 pilot 结果，不能直接作为正式统计结论。

