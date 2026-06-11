# 阶段样本熵图表数据清单

| 图 | 目的 | 数据文件 | 脚本 | 输出 | 说明 |
|---|---|---|---|---|---|
| Figure 1 实验流程与分析窗口 | 展示 R1、R2、R3、R4 与模拟空管任务、行为测量、EEG 提取窗口的关系 | 手工流程图或计划表派生 | 待定 | 待定 | 不放结果值，只说明设计 |
| Figure 2 行为疲劳诱导验证 | 展示正式 EEG 样本中主观疲劳和 PVT 从 R1 到 R3 的变化 | `data/stage_sample_entropy_formal_behavior_stage_summary.csv` | 待定 | 待定 | 证明疲劳诱导成立；1-back/Stroop 不作为主疲劳证据 |
| Figure 3 样本熵阶段轨迹 | 展示主要 ROI 在 R1、R2、R3 的样本熵变化 | `figures/data/figure3_stage_entropy_trajectory_data.csv` | `scripts/plot_stage_entropy_figures.py` | `figures/results/figure3_stage_entropy_trajectory.png`、`.svg` | 本文主图；重点解释 midline 和 central |
| Figure 4 R3-R1 变化分布 | 展示每个 subject-condition 的样本熵变化方向和幅度 | `figures/data/figure4_r3_minus_r1_distribution_data.csv` | `scripts/plot_stage_entropy_figures.py` | `figures/results/figure4_r3_minus_r1_distribution.png`、`.svg` | 强调方向一致性和个体差异；默认展示 midline |
| Figure 5 行为-样本熵关联 | 展示 PVT 变化与样本熵变化的关系 | `figures/data/figure5_behavior_entropy_scatter_data.csv` | `scripts/plot_stage_entropy_figures.py` | `figures/results/figure5_behavior_entropy_scatter.png`、`.svg` | 作为机制解释补充 |
| Figure 6 空管与疲劳驾驶模式对比 | 概念性总结本研究与文献中复杂度变化模式差异 | 文献笔记 + 本研究结果摘要 | 待定 | 待定 | 只做解释，不伪装成实测结果 |

## 出图规则

正式图必须由真实数据文件生成，不使用手填数值。规划图或概念图需要在图注中明确其性质。结果图优先同时导出 PNG 和 SVG，PNG 用于快速查看，SVG 用于论文排版。

图注只说明图中测量了什么、比较了什么和样本单位是什么，不把探索性趋势写成已经证明的因果结论。
