# 图表数据清单

## Figure 1：实验流程与分析框架

Purpose：展示模拟空管任务、疲劳阶段、运动 / 静息恢复、行为和 EEG 分析流程。

Data source：实验设计说明和项目 README。

Expected output：
- `figures/figure1_protocol_flow.svg`
- `figures/figure1_protocol_flow.png`

Status：待绘制。

## Figure 2：行为疲劳诱发和恢复趋势

Purpose：展示 S-P 疲劳评分和 PVT median RT 从 baseline 到 fatigue_2 再到 post_intervention 的变化。

Data source：
- `Analysis/01_behavior/data/behavior_session_metrics.csv`

Generated data：
- `figures/data/figure2_behavior_stage_trend_data.csv`

Outputs：
- `figures/results/figure2_behavior_stage_trend.svg`
- `figures/results/figure2_behavior_stage_trend.png`

Status：已生成描述性图，待最终统计确认。

## Figure 3：恢复窗口 SampEn 条件差异

Purpose：展示 exercise vs rest 在 ROI 上的 SampEn 差异，突出 parieto_occipital。

Data source：
- `Analysis/02_entropy_paper/data/sample_entropy_recovery_window_summary.csv`
- `Analysis/02_entropy_paper/data/sample_entropy_recovery_paired_direction_summary.csv`

Generated data：
- `figures/data/figure3_sample_entropy_roi_data.csv`

Outputs：
- `figures/results/figure3_sample_entropy_roi.svg`
- `figures/results/figure3_sample_entropy_roi.png`

Status：已生成，作为 EEG 主结果图候选。

## Figure 4：功率谱辅助解释图

Purpose：展示枕顶区功率谱特征的 exercise - rest 配对差，辅助解释样本熵变化。

Data source：
- `Analysis/eeg_v1/features_v1/eeg_v1_paired_group_summary.csv`

Generated data：
- `figures/data/figure4_power_auxiliary_parieto_occipital_data.csv`

Outputs：
- `figures/results/figure4_power_auxiliary_parieto_occipital.svg`
- `figures/results/figure4_power_auxiliary_parieto_occipital.png`

Status：已生成，定位为辅助解释图。

## 图表原则

- 图题写“测量了什么”，不写“证明了什么”。
- 投稿图必须有对应脚本和数据来源。
- 没有真实数据时不得用 mock 图冒充结果。
