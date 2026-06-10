# 推进记录

## 2026-06-10：完成故事闭环小论文初稿 v1

### Stage detection

当前阶段属于 S4 Drafting + S5 Review：基于已生成的结果包和证据映射，写出完整中文初稿，并进行结构、风格和质量门检查。

### Actions

- 新增 `plan/chapter-architecture.md` 和 `plan/task-packets/full-draft-v1.md`。
- 写出完整初稿 `drafts/eeg_complexity_recovery_paper_v1.md`。
- 建立 `chapters/` 目录，并镜像同版章节稿 `chapters/eeg_complexity_recovery_paper_v1.md`。
- 新增 `plan/review/draft-v1-self-review.md`。

### Draft status

初稿题目为《中等强度有氧运动对模拟空管任务后认知疲劳恢复的脑电复杂度影响》。正文已经形成闭环：模拟空管疲劳场景引出问题，行为和主观指标证明疲劳诱发与恢复趋势，样本熵作为 EEG 复杂度主结果，功率谱作为辅助解释，讨论中明确样本熵不能被写成疲劳程度的直接量尺。

### Verification

- `research_quality_gate.ps1 -ProjectPath Analysis/02_entropy_paper`：通过。
- `style_check.ps1 -FilePath Analysis/02_entropy_paper/chapters/eeg_complexity_recovery_paper_v1.md`：初检发现一处“最后一轮”触发机械过渡词规则，已修改。
- 草稿字符数约 10563，非空白字符数约 9937。

### Capability-use audit

- Required skills：paper-orchestration、writing-chapters、evidence-driven-writing、experiment-results-planning、writing-core、verification。
- Skills actually used：paper-orchestration、writing-chapters、evidence-driven-writing、experiment-results-planning、writing-core、literature-review、verification。
- Inputs consumed：`memory.md`、`plan/outline.md`、`plan/evidence-map.md`、`results-readiness-report.md`、行为结果表、样本熵主结果表、功率谱辅助结果表。
- Inputs not used and why：原始 `.eeg`、`.xls`、`.xlsx` 未读取，因为本次写作使用已生成结果包；未使用多代理，因为用户未明确要求多代理，工具规则限制只有明确授权时才可派生子代理。
- Artifacts produced：完整初稿、章节稿、章节架构、任务包、自查记录。
- Verification run：质量门和风格检查。
- Remaining risk：参考文献仍需核验；图表编号和投稿格式未统一；样本量和配对子样本较小，结论需继续保守。

## 2026-06-10：生成小论文结果包

### Stage detection

当前阶段属于 S3 Experiments + S5 Review：使用已有轻量汇总表推进结果层，生成论文可用表格、图和结果就绪度报告，并检查结论边界。

### Actions

- 新增 `scripts/build_paper_result_package.py`，只读取 `Analysis/` 下已有 CSV，不读取原始 `.eeg`、`.xls`、`.xlsx`。
- 生成行为恢复量表、行为阶段趋势表、EEG 样本熵主结果表、功率谱辅助结果表。
- 生成 Figure 2、Figure 3、Figure 4 的 PNG 和 SVG。
- 生成 `plan/review/results-readiness-report.md`。

### Key result signals

- PVT median RT 恢复量：运动组均值 `-25.136 ms`，静息组均值 `1.150 ms`，描述性上支持运动组恢复更积极，但 Welch p = `0.092`，不能写成显著优于静息。
- 枕顶区 SampEn：运动组均值 `0.635`，静息组均值 `0.575`，独立组 Cohen's d = `1.040`；配对子样本均值差 `0.047`，95% CI `[-0.006, 0.100]`，5/5 方向为运动组更高。
- 枕顶区 beta 功率：配对子样本运动 - 静息均值差 `0.037`，95% CI `[0.001, 0.074]`，5/5 方向为运动组更高，可作为样本熵结果的辅助解释线索。

### Writing boundary

可以写：运动恢复窗口枕顶区 EEG 样本熵高于静息，提示中等强度有氧运动可能改变模拟空管疲劳恢复过程中的神经动态复杂度。

不能写：运动干预已被证明显著优于静息；样本熵可以单独量化疲劳程度；功率谱结果是本文主创新。

### Capability-use audit

- Required skills：paper-orchestration、experiment-results-planning、statistical-analysis、figures-python、verification。
- Skills actually used：paper-orchestration、experiment-results-planning、statistical-analysis、figures-python、verification。
- Inputs consumed：行为恢复 CSV、行为阶段 CSV、样本熵恢复窗口 CSV、样本熵配对方向 CSV、EEG V1 功率谱配对汇总 CSV。
- Inputs not used and why：原始 `.eeg`、`.xls`、`.xlsx` 未读取，因为本阶段只需要基于已生成汇总表推进结果包。
- Artifacts produced：结果包脚本、4 个结果表、3 张结果图、图表数据、结果就绪度报告。
- Verification run：脚本运行成功；输出文件存在；变更范围未涉及原始数据目录。
- Remaining risk：核心文献尚未核验；样本熵预处理版本需在方法中写清；功率谱辅助结果仍需谨慎定位为探索性解释。

## 2026-06-10：基于 memory.md 的头脑风暴确认

### Stage detection

当前阶段属于 S0 Scope + S1 Evidence：用户明确指出本轮讨论中 `memory.md` 是主要参考，`AGENTS.md` 只是历史参考；随后通过对话确认中文期刊 / 会议小论文的定位、学科领域、题目、研究问题、方法边界和章节结构。

### Confirmed decisions

- 论文类型：中文期刊或中文会议小论文。
- 学科领域：人因工程 / 交通与空管安全 / 认知疲劳干预。
- 小论文工作题目：《中等强度有氧运动对模拟空管任务后认知疲劳恢复的脑电复杂度影响》。
- 大论文宽题目可承载多模态工作量；小论文需要切出更尖的创新点。
- 小论文核心问题：中等强度有氧运动是否会改变模拟空管疲劳恢复过程中的 EEG 神经动态复杂度？
- 方法边界：样本熵 / 复杂度为主线，行为和主观指标证明疲劳诱发与恢复趋势，功率谱辅助解释，图论连接暂不进入第一篇主线。
- 指标表述：样本熵可作为疲劳恢复状态的 EEG 复杂度表征指标，不能直接写成“样本熵确实能表征疲劳程度”。
- 章节结构：摘要、引言、1 实验设计与数据采集、2 指标与方法、3 结果、4 讨论、5 结论。

### Mentor warning

最危险的写法是把样本熵说成“疲劳程度尺子”。更稳妥的写法是：熵类指标能够表征疲劳相关 EEG 神经动态复杂度变化，并可作为认知疲劳恢复状态评估的候选客观指标。

### Next actions

1. 生成运动组和静息组的行为恢复量，确认疲劳诱发与恢复趋势。
2. 锁定样本熵主结果，补充效应量和置信区间。
3. 整理功率谱辅助结果，判断它能否解释样本熵差异。
4. 核验核心文献，尤其是 SampEn 方法文献、EEG 疲劳熵文献和功率谱疲劳文献。
5. 在确认数据结果后再写正文，不提前制造结论。

### Capability-use audit

- Required skills：brainstorming-research。
- Skills actually used：brainstorming-research。
- Inputs consumed：`memory.md`、用户本轮确认、现有 `plan/` 文件。
- Inputs not used and why：未读取原始 `.eeg`、`.xls`、`.xlsx`，因为本轮是研究设计讨论，不需要触碰原始数据。
- Artifacts produced：更新 `project-overview.md`、`outline.md`、`evidence-map.md`、`experiment-protocol.md`、`stage-gates.md`、`progress.md`、`README.md`。
- Verification run：检查关键文件存在、目录说明存在和 Git 变更范围。
- Remaining risk：尚未生成行为分组恢复量；功率谱辅助结果尚未整理；文献仍需核验。

## 2026-06-10：文献调研后重设小论文推进

### Stage detection

当前阶段属于 S1 Evidence + S3 Experiments：根据文献调研重新收束论文论点，并设计实验结果、图表和表格推进路线。

### Decision

第一篇小论文主线锁定为：

模拟空管任务后运动与静息恢复的脑电复杂度差异：基于枕顶区样本熵的初步证据。

### Rationale

文献调研显示 EEG 疲劳分析方法很多，从频域、熵、图论到深度学习和 Mamba / Transformer 均可展开。但当前项目的第一目标是尽快推出一篇小论文，因此应选择样本熵这一可解释、低样本友好、能与现有结果直接衔接的指标。

高级算法不进入第一篇主结果，作为讨论和未来工作保留。

### Artifacts produced

- `project-overview.md`
- `outline.md`
- `evidence-map.md`
- `experiment-protocol.md`
- `stage-gates.md`
- `review/evidence-coverage.md`
- `review/method-experiment-traceability.md`
- `chapter-blueprints/introduction-blueprint.md`
- `task-packets/entropy-paper-redesign.md`
- `tables/table-schema.md`
- `figures/data-manifest.md`

### Next actions

1. 核验核心文献。
2. 生成运动 vs 静息的行为恢复量表。
3. 为 `parieto_occipital sample_entropy` 补效应量和置信区间。
4. 绘制 Figure 2 和 Figure 3。
5. 根据 evidence map 写引言初稿。

### Capability-use audit

- Required skills：paper-orchestration、brainstorming-research、literature-review、evidence-driven-writing、experiment-results-planning、verification。
- Skills actually used：paper-orchestration、brainstorming-research、literature-review、evidence-driven-writing、experiment-results-planning、verification。
- Inputs consumed：`文献调研/QA.md`，样本熵 README、文献笔记和现有汇总 CSV。
- Inputs not used and why：原始 `.eeg`、`.xls`、`.xlsx` 未读取，因为当前任务是论文推进设计，不需要触碰原始数据。
- Artifacts produced：见上方文件列表。
- Verification run：检查目标目录说明文件、关键计划文件和 Git 变更范围。
- Remaining risk：文献调研中多数具体文献尚未核验；行为分条件恢复量还未生成；EEG 主结果还需效应量和置信区间。
