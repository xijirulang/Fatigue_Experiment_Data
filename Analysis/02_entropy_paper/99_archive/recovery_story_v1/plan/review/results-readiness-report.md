# 小论文结果就绪度报告

## 数据来源

本结果包只读取 `Analysis/` 下已有轻量 CSV，未读取原始 `.eeg`、`.xls`、`.xlsx`。

## 已生成表格

- `tables/paper_behavior_stage_summary.csv`
- `tables/paper_behavior_recovery_summary.csv`
- `tables/paper_eeg_sample_entropy_main_results.csv`
- `tables/paper_eeg_power_auxiliary_results.csv`

## 已生成图

- `figures/results/figure2_behavior_stage_trend.png` / `.svg`
- `figures/results/figure3_sample_entropy_roi.png` / `.svg`
- `figures/results/figure4_power_auxiliary_parieto_occipital.png` / `.svg`

## 当前可写结果

### 行为与主观疲劳

- S-P 疲劳恢复量：运动组均值 -1.545，静息组均值 -1.200。负值表示疲劳评分下降。
- PVT median RT 恢复量：运动组均值 -25.136 ms，静息组均值 1.150 ms。负值表示反应变快。
- 当前行为结果可用于证明疲劳诱发与恢复趋势，但是否支持“运动优于静息”需要谨慎，需结合每项指标的方向一致性和统计结果。

### EEG 样本熵主结果

- 枕顶区恢复窗口 SampEn：运动组均值 0.635，静息组均值 0.575。
- 独立组均值差：0.060，Cohen's d = 1.040。
- 配对子样本均值差：0.047，95% CI [-0.006, 0.100]，方向计数 5/5 为运动组更高。
- 可写为：运动恢复窗口枕顶区 EEG 样本熵高于静息，提示运动可能改变疲劳恢复过程中的神经动态复杂度。

### 功率谱辅助结果

- 枕顶区 beta 功率配对差：运动 - 静息 = 0.037，方向计数 5/5 为运动组更高。
- 该结果可作为样本熵差异的辅助解释线索，但不应替代样本熵成为主创新点。

## 当前缺口

1. 核心文献仍需核验，不能直接引用本地文献调研中的所有条目。
2. EEG 样本熵是否来自全频段或某一预处理版本，需要在方法中明确。
3. 功率谱只是辅助解释，若写入正文，需要明确其探索性地位。
4. 当前配对子样本较小，结论必须使用“可能”“提示”“初步证据”等保守表述。

## 推荐下一步

1. 基于这些表格写“结果章节蓝图”，不要立即写全文。
2. 核验 SampEn 和 EEG 疲劳核心文献。
3. 若用户批准，再考虑读取少量原始 EEG 做参数敏感性或频段 SampEn。
