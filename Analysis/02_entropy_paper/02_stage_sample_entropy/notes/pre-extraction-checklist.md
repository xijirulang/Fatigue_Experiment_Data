# 正式 EEG 提取前检查清单

## 当前准备状态

阶段样本熵正式扩展已经完成计划模式。当前计划纳入 20 条 R1/R2/R3 完整 subject-condition 记录，共 180 个计划 EEG epoch。计划模式只读取审计表和行为汇总表，尚未读取原始 EEG。

正式提取前需要确认三个事实。第一，本文主结论以 R1 到 R3 的疲劳诱导阶段变化为中心。第二，运动与静息条件比较只作为探索性扩展，因为完整双条件配对被试只有 5 名。第三，统计单位是 subject-condition-stage-ROI 均值，而不是单个 epoch。

## 批准读取范围

若进入正式提取，脚本将读取 `stage_sample_entropy_formal_epoch_plan.csv` 中列出的 BrainVision EEG epoch。读取范围限定为计划表记录的 `.vhdr` 对应 EEG 数据片段，不批量扫描全部原始生理数据。

当前计划读取范围包括 R1、R2、R3 三个阶段，不包括 R4。若后续需要分析恢复窗口，应使用单独输出前缀重新生成计划和结果，避免与主疲劳诱导链条混在一起。

正式 EEG 样本的行为疲劳验证已经完成。当前纳入样本中，S-P 疲劳评分和 PVT 中位反应时均支持 R1 到 R3 疲劳诱导成立；1-back 和 Stroop 不作为主疲劳证据。

## 正式提取成功标准

正式提取后至少应生成以下文件：

| 文件 | 用途 |
|---|---|
| `stage_sample_entropy_formal_epoch_features.csv` | epoch 级样本熵和伪迹状态 |
| `stage_sample_entropy_formal_session_features.csv` | subject-condition-stage-ROI 级样本熵 |
| `stage_sample_entropy_formal_trend_summary.csv` | R2-R1、R3-R1 和 R1-R3 斜率 |
| `stage_sample_entropy_formal_group_stage_summary.csv` | condition × stage × ROI 描述统计 |
| `stage_sample_entropy_formal_stat_stage_change.csv` | 阶段变化主统计 |
| `stage_sample_entropy_formal_stat_condition_exploratory.csv` | 运动/静息探索比较 |
| `stage_sample_entropy_formal_stat_behavior_entropy_association.csv` | 行为变化与样本熵变化相关 |
| `stage_sample_entropy_formal_result_summary.md` | 结果文字摘要 |
| `stage_sample_entropy_formal_statistical_report.md` | 统计分析摘要 |

## 提取后第一轮审查

正式结果生成后，先不急着写论文结论。需要检查计划 epoch 数与实际输出是否对应，clean epoch 比例是否过低，某个 ROI 是否因坏通道过多导致大量缺失，R3-R1 方向是否由少数被试驱动，以及行为疲劳诱导是否在正式纳入样本中仍然成立。

如果 clean epoch 明显不足，应先报告质量控制结果，而不是继续追求显著性。如果 R1 到 R3 样本熵方向不稳定，结论应降级为“复杂度变化存在个体差异”，不能强行维持“空管疲劳复杂度上升”的故事。

## 推荐命令

用户明确批准后再执行：

```powershell
.conda\envs\eeg-py311\python.exe Analysis\02_entropy_paper\02_stage_sample_entropy\scripts\stage_sample_entropy_analysis.py --scope fatigue-ready --output-prefix stage_sample_entropy_formal --extract
```

若要加入 R4 恢复扩展，应使用不同输出前缀：

```powershell
.conda\envs\eeg-py311\python.exe Analysis\02_entropy_paper\02_stage_sample_entropy\scripts\stage_sample_entropy_analysis.py --scope fatigue-ready --include-r4 --output-prefix stage_sample_entropy_with_recovery --extract
```
