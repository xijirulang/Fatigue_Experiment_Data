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

## 2026-06-10：阶段样本熵正式扩展实验方案锁定

### Stage detection

当前阶段属于 S3 Experiments：用户希望继续推进实验，使结论更有说服力，并把阶段样本熵分析从 pilot 被试扩展到更多被试。因此本轮重点不是写正文，而是把正式扩展的纳入范围、处理流程、统计计划和结果产物先固定下来。

### Actions

- 增强 `stage_sample_entropy_analysis.py`：正式提取后将额外输出阶段变化统计、运动/静息探索比较、行为-样本熵相关统计和统计摘要文档。
- 补充 `experiment-protocol.md`：明确本文主线为 R1-R3 疲劳诱导阶段样本熵变化，而非运动/静息恢复优劣。
- 补充 `data-processing-pipeline.md`：细化从轻量审计、epoch 计划、EEG 提取、预处理、ROI 样本熵计算到统计汇总的完整流程。
- 补充 `statistical-analysis-plan.md`：明确统计单位、主检验、探索性条件比较、行为-脑电关联、多重比较控制和敏感性分析。
- 补充 `method-experiment-traceability.md`：把每个论文主张映射到方法模块、输出文件和允许写法。
- 补充 `tables/table-schema.md` 和 `figures/data-manifest.md`：锁定主表、补充表和主图的数据来源。
- 补充 `stage-gates.md` 和 `pre-extraction-checklist.md`：明确正式 EEG 提取前后需要通过的关卡。
- 新增同样本行为验证脚本 `build_formal_sample_behavior_validation.py`，使用正式 EEG epoch 计划限定 subject-condition 后，重新生成行为疲劳诱导验证。

### Current decision

正式扩展主分析纳入所有 R1/R2/R3 完整 subject-condition，共 20 条记录和 180 个计划 epoch。运动条件为 11 条，静息条件为 9 条；完整双条件配对被试为 5 名。

因此，本文主结论应围绕“疲劳诱导过程中样本熵是否发生阶段性复杂度变化”。运动与静息差异只能作为探索性条件调节分析，不能作为本篇小论文的强因果结论。

### Verification run

- 已运行计划模式：`.conda\envs\eeg-py311\python.exe Analysis\02_entropy_paper\02_stage_sample_entropy\scripts\stage_sample_entropy_analysis.py --scope fatigue-ready --output-prefix stage_sample_entropy_formal`。
- 输出显示：`Epochs planned: 180`，`Plan-only mode: raw EEG was not read.`。
- 已运行同样本行为验证：正式 EEG subject-condition 为 20 条，保留 R1/R2/R3 行为记录 60 行。
- 同样本行为结果显示：S-P 疲劳评分 R3-R1 均值 2.250，PVT 中位反应时 R3-R1 均值 16.250 ms，支持疲劳诱导成立；1-back 反应时缩短，Stroop 方向不稳定，不作为主疲劳证据。
- 本轮未读取原始 `.eeg`、`.xls` 或 `.xlsx` 文件。

### Next actions

1. 由用户明确批准后，读取计划表限定范围内的 BrainVision EEG epoch 并执行正式样本熵提取。
2. 审查 clean epoch 比例、剔除原因、R1-R3 方向一致性和行为疲劳诱导是否仍成立。
3. 生成 R1/R2/R3 样本熵主图、R3-R1 变化分布图和行为-脑电关联图。
4. 用正式结果重写小论文结果与讨论部分。

### Remaining risk

当前增强脚本的统计模块已准备好，但未在正式 EEG 提取结果上运行。若提取后 clean epoch 数不足、ROI 缺失过多或 R1-R3 方向不稳定，论文结论必须降级为探索性复杂度分析，不能强行写成稳定表征疲劳程度。

## 2026-06-10：正式 EEG 提取与结果审查完成

### Stage detection

当前阶段属于 S3 Experiments + S4 Results：用户已批准读取计划范围内 EEG epoch，因此本轮完成正式样本熵提取、结果打包、图表生成和第一轮结果审查。

### Actions

- 修正公共配置读取函数 `load_config`，兼容带 BOM 的 TOML 配置文件；分析参数未改变。
- 执行正式 EEG 提取：`stage_sample_entropy_analysis.py --scope fatigue-ready --output-prefix stage_sample_entropy_formal --extract`。
- 生成正式 epoch 特征、session 特征、趋势汇总、阶段统计、条件探索统计和行为-脑电关联统计。
- 运行结果打包脚本，生成投稿用表格和图表数据。
- 运行图形脚本，生成 Figure 3、Figure 4、Figure 5 的 PNG/SVG 文件。
- 写入 `stage_sample_entropy_formal_review.md`，完成第一轮结果审查。

### Formal results

- 计划读取：20 条 subject-condition，180 个 EEG epoch。
- 正式输出：epoch-ROI 特征 624 行，session 级特征 224 行。
- 完整 R1-R3 趋势有效样本：n=16。
- 行为诱导：S-P 疲劳评分 R3-R1 均值 2.250，PVT 中位反应时 R3-R1 均值 16.250 ms。
- EEG 主结果：midline R3-R1 均值 0.1008，Wilcoxon p=0.0010；central R3-R1 均值 0.1029，Wilcoxon p=0.0017。
- parieto_occipital 结果较弱，R3-R1 均值 0.0375，Wilcoxon p=0.1167，不作为主 ROI 结论。

### Current decision

小论文主线应从“枕顶区视觉-注意复杂度恢复”调整为“模拟空管疲劳诱导阶段 midline 和 central EEG 样本熵升高”。运动/静息条件比较和行为-脑电相关均不作为主证据。

### Remaining risk

完整趋势有效样本为 16 条，且 rest R1 clean epoch 比例较低。后续正文必须报告质量控制和样本量口径，不能把计划 20 条写成最终统计 n=20。

## 2026-06-10：正式结果章和讨论章初稿完成

### Stage detection

当前阶段属于 S5 Writing：正式 EEG 结果已经生成并完成第一轮审查，因此本轮将正式结果写入小论文正文层，重点完成结果章和讨论章。

### Actions

- 新建 `05_manuscript/chapters/03_results_formal.md`，写入正式 EEG 样本的数据质量、行为疲劳验证、R1-R3 样本熵变化、条件比较和行为-脑电关联结果。
- 新建 `05_manuscript/chapters/04_discussion_formal.md`，围绕 midline 和 central 样本熵上升、ROI 差异、样本熵解释边界、疲劳驾驶差异和局限展开讨论。
- 保留旧版 `sample_entropy_fatigue_paper_draft.md`，不直接覆盖，避免旧的 pilot 和恢复窗口故事线污染正式结果。

### Current decision

正文主线采用“行为疲劳诱导成立 + midline/central EEG 样本熵升高 + 样本熵作为任务情境依赖复杂度指标”的闭环。不再把 parieto_occipital 或运动/静息差异作为本篇主发现。

### Verification run

- 已检查正式结果章和讨论章的字数：结果章约 2733 字符，讨论章约 3036 字符。
- 已检查正文中无 mock 数据、待替换占位和“运动显著优于静息”表述。

### Next actions

1. 继续写正式方法章，使方法与正式结果的样本量、伪迹剔除和 ROI 口径完全一致。
2. 重写摘要和结论。
3. 对引言和文献综述进行引用核验，避免使用未核验文献支撑强结论。
