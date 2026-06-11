# 阶段样本熵正式扩展 epoch 计划

## 安全说明

本文件由 `stage_sample_entropy_analysis.py` 在未加 `--extract` 时生成。当前只读取审计表和行为汇总表，未读取原始 EEG。

## 当前参数

- scope：`fatigue-ready`
- stages：`R1, R2, R3`
- include_r4：`False`
- min_coverage：`0.80`
- epoch_length_s：`30`
- max_epochs_per_stage：`3`
- planned_epoch_total：`180`

## 纳入范围

Subject_01gtz/rest, Subject_02zbh/rest, Subject_03ysn+/exercise, Subject_04fy+/exercise, Subject_04fy+/rest, Subject_05hjz/rest, Subject_06kzk/rest, Subject_07qkz+/exercise, Subject_07qkz+/rest, Subject_08lj++/exercise, Subject_08lj++/rest, Subject_09hw/exercise, Subject_10lyr/exercise, Subject_11gzc+/exercise, Subject_11gzc+/rest, Subject_12wgl+/exercise, Subject_12wgl+/rest, Subject_13xzh/exercise, Subject_14yyw/exercise, Subject_15tsc/exercise

## 计划摘要

- exercise / R1_baseline：11 个 subject-condition，33 个 planned epoch
- exercise / R2_fatigue1：11 个 subject-condition，33 个 planned epoch
- exercise / R3_fatigue2：11 个 subject-condition，33 个 planned epoch
- rest / R1_baseline：9 个 subject-condition，27 个 planned epoch
- rest / R2_fatigue1：9 个 subject-condition，27 个 planned epoch
- rest / R3_fatigue2：9 个 subject-condition，27 个 planned epoch

## 下一步

如果用户批准读取上述计划中的 BrainVision EEG epoch，可使用相同命令增加 `--extract`。正式结果需要同时报告 epoch 计划、剔除原因、clean epoch 数、R1-R3 变化量和行为疲劳变化。
