# 脑电初步整理摘要

## 总体情况
- 脑电头文件数：44
- marker 记录数：80
- 有行为锚点的 subject-condition 组合数：21

## 条件分布
- 静息脑电段数：14
- 运动脑电段数：30

## 各被试与条件可用性
### Subject_01gtz / rest
- 行为 session 数：4
- EEG 段数：3
- 采样率：500.0
- 通道数：63
- 估算总录制时长：2.60 h
- marker 注释提示：
  - Untitled.vhdr: 1
  - Untitled2.vhdr: 1; 1; 1; xiuxi; xiuxi; playphone
- 关键恢复窗口 `R3结束->R4开始` 覆盖：good，覆盖率 100.00%，重叠段 Untitled2.vhdr
- 需要重点核查的窗口：
  - R4_post_intervention_behavior: partial，覆盖率 81.41%

### Subject_02zbh / exercise
- 行为 session 数：0
- EEG 段数：1
- 采样率：500.0
- 通道数：63
- 估算总录制时长：2.91 h
- 暂无行为锚点，当前只能做文件级台账，不能做正式阶段对齐。

### Subject_02zbh / rest
- 行为 session 数：4
- EEG 段数：1
- 采样率：500.0
- 通道数：63
- 估算总录制时长：2.63 h
- marker 注释提示：
  - 1.vhdr: xiiuxi
- 关键恢复窗口 `R3结束->R4开始` 覆盖：partial，覆盖率 93.63%，重叠段 1.vhdr
- 需要重点核查的窗口：
  - R1_baseline_behavior: partial，覆盖率 90.67%
  - R3_end_to_R4_start_intervention_window: partial，覆盖率 93.63%
  - R4_post_intervention_behavior: missing，覆盖率 0.00%

### Subject_03ysn+ / exercise
- 行为 session 数：4
- EEG 段数：1
- 采样率：500.0
- 通道数：63
- 估算总录制时长：2.83 h
- marker 注释提示：
  - s.vhdr: qixing; xiuxi
- 关键恢复窗口 `R3结束->R4开始` 覆盖：good，覆盖率 100.00%，重叠段 s.vhdr
- 需要重点核查的窗口：
  - R4_post_intervention_behavior: partial，覆盖率 60.24%

### Subject_03ysn+ / rest
- 行为 session 数：4
- EEG 段数：2
- 采样率：500.0
- 通道数：63
- 估算总录制时长：2.64 h
- marker 注释提示：
  - 1.vhdr: yijieduan
  - 2.vhdr: xiuxi; biyanxiuxi
- 关键恢复窗口 `R3结束->R4开始` 覆盖：partial，覆盖率 80.74%，重叠段 2.vhdr
- 需要重点核查的窗口：
  - R1_baseline_behavior: missing，覆盖率 0.00%
  - R2_end_to_R3_start_control_window: partial，覆盖率 91.52%
  - R3_end_to_R4_start_intervention_window: partial，覆盖率 80.74%
  - R4_post_intervention_behavior: missing，覆盖率 0.00%

### Subject_04fy+ / exercise
- 行为 session 数：4
- EEG 段数：4
- 采样率：500.0
- 通道数：63
- 估算总录制时长：2.77 h
- 关键恢复窗口 `R3结束->R4开始` 覆盖：partial，覆盖率 89.31%，重叠段 s1.vhdr; s2.vhdr; s3.vhdr
- 需要重点核查的窗口：
  - R3_end_to_R4_start_intervention_window: partial，覆盖率 89.31%
  - R4_post_intervention_behavior: missing，覆盖率 0.00%

### Subject_04fy+ / rest
- 行为 session 数：4
- EEG 段数：1
- 采样率：500.0
- 通道数：63
- 估算总录制时长：2.88 h
- marker 注释提示：
  - 1.vhdr: xiuxi; jingzuo
- 关键恢复窗口 `R3结束->R4开始` 覆盖：good，覆盖率 100.00%，重叠段 1.vhdr
- 需要重点核查的窗口：
  - R4_post_intervention_behavior: limited，覆盖率 43.41%

### Subject_05hjz / rest
- 行为 session 数：4
- EEG 段数：1
- 采样率：500.0
- 通道数：63
- 估算总录制时长：2.81 h
- marker 注释提示：
  - 1.vhdr: 1jieduan; xiuxi
- 关键恢复窗口 `R3结束->R4开始` 覆盖：good，覆盖率 100.00%，重叠段 1.vhdr
- 需要重点核查的窗口：
  - R1_baseline_behavior: partial，覆盖率 94.93%
  - R4_post_intervention_behavior: partial，覆盖率 59.87%

### Subject_06kzk / rest
- 行为 session 数：4
- EEG 段数：1
- 采样率：500.0
- 通道数：63
- 估算总录制时长：3.12 h
- 关键恢复窗口 `R3结束->R4开始` 覆盖：good，覆盖率 100.00%，重叠段 1.vhdr

### Subject_07qkz+ / exercise
- 行为 session 数：4
- EEG 段数：4
- 采样率：500.0
- 通道数：63
- 估算总录制时长：2.81 h
- marker 注释提示：
  - s.vhdr: USB Error - 09:25:59.334853
- 关键恢复窗口 `R3结束->R4开始` 覆盖：partial，覆盖率 83.49%，重叠段 s.vhdr; s1.vhdr; s2.vhdr
- 需要重点核查的窗口：
  - R3_end_to_R4_start_intervention_window: partial，覆盖率 83.49%
  - R4_post_intervention_behavior: partial，覆盖率 67.05%

### Subject_07qkz+ / rest
- 行为 session 数：4
- EEG 段数：1
- 采样率：500.0
- 通道数：63
- 估算总录制时长：2.89 h
- 关键恢复窗口 `R3结束->R4开始` 覆盖：good，覆盖率 100.00%，重叠段 1.vhdr
- 需要重点核查的窗口：
  - R1_baseline_behavior: partial，覆盖率 81.37%

### Subject_08lj++ / exercise
- 行为 session 数：4
- EEG 段数：4
- 采样率：500.0
- 通道数：63
- 估算总录制时长：2.84 h
- 关键恢复窗口 `R3结束->R4开始` 覆盖：partial，覆盖率 77.71%，重叠段 s1.vhdr; s2.vhdr; s3.vhdr
- 需要重点核查的窗口：
  - R3_end_to_R4_start_intervention_window: partial，覆盖率 77.71%
  - R4_post_intervention_behavior: missing，覆盖率 0.00%

### Subject_08lj++ / rest
- 行为 session 数：4
- EEG 段数：1
- 采样率：500.0
- 通道数：63
- 估算总录制时长：2.69 h
- marker 注释提示：
  - 1.vhdr: jingxi
- 关键恢复窗口 `R3结束->R4开始` 覆盖：partial，覆盖率 78.38%，重叠段 1.vhdr
- 需要重点核查的窗口：
  - R1_baseline_behavior: partial，覆盖率 87.72%
  - R3_end_to_R4_start_intervention_window: partial，覆盖率 78.38%
  - R4_post_intervention_behavior: missing，覆盖率 0.00%

### Subject_09hw / exercise
- 行为 session 数：4
- EEG 段数：3
- 采样率：500.0
- 通道数：63
- 估算总录制时长：3.03 h
- marker 注释提示：
  - s2.vhdr: jingxi; renzhi
- 关键恢复窗口 `R3结束->R4开始` 覆盖：partial，覆盖率 93.00%，重叠段 s1.vhdr; s2.vhdr
- 需要重点核查的窗口：
  - R3_end_to_R4_start_intervention_window: partial，覆盖率 93.00%

### Subject_10lyr / exercise
- 行为 session 数：4
- EEG 段数：4
- 采样率：500.0
- 通道数：63
- 估算总录制时长：2.90 h
- 关键恢复窗口 `R3结束->R4开始` 覆盖：partial，覆盖率 94.10%，重叠段 s.vhdr; s1.vhdr; s2.vhdr
- 需要重点核查的窗口：
  - R3_end_to_R4_start_intervention_window: partial，覆盖率 94.10%

### Subject_11gzc+ / exercise
- 行为 session 数：4
- EEG 段数：2
- 采样率：500.0
- 通道数：63
- 估算总录制时长：2.80 h
- marker 注释提示：
  - s2.vhdr: yundong; jingzuo; yundongjingxi; cog
- 关键恢复窗口 `R3结束->R4开始` 覆盖：good，覆盖率 98.74%，重叠段 s2.vhdr
- 需要重点核查的窗口：
  - R4_post_intervention_behavior: missing，覆盖率 0.00%

### Subject_11gzc+ / rest
- 行为 session 数：4
- EEG 段数：2
- 采样率：500.0
- 通道数：63
- 估算总录制时长：2.57 h
- 关键恢复窗口 `R3结束->R4开始` 覆盖：good，覆盖率 100.00%，重叠段 2.vhdr
- 需要重点核查的窗口：
  - R1_baseline_behavior: partial，覆盖率 82.66%
  - R1_end_to_R2_start_control_window: partial，覆盖率 72.68%

### Subject_12wgl+ / exercise
- 行为 session 数：4
- EEG 段数：1
- 采样率：500.0
- 通道数：63
- 估算总录制时长：2.90 h
- marker 注释提示：
  - s1.vhdr: cog; s1; xiuxi
- 关键恢复窗口 `R3结束->R4开始` 覆盖：good，覆盖率 100.00%，重叠段 s1.vhdr
- 需要重点核查的窗口：
  - R1_baseline_behavior: partial，覆盖率 89.96%

### Subject_12wgl+ / rest
- 行为 session 数：4
- EEG 段数：1
- 采样率：500.0
- 通道数：63
- 估算总录制时长：2.86 h
- marker 注释提示：
  - s.vhdr: intervention
- 关键恢复窗口 `R3结束->R4开始` 覆盖：good，覆盖率 100.00%，重叠段 s.vhdr
- 需要重点核查的窗口：
  - R1_baseline_behavior: partial，覆盖率 91.58%

### Subject_13xzh / exercise
- 行为 session 数：4
- EEG 段数：1
- 采样率：500.0
- 通道数：63
- 估算总录制时长：2.90 h
- marker 注释提示：
  - s1.vhdr: intervention; posttest
- 关键恢复窗口 `R3结束->R4开始` 覆盖：good，覆盖率 100.00%，重叠段 s1.vhdr
- 需要重点核查的窗口：
  - R1_baseline_behavior: partial，覆盖率 92.38%

### Subject_14yyw / exercise
- 行为 session 数：4
- EEG 段数：2
- 采样率：500.0
- 通道数：63
- 估算总录制时长：2.87 h
- marker 注释提示：
  - s.vhdr: intervention
- 关键恢复窗口 `R3结束->R4开始` 覆盖：partial，覆盖率 93.50%，重叠段 s.vhdr; s1.vhdr
- 需要重点核查的窗口：
  - R3_end_to_R4_start_intervention_window: partial，覆盖率 93.50%
  - R4_post_intervention_behavior: partial，覆盖率 69.03%

### Subject_15tsc / exercise
- 行为 session 数：4
- EEG 段数：3
- 采样率：500.0
- 通道数：63
- 估算总录制时长：2.90 h
- marker 注释提示：
  - s1.vhdr: task1; intervention
- 关键恢复窗口 `R3结束->R4开始` 覆盖：good，覆盖率 97.69%，重叠段 s1.vhdr; S2.vhdr

## 下一步建议
- 优先选取 `R3结束->R4开始` 覆盖状态为 `good` 或 `partial` 的被试进入下一轮 EEG 处理。
- 在读取 `.eeg` 原始数据前，先根据本摘要挑选 2 到 3 个代表性被试做试读。
- 对存在 `USB Error`、多段重录或关键窗口覆盖不足的被试，后续需要单独建审计说明。