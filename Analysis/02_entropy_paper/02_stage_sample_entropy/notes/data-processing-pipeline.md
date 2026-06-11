# 阶段样本熵数据处理流程

## 流程总览

本流程采用“先审计、再计划、再提取、再统计”的顺序。这样做的目的不是增加形式感，而是避免 EEG 分析中常见的路径混乱、被试重复纳入、缺失数据被静默跳过以及事后挑选显著结果。

处理入口脚本为 `stage_sample_entropy_analysis.py`。默认不加 `--extract` 时只生成 epoch 计划；只有用户批准后，脚本才读取计划范围内的 BrainVision EEG epoch 并计算样本熵。

## 第一步：轻量审计

脚本 `build_stage_entropy_expansion_plan.py` 读取已有对齐表、EEG 文件盘点表和行为汇总表，检查每个 subject-condition 在 R1、R2、R3、R4 阶段的 EEG 覆盖情况。该步骤不读取 `.eeg`、`.vhdr`、`.xls` 或 `.xlsx` 原始文件。

审计输出包括阶段可用性表和 subject-condition 汇总表。当前正式主分析依据 `fatigue_chain_r1_r2_r3_ok=True` 选择 subject-condition，保证每条记录都有完整 R1、R2、R3 疲劳诱导链条。

## 第二步：epoch 计划

正式计划命令采用 `--scope fatigue-ready`。该范围纳入所有 R1/R2/R3 可用的 subject-condition。每个阶段使用 30 s 非重叠 epoch，每个 subject-condition-stage 最多选择 3 个 epoch。若某阶段候选 epoch 多于 3 个，脚本在可用时间段中均匀抽取，避免只使用窗口开头或结尾造成时间位置偏差。

当前计划输出为 `stage_sample_entropy_formal_epoch_plan.csv`，共 180 个计划 epoch。该计划表记录 subject、condition、stage、epoch 起止时间、对应 `.vhdr` 文件和候选 epoch 数，是后续结果可追踪性的核心文件。

## 第三步：EEG epoch 提取

正式提取仅在用户批准后执行。脚本按计划表读取 BrainVision 数据，并将每个 epoch 转换为通道 × 时间的微伏信号。读取时依据 EEG 文件盘点表中的 recording_start_ms 将行为窗口时间映射到 EEG 采样点。

若后续发现 BrainVision 头文件中的 DataFile 或 MarkerFile 引用需要修正，必须单独记录触及文件，不能静默修改。

## 第四步：预处理

每个 epoch 先按通道去均值，再执行坏通道检测。坏通道规则来自公共配置：通道标准差相对中位数和 MAD 过高、标准差过低或非有限值都会被标记。若一个 epoch 的坏通道数超过 8 个，则该 epoch 被剔除。

保留 epoch 执行平均参考。随后对信号进行 1-40 Hz FFT 带通滤波。若好通道的中位标准差超过 100 uV，或 95 分位峰峰值超过 800 uV，该 epoch 被剔除。剔除原因写入 epoch 级特征表，不能只报告最终均值。

## 第五步：ROI 与样本熵计算

当前 ROI 来自 `Analysis/90_shared/eeg_analysis_v1_config.toml`。frontal、central、parieto_occipital 和 midline 分别由预设电极构成。每个 ROI 只使用未被标记为坏通道的电极，先对 ROI 内通道求平均，再计算样本熵。

样本熵参数为嵌入维度 m=2，容差 r=0.2×该 epoch ROI 信号标准差。计算前将信号下采样到约 250 Hz，以控制计算量并保持各 epoch 参数一致。输出包括 epoch 级特征和 subject-condition-stage-ROI 级均值。

## 第六步：汇总与统计

epoch 级结果写入 `*_epoch_features.csv`，session 级结果写入 `*_session_features.csv`，R1-R3 趋势写入 `*_trend_summary.csv`。正式统计还会输出阶段变化统计、条件探索比较和行为-熵相关分析。

主统计单位不是单个 epoch，而是 subject-condition-stage-ROI 的均值。epoch 只用于提高该阶段估计稳定性，不能把 180 个 epoch 当成 180 个独立被试进行显著性检验。

## 第七步：质量控制

正式结果必须报告计划 epoch 数、clean epoch 数、剔除 epoch 数和主要剔除原因。若某个 subject-condition-stage 在伪迹剔除后没有 clean epoch，则该阶段在对应 ROI 的结果记为缺失，不能用其他阶段或其他条件填补。

统计和图表必须基于同一批 session 级结果。若为了敏感性分析调整覆盖率、epoch 数或 ROI，必须生成独立前缀的输出文件，并在文档中标明参数差异。

## 可复现命令

计划模式使用：

```powershell
.conda\envs\eeg-py311\python.exe Analysis\02_entropy_paper\02_stage_sample_entropy\scripts\stage_sample_entropy_analysis.py --scope fatigue-ready --output-prefix stage_sample_entropy_formal
```

正式提取模式需在用户批准读取计划 EEG epoch 后使用：

```powershell
.conda\envs\eeg-py311\python.exe Analysis\02_entropy_paper\02_stage_sample_entropy\scripts\stage_sample_entropy_analysis.py --scope fatigue-ready --output-prefix stage_sample_entropy_formal --extract
```
