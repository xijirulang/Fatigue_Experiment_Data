# 多段原始生理数据合并摘要

## 处理原则

- 仅处理正式 `Subject_*` 目录，跳过副本和测试目录。
- 对每个 `physio` / `physio_s` 目录内的多个 BrainVision 段，按原始 `New Segment` 时间排序后拼接。
- 合并不做滤波、重采样、插值或信号修正。
- 合并后的 marker 保留各原始段起点作为边界，并保留原始非 `New Segment` marker。
- 后续切窗仍需按行为时间戳确认有效窗口，不能把拼接点视为无缝连续信号。

## 状态计数

- `merged`: 11
- `skipped`: 33

## 明细

- `Subject_01gtz-/physio`: merged，来源 3 段，顺序 `Untitled.vhdr; Untitled2.vhdr; s.vhdr`，原因 `ok`
- `Subject_03ysn+/physio`: merged，来源 2 段，顺序 `1.vhdr; 2.vhdr`，原因 `ok`
- `Subject_07qkz+/physio_s`: merged，来源 4 段，顺序 `s.vhdr; s2.vhdr; s1.vhdr; cog.vhdr`，原因 `ok`
- `Subject_08lj+/physio_s`: merged，来源 4 段，顺序 `s.vhdr; s1.vhdr; s2.vhdr; s3.vhdr`，原因 `ok`
- `Subject_09hw-/physio_s`: merged，来源 3 段，顺序 `s_jingxi.vhdr; s1.vhdr; s2.vhdr`，原因 `ok`
- `Subject_10lyr+/physio_s`: merged，来源 4 段，顺序 `s.vhdr; s1.vhdr; s2.vhdr; s3.vhdr`，原因 `ok`
- `Subject_11gzc+/physio`: merged，来源 2 段，顺序 `1.vhdr; 2.vhdr`，原因 `ok`
- `Subject_11gzc+/physio_s`: merged，来源 2 段，顺序 `s1.vhdr; s2.vhdr`，原因 `ok`
- `Subject_14yyw/physio_s`: merged，来源 2 段，顺序 `s.vhdr; s1.vhdr`，原因 `ok`
- `Subject_15tsc+/physio_s`: merged，来源 3 段，顺序 `1.vhdr; s1.vhdr; S2.vhdr`，原因 `ok`
- `Subject_18csy/physio_s`: merged，来源 2 段，顺序 `s.vhdr; s2.vhdr`，原因 `ok`
