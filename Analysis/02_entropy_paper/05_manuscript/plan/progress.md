# 写作推进记录

## 2026-06-10：正式论文初稿启动

### Stage detection

当前阶段为 S4 Drafting + S5 Review。正式 EEG 结果和结果/讨论章节已经完成，用户要求继续推进并产出论文，因此本轮进入完整小论文初稿整合。

### Current task

创建正式论文架构、分派多代理写作任务、整合题目摘要、引言、方法、结果、讨论和结论，形成完整中文小论文初稿。

## 2026-06-10：完整初稿整合

### Stage detection

当前阶段为 S4 Drafting + S5 Review。多代理章节草稿已返回，主控代理完成章节审查、旧稿归档、完整初稿合并和初步质量核查。

### Artifacts produced

- `chapters/00_title_abstract_keywords.md`：题目、摘要和关键词。
- `chapters/01_introduction_formal.md`：引言正式稿。
- `chapters/02_methods_formal.md`：方法正式稿。
- `chapters/03_results_formal.md`：结果正式稿。
- `chapters/04_discussion_formal.md`：讨论正式稿。
- `chapters/05_conclusion_formal.md`：结论正式稿。
- `drafts/sample_entropy_atc_fatigue_full_draft.md`：当前完整合并初稿。
- `plan/chapter-agent-provenance.md`：多代理分工和审查记录。
- `Analysis/99_archive/entropy_recovery_old_drafts/`：旧恢复窗口草稿归档目录。

### Capability-use audit

- Required skills: `paper-orchestration`、`evidence-driven-writing`、`writing-core`、`verification`。
- Skills actually used: 已读取并按上述技能执行，完成章节架构、多代理分工、证据图、段落蓝图、正文合并和验证检查。
- Inputs consumed: 正式结果章节、讨论章节、阶段样本熵正式审查、引言证据图、方法章节、摘要结论章节、项目 AGENTS.md 约束。
- Inputs not used and why: 未重新批量读取原始 `.eeg/.xls/.xlsx`，因为当前任务是论文整合与结果表述，不需要新增原始数据访问。
- Artifacts produced: 完整初稿、代理来源记录、旧稿归档说明、正文口径小修。
- Verification run: 已运行字符量、污染词、样本量口径和 Git 状态检查；参考文献 DOI 外部接口核验失败，已在草稿参考文献前注明投稿前需二次核验。
- Remaining risk: 受试者人口学、EEG 设备参数、伦理审批/知情同意信息尚未补充；参考文献仍需按目标期刊格式逐条核验；当前结论仍为初步证据，不能写成实时疲劳检测模型或干预因果结论。

## 2026-06-22：新增数据重跑与 v2 稿更新

### Stage detection

当前阶段为结果刷新后的小论文 `v2` 整合。已完成行为汇总刷新、EEG 审计刷新、正式阶段样本熵重跑、正式样本行为验证重跑和结果打包。

### Artifacts produced

- `02_stage_sample_entropy/data/stage_sample_entropy_formal_v2_*.csv`：v2 正式结果数据表。
- `02_stage_sample_entropy/notes/stage_sample_entropy_formal_v2_*.md`：v2 结果摘要、统计摘要和行为验证摘要。
- `05_manuscript/chapters/03_results_formal_v2.md`：v2 结果章节。
- `05_manuscript/drafts/sample_entropy_atc_fatigue_full_draft_v2.md`：v2 完整论文草稿。

### Key updates

- 正式 `fatigue-ready` 计划样本由 20 条 subject-condition 扩大到 28 条。
- 正式行为验证样本同步扩大到 28 条 subject-condition。
- 伪迹剔除后完整 R1-R3 趋势统计样本由 16 条扩大到 23 条。
- 主结果仍集中在 `midline` 与 `central` ROI；`frontal` 为较弱支持，`parieto_occipital` 仍不稳定。
- 运动/静息差异仍仅适合探索性表述；完整配对子样本扩大到 5 条，但不足以支持强结论。

### Capability-use audit

- Inputs consumed: `Analysis/01_behavior/data/behavior_session_metrics.csv`、`Analysis/00_audit/data/eeg_file_inventory.csv`、`Analysis/00_audit/data/eeg_behavior_alignment.csv`、`02_stage_sample_entropy/data/stage_entropy_expansion_subject_condition_summary.csv` 及 v2 重跑输出。
- Verification run: 已核验主脚本冲突修复、脚本可执行性、v2 输出文件完整性、样本量口径和关键统计数字一致性。
- Remaining risk: v2 仍依赖当前坏道和峰峰值阈值；条件比较配对子样本依然偏小；稿件其余章节尚未逐段按 v2 样本量全文通读润色。
