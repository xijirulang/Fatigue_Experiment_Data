# Task Packet：文献调研后重设样本熵小论文推进

## Scope

基于 `文献调研/QA.md` 和现有样本熵分析结果，重新设计第一篇小论文的研究主线、证据结构、实验推进和写作计划。

## Files read

- `文献调研/QA.md`
- `Analysis/02_entropy_paper/README.md`
- `Analysis/02_entropy_paper/notes/sample_entropy_literature_notes.md`
- `Analysis/02_entropy_paper/data/sample_entropy_behavior_stage_context.csv`
- `Analysis/02_entropy_paper/data/sample_entropy_recovery_window_summary.csv`
- `Analysis/02_entropy_paper/data/sample_entropy_recovery_paired_direction_summary.csv`
- `Analysis/02_entropy_paper/data/sample_entropy_recovery_epoch_trend_summary.csv`

## Files allowed to edit

- `文献调研/说明.txt`
- `Analysis/02_entropy_paper/plan/`
- `Analysis/02_entropy_paper/figures/data-manifest.md`
- `Analysis/02_entropy_paper/tables/table-schema.md`
- `Analysis/02_entropy_paper/README.md`
- 根目录或项目规则中的说明性文档

## Required skills

- paper-orchestration
- brainstorming-research
- literature-review
- evidence-driven-writing
- experiment-results-planning
- verification

## Evidence / data inputs

- 本地文献调研材料提供方向判断。
- 项目汇总表提供当前可用行为和 EEG 证据。
- 未核验文献只作为线索，不直接作为正文引用。

## Required artifacts

- `project-overview.md`
- `outline.md`
- `evidence-map.md`
- `experiment-protocol.md`
- `stage-gates.md`
- `method-experiment-traceability.md`
- `evidence-coverage.md`
- `table-schema.md`
- `data-manifest.md`
- `progress.md`

## Rejection checks

- 如果方案仍把图论、深度学习和样本熵并列为第一篇主线，则失败。
- 如果写成“样本熵越高疲劳越低”，则失败。
- 如果把未核验文献当作已确认引用，则失败。
- 如果不区分行为证据和 EEG 机制证据，则失败。

## Validation commands

- 检查 `plan/`、`figures/`、`tables/` 和 `文献调研/` 是否有 `说明.txt`。
- 检查关键计划文件是否存在。
- 检查 Git 变更是否没有进入原始被试目录。
