# 章节代理来源记录

## 任务来源

2026-06-10，用户要求继续推进样本熵小论文并允许使用多代理。主控代理按照 `paper-orchestration` 要求，将引言、方法、摘要与结论拆分给独立代理，结果与讨论由主控代理整合。

## 代理分工

| 代理 | 任务 | 输出文件 | 审查状态 |
|---|---|---|---|
| Fermat | 撰写引言正式稿，围绕空管持续监控疲劳、样本熵复杂度指标和疲劳驾驶差异建立问题链 | `chapters/01_introduction_formal.md`；`plan/evidence-map.md`；`plan/chapter-blueprints/introduction-blueprint.md`；`plan/review/evidence-coverage.md` | 已由主控代理审查。主线符合当前研究定位；引用仍需投稿前统一核验 |
| Mencius | 撰写方法正式稿，明确 R1-R3 阶段、20 条计划 subject-condition、n=16 完整趋势样本、EEG 预处理与统计规则 | `chapters/02_methods_formal.md` | 已由主控代理审查。方法口径与正式结果一致；受试者人口学、设备、伦理信息仍需真实补充 |
| Arendt | 撰写题目、摘要、关键词和结论，收束样本熵解释边界 | `chapters/00_title_abstract_keywords.md`；`chapters/05_conclusion_formal.md` | 已由主控代理审查。结论边界稳妥，未夸大运动/静息差异或样本熵疲劳量尺功能 |
| 主控代理 | 整合结果、讨论、完整草稿、质量核查和进度记录 | `chapters/03_results_formal.md`；`chapters/04_discussion_formal.md`；`drafts/sample_entropy_atc_fatigue_full_draft.md`；`plan/progress.md` | 待完成最终投稿前参考文献核验和导师信息补充 |

## 审查结论

本轮多代理产出的章节均围绕同一证据链展开：行为指标验证疲劳诱导成立，EEG 样本熵描述 R1-R3 疲劳诱导阶段的动态复杂度变化，midline 和 central ROI 是当前主要结果，运动与静息条件差异仅作为探索性结果，不进入主结论。旧版恢复窗口和少量代表性被试试探结果不纳入当前正式小论文主线。

