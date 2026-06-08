# 论文方向整理（2026-05-31）

本文件夹用于把当前数据拆成多个可发表方向，并为每个方向保留最小可运行脚本。

## 当前可直接推进的方向

1. `direction_01_recovery_effect`
   - 主题：运动 vs 静息对 `R3 -> R4` 恢复效果的比较
   - 现有数据：行为恢复量 + ROI 级 EEG 恢复窗口特征
   - 适合产出：主论文 / 阶段性论文

2. `direction_02_recovery_modeling`
   - 主题：用 EEG + 行为恢复特征建立“恢复效果预测模型”
   - 现有数据：session 级 EEG 特征、behavior 恢复量、主观疲劳
   - 适合产出：模型型短文 / 方法型论文

3. `direction_03_stage_label_manifest`
   - 主题：认知负荷分阶段建模（R1-R4）与后续 EEG 特征补提取方案
   - 现有数据：行为阶段标签、EEG 可用窗口清单
   - 适合产出：扩展型论文 / 数据方法论文

4. `direction_04_multimodal_fusion`
   - 主题：EEG + 面部疲劳 + 行为的多模态疲劳识别
   - 现有数据：vision summary JSONL、behavior session metrics、EEG 特征表
   - 适合产出：多模态融合论文

5. `direction_05_connectivity_graph`
   - 主题：脑区连接度 / 图指标建模认知负荷与恢复
   - 现有数据：当前只具备窗口规划，后续需从原始 EEG 补提连接特征
   - 适合产出：后续拓展论文

6. `direction_06_epoch_trajectory`
   - 主题：恢复窗口内 EEG 动态恢复轨迹
   - 现有数据：epoch 级 ROI 特征表已具备
   - 适合产出：连接分析前的过渡型论文 / 机制型短文

## 使用原则

- 当前目录只放“方向草稿”和“脚本骨架”。
- 不修改任何 `Subject_*` 原始文件。
- 需要读原始 `.eeg` 的部分只写成计划，不在这里直接执行。
- 需要运行 `pandas / scikit-learn` 脚本时，优先使用 `D:\27004\Fatigue_Experiment_Data\.conda\envs\eeg-mne\python.exe`。
