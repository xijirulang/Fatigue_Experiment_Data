# 阶段样本熵扩展可行性审计

## 审计目的

本审计用于在读取更多原始 EEG 前，确认哪些被试和条件具备 R1/R2/R3 阶段样本熵分析条件。该脚本只读取已有轻量 CSV，不读取 `.eeg`、`.vhdr`、`.xls` 或 `.xlsx` 原始文件。

## 纳入规则

- 阶段窗口：R1 基线、R2 第一轮疲劳诱导后、R3 第二轮疲劳诱导后；R4 仅作为恢复扩展。
- EEG 覆盖率阈值：`coverage_ratio >= 0.80`。
- epoch 长度：`30` 秒。
- 每个 subject-condition-stage 至少需要 `3` 个候选 epoch。
- 正式提取时每阶段最多保留 `3` 个 epoch，用于控制不同被试的贡献权重。

## 各阶段可用数量

- exercise / R1：17 个 subject-condition 可用
- rest / R1：11 个 subject-condition 可用
- exercise / R2：18 个 subject-condition 可用
- rest / R2：14 个 subject-condition 可用
- exercise / R3：18 个 subject-condition 可用
- rest / R3：14 个 subject-condition 可用
- exercise / R4：11 个 subject-condition 可用
- rest / R4：8 个 subject-condition 可用

## R1-R3 疲劳链条完整的 subject-condition

共 `28` 个 subject-condition 具备 R1/R2/R3 完整分析条件。

- Subject_01gtz- / rest：计划 R1-R3 epoch 9 个；S-P R3-R1=1.000，PVT R3-R1=-16.000 ms
- Subject_02zbh+ / exercise：计划 R1-R3 epoch 9 个；S-P R3-R1=4.000，PVT R3-R1=16.500 ms
- Subject_02zbh+ / rest：计划 R1-R3 epoch 9 个；S-P R3-R1=3.000，PVT R3-R1=17.500 ms
- Subject_03ysn+ / exercise：计划 R1-R3 epoch 9 个；S-P R3-R1=2.000，PVT R3-R1=35.000 ms
- Subject_04fy+ / exercise：计划 R1-R3 epoch 9 个；S-P R3-R1=1.000，PVT R3-R1=-5.500 ms
- Subject_04fy+ / rest：计划 R1-R3 epoch 9 个；S-P R3-R1=1.000，PVT R3-R1=-4.000 ms
- Subject_05hjz- / rest：计划 R1-R3 epoch 9 个；S-P R3-R1=2.000，PVT R3-R1=-8.000 ms
- Subject_06kzk- / rest：计划 R1-R3 epoch 9 个；S-P R3-R1=0.000，PVT R3-R1=15.000 ms
- Subject_07qkz+ / exercise：计划 R1-R3 epoch 9 个；S-P R3-R1=2.000，PVT R3-R1=15.500 ms
- Subject_07qkz+ / rest：计划 R1-R3 epoch 9 个；S-P R3-R1=3.000，PVT R3-R1=42.000 ms
- Subject_08lj+ / exercise：计划 R1-R3 epoch 9 个；S-P R3-R1=2.000，PVT R3-R1=15.500 ms
- Subject_08lj+ / rest：计划 R1-R3 epoch 9 个；S-P R3-R1=3.000，PVT R3-R1=-11.000 ms
- Subject_09hw- / exercise：计划 R1-R3 epoch 9 个；S-P R3-R1=1.000，PVT R3-R1=-13.000 ms
- Subject_10lyr+ / exercise：计划 R1-R3 epoch 9 个；S-P R3-R1=2.000，PVT R3-R1=19.000 ms
- Subject_10lyr+ / rest：计划 R1-R3 epoch 9 个；S-P R3-R1=2.000，PVT R3-R1=33.500 ms
- Subject_11gzc+ / exercise：计划 R1-R3 epoch 9 个；S-P R3-R1=3.000，PVT R3-R1=81.000 ms
- Subject_11gzc+ / rest：计划 R1-R3 epoch 9 个；S-P R3-R1=3.000，PVT R3-R1=45.000 ms
- Subject_12wgl+ / exercise：计划 R1-R3 epoch 9 个；S-P R3-R1=3.000，PVT R3-R1=61.500 ms
- Subject_12wgl+ / rest：计划 R1-R3 epoch 9 个；S-P R3-R1=5.000，PVT R3-R1=16.000 ms
- Subject_13xzh- / exercise：计划 R1-R3 epoch 9 个；S-P R3-R1=2.000，PVT R3-R1=-3.000 ms
- Subject_14yyw / exercise：计划 R1-R3 epoch 9 个；S-P R3-R1=4.000，PVT R3-R1=35.000 ms
- Subject_14yyw / rest：计划 R1-R3 epoch 9 个；S-P R3-R1=2.000，PVT R3-R1=8.500 ms
- Subject_15tsc+ / exercise：计划 R1-R3 epoch 9 个；S-P R3-R1=3.000，PVT R3-R1=-12.500 ms
- Subject_18csy / exercise：计划 R1-R3 epoch 9 个；S-P R3-R1=3.000，PVT R3-R1=15.000 ms
- Subject_19lyx / exercise：计划 R1-R3 epoch 9 个；S-P R3-R1=2.000，PVT R3-R1=9.000 ms
- Subject_20lyq / exercise：计划 R1-R3 epoch 9 个；S-P R3-R1=4.000，PVT R3-R1=-1.000 ms
- Subject_21qjy / exercise：计划 R1-R3 epoch 9 个；S-P R3-R1=3.000，PVT R3-R1=17.500 ms
- Subject_22tzl / exercise：计划 R1-R3 epoch 9 个；S-P R3-R1=3.000，PVT R3-R1=43.000 ms

## 配对条件可用性

同时具备 rest 和 exercise 的 R1-R3 完整链条被试数：`8`。

配对被试：Subject_02zbh+, Subject_04fy+, Subject_07qkz+, Subject_08lj+, Subject_10lyr+, Subject_11gzc+, Subject_12wgl+, Subject_14yyw。

## 下一步授权点

若要真正扩展样本熵结果，需要读取上述 subject-condition 对应窗口覆盖的少量 BrainVision EEG epoch。建议先按本审计表中的 R1-R3 完整链条运行，不一次性读取所有原始生理数据。
