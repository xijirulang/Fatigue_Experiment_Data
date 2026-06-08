# 不同疲劳恢复状态 EEG 头皮地形图说明

## 分析定位

- 本文件夹用于探索性绘制不同恢复条件下的 EEG 头皮地形图。
- 当前图基于 `R3 结束 -> R4 开始` 恢复窗口，比较 `exercise` 与 `rest`。
- 图中数值来自逐电极相对频带功率或频带比值，先在每个被试-条件内跨 clean epoch 平均，再在配对被试间平均。
- 这些图是 scalp-level topography，不是源定位图，不能表述为某个皮层脑区被激活。

## 纳入范围

- 配对被试数：5
- 配对被试：Subject_03ysn+, Subject_04fy+, Subject_07qkz+, Subject_11gzc+, Subject_12wgl+
- 纳入 session 数：10
- 候选 epoch 数：570
- 滤波：主分析 `1-40 Hz`
- 切段：30 s，无重叠
- 伪迹剔除：沿用 EEG V1 主频谱特征脚本中的坏道和 epoch 剔除规则

## 输出文件

- `eeg_channel_frequency_features.csv`：epoch 级逐电极频谱特征
- `eeg_channel_session_features.csv`：subject-condition-channel 级均值
- `eeg_channel_paired_deltas.csv`：配对被试逐电极 exercise-rest 差异
- `figures/eeg_channel_topomap_theta.png`：eeg_channel_topomap_theta 地形图
- `figures/eeg_channel_topomap_beta.png`：eeg_channel_topomap_beta 地形图
- `figures/eeg_channel_topomap_theta_over_beta.png`：eeg_channel_topomap_theta_over_beta 地形图
- `figures/eeg_channel_topomap_theta_over_alpha.png`：eeg_channel_topomap_theta_over_alpha 地形图

## 论文写法建议

可以写为：为直观展示恢复窗口内 EEG 频谱特征的头皮空间分布，本研究基于标准 10-20 电极坐标绘制逐电极 scalp topography。该图仅用于传感器层面的空间可视化，不进行源定位解释。

## 当前图形可读出的方向

- `theta/beta` 差异图整体偏负，尤其前额区域更明显，和既有 ROI 结果中 `frontal theta_over_beta`、`parieto_occipital theta_over_beta` 在运动条件下更低的方向一致。
- `beta` 图可用于辅助观察运动条件下是否存在后部区域相对升高的空间趋势；正式表述仍应以 ROI 配对摘要为主。
- `theta` 与 `theta/alpha` 更适合做补充展示，避免单独拔高解释。

## 解释边界

- 当前样本量仍小，地形图主要用于辅助展示方向，不宜单独作为显著性证据。
- 差异图为 `exercise - rest`，正值表示运动条件更高，负值表示静息条件更高。
- 由于每个被试存在坏道剔除，个别电极的有效被试数可能略少于总体配对被试数。
- 样本熵逐电极 topomap 本轮暂不计算；当前熵结果仍建议使用已有 ROI 投影图。