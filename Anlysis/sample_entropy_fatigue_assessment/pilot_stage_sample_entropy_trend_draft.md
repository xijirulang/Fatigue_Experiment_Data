# 模拟管制作业阶段样本熵试探性趋势

## 分析目的

本次分析直接查看模拟管制作业过程中样本熵在 `R1/R2/R3/R4` 阶段的变化，用于判断样本熵是否有可能衡量疲劳水平。该分析只选择少量代表性被试：`Subject_07qkz+, Subject_11gzc+, Subject_12wgl+`，每个 subject-condition-stage 最多抽取 `3` 个 30 s epoch，因此结果只用于看趋势，不作为最终统计结论。

## 方法简述

- 窗口：行为任务窗口 `R1_baseline_behavior`、`R2_post_fatigue1_behavior`、`R3_post_fatigue2_behavior`、`R4_post_intervention_behavior`。
- 纳入标准：EEG 覆盖率 `>= 0.80`。
- 信号处理：平均参考，坏道和 epoch 剔除沿用 EEG V1 规则。
- 样本熵信号：ROI 平均后的 `1-40 Hz` EEG，降采样到 250 Hz。
- 样本熵参数：`m=2`，`r=0.2*SD`。
- 实际抽取 epoch 数：`66`。

样本熵公式为：`SampEn(m, r, N) = -ln(A_m(r) / B_m(r))`。其中 `B_m(r)` 表示长度为 `m` 的相似模式比例，`A_m(r)` 表示长度为 `m+1` 后仍相似的模式比例。数值越高，表示信号越不规则、复杂度越高。

## 各阶段均值

- `exercise / central / R1_baseline`：n=3，SampEn=0.5493
- `exercise / central / R2_fatigue1`：n=3，SampEn=0.6086
- `exercise / central / R3_fatigue2`：n=3，SampEn=0.6428
- `exercise / central / R4_post_intervention`：n=1，SampEn=0.5864
- `exercise / frontal / R1_baseline`：n=3，SampEn=0.6312
- `exercise / frontal / R2_fatigue1`：n=3，SampEn=0.6531
- `exercise / frontal / R3_fatigue2`：n=3，SampEn=0.6835
- `exercise / frontal / R4_post_intervention`：n=1，SampEn=0.5824
- `exercise / midline / R1_baseline`：n=3，SampEn=0.5280
- `exercise / midline / R2_fatigue1`：n=3，SampEn=0.6266
- `exercise / midline / R3_fatigue2`：n=3，SampEn=0.6976
- `exercise / midline / R4_post_intervention`：n=1，SampEn=0.6158
- `exercise / parieto_occipital / R1_baseline`：n=3，SampEn=0.5862
- `exercise / parieto_occipital / R2_fatigue1`：n=3，SampEn=0.5932
- `exercise / parieto_occipital / R3_fatigue2`：n=3，SampEn=0.6461
- `exercise / parieto_occipital / R4_post_intervention`：n=1，SampEn=0.6247
- `rest / central / R1_baseline`：n=3，SampEn=0.5020
- `rest / central / R2_fatigue1`：n=2，SampEn=0.6332
- `rest / central / R3_fatigue2`：n=3，SampEn=0.6123
- `rest / central / R4_post_intervention`：n=3，SampEn=0.6034
- `rest / frontal / R1_baseline`：n=3，SampEn=0.6018
- `rest / frontal / R2_fatigue1`：n=2，SampEn=0.5974
- `rest / frontal / R3_fatigue2`：n=3，SampEn=0.6971
- `rest / frontal / R4_post_intervention`：n=3，SampEn=0.6860
- `rest / midline / R1_baseline`：n=3，SampEn=0.5850
- `rest / midline / R2_fatigue1`：n=2，SampEn=0.6357
- `rest / midline / R3_fatigue2`：n=3，SampEn=0.6226
- `rest / midline / R4_post_intervention`：n=3，SampEn=0.6469
- `rest / parieto_occipital / R1_baseline`：n=3，SampEn=0.5573
- `rest / parieto_occipital / R2_fatigue1`：n=2，SampEn=0.5836
- `rest / parieto_occipital / R3_fatigue2`：n=3，SampEn=0.5632
- `rest / parieto_occipital / R4_post_intervention`：n=3，SampEn=0.5875

## 趋势摘要

- `exercise / central`：R3-R1 均值=0.0936，R1->R3 上升 3/3，下降 0/3；R4-R3 均值=-0.0507，有效 n=1。
- `exercise / frontal`：R3-R1 均值=0.0523，R1->R3 上升 2/3，下降 1/3；R4-R3 均值=-0.0520，有效 n=1。
- `exercise / midline`：R3-R1 均值=0.1696，R1->R3 上升 3/3，下降 0/3；R4-R3 均值=-0.0338，有效 n=1。
- `exercise / parieto_occipital`：R3-R1 均值=0.0599，R1->R3 上升 2/3，下降 1/3；R4-R3 均值=-0.0267，有效 n=1。
- `rest / central`：R3-R1 均值=0.1607，R1->R3 上升 2/2，下降 0/2；R4-R3 均值=0.0060，有效 n=2。
- `rest / frontal`：R3-R1 均值=0.1071，R1->R3 上升 1/2，下降 1/2；R4-R3 均值=-0.0124，有效 n=2。
- `rest / midline`：R3-R1 均值=0.0490，R1->R3 上升 2/2，下降 0/2；R4-R3 均值=-0.0032，有效 n=2。
- `rest / parieto_occipital`：R3-R1 均值=0.0260，R1->R3 上升 2/2，下降 0/2；R4-R3 均值=-0.0289，有效 n=2。

## 初步判断

如果样本熵能够稳定衡量连续空管作业疲劳水平，理想情况下应在 `R1 -> R2 -> R3` 期间表现出较一致的方向，例如随疲劳加深而下降或上升，并且这种方向应在多个被试和关键 ROI 中重复出现。当前试探性结果需要重点看 `R3-R1` 的方向一致性，而不是只看运动与静息恢复窗口的差异。

本次少量被试结果显示，样本熵在 `R1 -> R3` 疲劳诱发阶段总体更偏向上升，而不是下降。尤其是运动条件下的 `central` 和 `midline` ROI 均为 3/3 上升，`parieto_occipital` 为 2/3 上升；静息条件下多数 ROI 也呈现有效被试中上升多于下降。这个结果提示：样本熵可能对连续作业过程中的脑电复杂度变化有敏感性，但它不应被简单解释为“样本熵越高 = 疲劳越低”或“样本熵越高 = 恢复越好”。

这也解释了为什么恢复窗口中运动后样本熵高于静息需要谨慎解读：如果疲劳诱发阶段样本熵本身也可能升高，那么运动后样本熵升高未必直接代表疲劳降低，它更可能反映运动干预后的觉醒水平、脑电复杂度或神经动态调节。因此，当前更稳妥的结论是：样本熵可以作为疲劳/恢复过程中 EEG 复杂度变化的候选机制指标，但暂时不能单独作为疲劳水平的直接量尺。
