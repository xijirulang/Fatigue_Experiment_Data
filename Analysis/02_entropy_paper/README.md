# Entropy Complexity Paper

本目录服务第一篇小论文：模拟空管任务后运动与静息恢复的 EEG 复杂度差异。

## 论文主线

连续模拟空管任务诱发疲劳；运动干预在 `PVT median RT` 等行为指标上呈现更积极的恢复趋势；恢复窗口内运动条件的 `parieto_occipital sample_entropy` 高于静息，提示运动可能促进视觉-注意相关神经动态复杂度恢复。

## 证据边界

- 行为主证据：`R3 -> R4` 的 `PVT median RT` 恢复变化。
- 行为趋势证据：`1-back RT`、`Stroop RT`。
- 不宜作为运动优于静息证据：主观疲劳 `SP`、多数准确率指标。
- EEG 主指标：`parieto_occipital sample_entropy`。
- 关键解释边界：样本熵不能直接、单独、线性表征疲劳程度；它更适合作为 EEG 复杂度和恢复调节状态指标。

## 子目录

- `scripts/`：小论文相关分析脚本。
- `data/`：由现有汇总结果整理出的轻量 CSV。
- `figures/`：投稿图。
- `tables/`：投稿表。
- `drafts/`：摘要、正文草稿和结果解释。
- `notes/`：文献笔记和解释边界。

## 脚本说明

- `scripts/sample_entropy_fatigue_assessment.py` 只读取已生成的汇总 CSV，不读取原始 EEG 或行为原始表。
- `scripts/pilot_stage_sample_entropy.py` 是阶段样本熵试探脚本，会读取少量原始 BrainVision EEG；运行前需要确认用户已批准原始 EEG 访问。
