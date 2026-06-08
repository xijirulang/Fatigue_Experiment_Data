# AGENTS.md

## 项目概况

本工作区存放的是毕业论文相关的多模态认知疲劳实验数据。研究核心问题是：

- 比较被试在完成 `2 小时` 模拟空管管制任务后，`运动` 与 `静息` 两种干预方式对认知疲劳恢复效果的差异。
- 主要行为结果指标为 `PVT`、`Stroop`、`1-back` 的反应时变化。
- `EEG` 的定位是解释行为变化背后的机制，不是第一步就直接做分类模型。
- 应用目标是为管制员排班间歇的休息方式提供建议。

## 原始数据与操作约束

- 未经用户明确批准，不批量读取全部原始生理数据。
- 读取原始 `.eeg`、`.xls`、`.xlsx` 前，需要用户明确同意。
- 不伪造、不克隆、不静默覆盖缺失被试数据，如果需要伪造或克隆，必须先征得用户同意，并且明确标注。
- 如果存在缺失、断连、改名或元数据不一致问题，优先采用：
  - 审计记录
  - 时间戳对齐
  - 排除或部分纳入
  - 敏感性分析
- 所有分析产物统一放在 `Anlysis/` 下。

## 目录与命名约定

- `Subject_*`
  - `behavior` / `behavior_s`：行为任务数据
  - `physio` / `physio_s`：EEG/ECG/sEMG/呼吸等生理数据
  - `vision` / `vision_s`：面部疲劳特征数据
- 条件命名经验规则：
  - 文件名或文件夹名带 `s` / `_s` 的通常对应 `运动`
  - 不带 `s` 的通常对应 `静息`
  - 该规则不是绝对规则，必须结合时间戳和实验流程核对
- 行为时间锚点：
  - `R1`：基线
  - `R2`：第一轮疲劳诱发后
  - `R3`：第二轮疲劳诱发后
  - `R4`：干预后

## 已知数据问题

- 行为文件内的 `summary` 结果不能直接无条件信任。
- `1-back` 常见 `51` 行记录，通常有 `1` 行 `corr=None`，正式统计应以 `trial` 级重算为准。
- 至少有 `1` 个文件出现过重复 `1-back block`，需要单独审计。
- 生理数据存在断连、重录、多段录制、覆盖率不齐等问题。
- 面部数据中的 `哈欠` 指标在本实验里不稳定，不适合作为主指标。
- 部分 BrainVision 文件曾被手动改名，导致 `.vhdr` / `.vmrk` 内部引用与磁盘文件名不一致。

## 已完成工作

### 1. 行为趋势分析

已生成：

- `Anlysis/behavior_trend_analysis.py`
- `Anlysis/behavior_trends/behavior_session_metrics.csv`
- `Anlysis/behavior_trends/behavior_recovery_deltas.csv`
- `Anlysis/behavior_trends/behavior_trend_summary.md`

当前阶段性判断：

- 疲劳诱发总体上是成功的。
- 当前最稳妥的行为比较是看 `R3 -> R4` 的恢复变化。
- 现有趋势支持“运动恢复可能优于静息”，但样本量仍偏小，结论只能视为阶段性结果。

### 2. BrainVision 内部引用修复

用户已明确批准修改 `.vhdr` / `.vmrk` 内部 `DataFile` / `MarkerFile` 引用，以匹配实际磁盘文件名。

已修复文件：

- `Subject_01gtz/physio/s.vmrk`
- `Subject_03ysn+/physio_s/s.vhdr`
- `Subject_03ysn+/physio_s/s.vmrk`
- `Subject_04fy+/physio/1.vhdr`
- `Subject_04fy+/physio/1.vmrk`
- `Subject_07qkz+/physio_s/s2.vhdr`
- `Subject_07qkz+/physio_s/s2.vmrk`
- `Subject_08lj++/physio/1.vhdr`
- `Subject_08lj++/physio/1.vmrk`
- `Subject_10lyr/physio_s/s3.vhdr`
- `Subject_10lyr/physio_s/s3.vmrk`

同时，`Anlysis/eeg_inventory_alignment.py` 中仍保留了“同目录同名回退”逻辑，用于兼容后续可能再次出现的手动改名情况。

### 3. EEG 盘点与行为对齐

已生成：

- `Anlysis/eeg_inventory_alignment.py`
- `Anlysis/eeg_inventory/eeg_file_inventory.csv`
- `Anlysis/eeg_inventory/eeg_marker_summary.csv`
- `Anlysis/eeg_inventory/eeg_behavior_alignment.csv`
- `Anlysis/eeg_inventory/eeg_usable_windows.md`

这些文件用于判断各被试各条件在 `R3 结束 -> R4 开始` 恢复窗口内是否存在足够的 EEG 覆盖。

### 4. 原始 EEG 试读与轻量预处理验证

已生成：

- `Anlysis/eeg_trial_preprocess_validation.py`
- `Anlysis/eeg_trial_validation/eeg_trial_validation_metrics.csv`
- `Anlysis/eeg_trial_validation/eeg_trial_validation_channel_stats.csv`
- `Anlysis/eeg_trial_validation/eeg_trial_validation_summary.md`

已验证的代表性 session：

- `Subject_04fy+ / rest`
- `Subject_04fy+ / exercise`
- `Subject_03ysn+ / exercise`
- `Subject_07qkz+ / exercise`

验证结论：

- 修复头文件后，原始 `.eeg` 可按行为时间窗成功读取。
- 单段与多段录制都可进入分析流程，但多段必须显式拼接或分段处理。
- 当前数据适合先做保守、稳健的 ROI 级分析。

### 5. EEG V1 方案已固定

已生成：

- `Anlysis/eeg_analysis_v1_config.toml`
- `Anlysis/eeg_analysis_v1_skeleton.py`
- `Anlysis/eeg_v1/eeg_v1_session_plan.csv`
- `Anlysis/eeg_v1/eeg_v1_epoch_plan.csv`
- `Anlysis/eeg_v1/eeg_v1_feature_template.csv`
- `Anlysis/eeg_v1/eeg_v1_summary.md`

当前已固定的分析策略：

- 关键恢复窗口：`R3 结束 -> R4 开始`
- 固定切段：`30 s`、无重叠
- 主分析纳入：窗口覆盖率 `>= 0.80`
- 敏感性分析纳入：窗口覆盖率 `>= 0.50`
- 每个 `subject-condition` 至少 `3` 个 clean epoch
- 主滤波：`1-40 Hz`
- 敏感性滤波：`0.5-40 Hz`
- 频谱特征：
  - `theta`、`alpha`、`beta` 相对功率
  - `theta/alpha`
  - `theta/beta`
- 熵指标：
  - 在 `1-40 Hz` 清洗后宽频 EEG 上计算 ROI 级样本熵
- 空间层级：
  - `frontal`
  - `central`
  - `parieto_occipital`
  - `midline`
- 先不区分左右半球
- 连接分析不是当前第一优先级

### 6. 被试完成度盘点

已生成：

- `Anlysis/subject_completion_audit.py`
- `Anlysis/subject_audit/subject_completion_overview.csv`
- `Anlysis/subject_audit/subject_completion_overview.md`

当前汇总：

- `missing_exercise_session`: `4`
- `missing_rest_session`: `5`
- `paired_ready_main`: `5`
- `paired_ready_with_sensitivity`: `1`

优先补实验对象：

- `Subject_01gtz`
- `Subject_02zbh`
- `Subject_05hjz`
- `Subject_06kzk`
- `Subject_09hw`
- `Subject_10lyr`
- `Subject_13xzh`
- `Subject_14yyw`
- `Subject_15tsc`

当前已经可以直接做配对 EEG 主分析的被试：

- `Subject_03ysn+`
- `Subject_04fy+`
- `Subject_07qkz+`
- `Subject_11gzc+`
- `Subject_12wgl+`

### 6.1 2026-05-30 盘点规则更新

本轮新增并重跑：

- `Anlysis/behavior_trend_analysis.py`
- `Anlysis/eeg_inventory_alignment.py`
- `Anlysis/eeg_analysis_v1_skeleton.py`
- `Anlysis/subject_completion_audit.py`

本轮固定的盘点规则：

- 正式盘点范围只包含 `Subject_01` 到 `Subject_15`，排除 `Subject_00*` 预实验和 `Subject_0# - 副本*`
- `behavior` / `behavior_s` 的条件判断以目录为准，不再用文件名前缀 `s-` 反推条件
- `physio` / `physio_s` 的条件判断以目录为准，文件名 `s / s1 / 1 / Untitled / cog / S2` 只当作同条件下的分段名称
- 同一条件目录中的多段 EEG 按 `.vmrk` / `New Segment` 时间进入同一 session 对齐流程

本轮重跑后的最新状态：

- `behavior_session_metrics.csv` 共分析 `84` 个行为 session 文件
- `eeg_file_inventory.csv` 共盘点 `44` 个 EEG 段
- `eeg_v1_session_plan.csv` 当前共有 `21` 个 `subject-condition` session 进入 V1 计划表
- 其中 `21` 个 session 已达到“可进入下一步”的标准

重要说明：

- 上述 `21` 个 session 是最新的盘点与计划结果
- `features_v1/` 下既有频谱与熵特征文件仍对应上一轮 `11` 个 session 的正式提取结果
- 如果要把 `Subject_11gzc+`、`Subject_12wgl+` 以及其余新增 session 纳入 EEG 特征与配对图表，需要后续重新跑 `eeg_analysis_v1_extract_features.py`、`eeg_v1_extract_entropy.py` 和相关汇总脚本

### 7. EEG V1 正式特征提取已跑通

已生成：

- `Anlysis/eeg_analysis_v1_extract_features.py`
- `Anlysis/eeg_v1/features_v1/eeg_v1_epoch_features.csv`
- `Anlysis/eeg_v1/features_v1/eeg_v1_session_features.csv`
- `Anlysis/eeg_v1/features_v1/eeg_v1_feature_extraction_summary.md`

当前正式结果：

- `Sessions selected`: `11`
- `Epochs processed`: `610`
- `Entropy enabled`: `False`
- `Epoch feature rows`: `19370`
- `Session feature rows`: `440`

说明：

- 这轮先完成了主频谱特征与比值指标提取。
- 样本熵已在后续独立脚本中单独批处理，避免与频谱流程耦合。

### 8. 配对被试 EEG 首轮方向性摘要

已新增：

- `Anlysis/eeg_v1_paired_summary.py`
- `Anlysis/eeg_v1/features_v1/eeg_v1_paired_subject_deltas.csv`
- `Anlysis/eeg_v1/features_v1/eeg_v1_paired_group_summary.csv`
- `Anlysis/eeg_v1/features_v1/eeg_v1_paired_summary.md`

当前纳入的配对被试：

- `Subject_03ysn+`
- `Subject_04fy+`
- `Subject_07qkz+`

当前可直接关注的初步方向：

- `frontal theta_over_beta`：`exercise` 低于 `rest`，且 `3/3` 被试方向一致。
- `parieto_occipital theta_over_beta`：`exercise` 低于 `rest`，且 `3/3` 被试方向一致。
- `parieto_occipital theta`：`exercise` 低于 `rest`，且 `3/3` 被试方向一致。
- `parieto_occipital beta`：`exercise` 高于 `rest`，且 `3/3` 被试方向一致。

这些结果目前只能解释为“值得继续跟踪的恢复方向”，不能当作正式显著性结论。

### 9. EEG 样本熵已独立批处理完成

已新增：

- `Anlysis/eeg_v1_extract_entropy.py`
- `Anlysis/eeg_v1/features_v1/eeg_v1_entropy_epoch_features.csv`
- `Anlysis/eeg_v1/features_v1/eeg_v1_entropy_session_features.csv`
- `Anlysis/eeg_v1/features_v1/eeg_v1_entropy_summary.md`
- `Anlysis/eeg_v1/features_v1/eeg_v1_entropy_paired_subject_deltas.csv`
- `Anlysis/eeg_v1/features_v1/eeg_v1_entropy_paired_group_summary.csv`
- `Anlysis/eeg_v1/features_v1/eeg_v1_entropy_paired_summary.md`

本轮正式结果：

- `Sessions processed`: `11`
- `Epochs processed`: `610`
- `Epoch entropy rows`: `2029`
- `Session entropy rows`: `44`
- 当前环境下全量耗时约 `4-5 分钟`

样本熵的当前初步方向：

- `parieto_occipital sample_entropy`：`exercise` 高于 `rest`，且 `3/3` 配对被试方向一致。
- `central sample_entropy`：总体上 `exercise` 低于 `rest`，`2/3` 被试同向。
- `frontal sample_entropy`：组均值略高，但方向不一致。
- `midline sample_entropy`：组均值接近零差异，方向不稳定。

解释上可暂时理解为：

- 运动后枕顶区信号复杂度可能上升，值得与 `parieto_occipital beta` 升高、`theta/theta_over_beta` 下降一起联动解释。
- 但样本量仍然只有 `3` 个配对被试，当前仍只能作为探索性趋势。

### 10. 论文可用 EEG 图已生成

已新增：

- `Anlysis/eeg_v1_make_figures.py`
- `Anlysis/eeg_v1/figures_v1/eeg_v1_frequency_delta_heatmap.png`
- `Anlysis/eeg_v1/figures_v1/eeg_v1_key_subject_panels.png`
- `Anlysis/eeg_v1/figures_v1/eeg_v1_ratio_roi_profiles.png`
- `Anlysis/eeg_v1/figures_v1/eeg_v1_entropy_subject_panels.png`
- `Anlysis/eeg_v1/figures_v1/figure_manifest.md`

这些图的用途：

- `frequency_delta_heatmap`：总览 `exercise - rest` 在各 ROI、各频谱指标上的方向
- `key_subject_panels`：展示当前最值得写进结果段的被试内配对趋势
- `ratio_roi_profiles`：展示 `theta_over_alpha` 与 `theta_over_beta` 在 ROI 层面的形态
- `entropy_subject_panels`：展示 ROI 样本熵的被试内配对变化

### 11. ROI 头皮空间图已生成

已新增：

- `Anlysis/eeg_v1_make_roi_brain_figures.py`
- `Anlysis/eeg_v1/figures_v1/eeg_roi_sensor_layout.png`
- `Anlysis/eeg_v1/figures_v1/eeg_roi_masks_grid.png`
- `Anlysis/eeg_v1/figures_v1/eeg_v1_roi_projection_frequency.png`
- `Anlysis/eeg_v1/figures_v1/eeg_v1_roi_projection_entropy.png`

这些图的定位：

- `eeg_roi_sensor_layout`：总体展示 EEG 传感器 ROI 位置分布
- `eeg_roi_masks_grid`：分别展示 frontal / central / parieto_occipital / midline 的头皮传感器范围
- `eeg_v1_roi_projection_frequency`：把 ROI 级频谱结果以头皮投影形式可视化
- `eeg_v1_roi_projection_entropy`：把 ROI 级样本熵结果以头皮投影形式可视化

重要限制：

- 这些图是基于 ROI 平均值回投到头皮电极的“示意性空间图”
- 它们不是源定位图，不应表述为皮层源成像结果
- 正确写法应为：
  - `头皮 ROI 示意图`
  - `ROI-based scalp projection`
  - `ROI 级结果的头皮投影可视化`

### 12. 阶段性论文初稿已生成

已新增：

- `Anlysis/thesis_draft_stage1.md`

该文件定位：

- 基于当前已整理行为与 EEG 结果的中文论文初稿
- 结果部分只写已得到的数据
- 预测性内容单独放在“趋势预测与后续分析计划”中
- 当前仍缺少正式文献引用、统计检验段和多模态整合段

## 当前 EEG 环境状态

### 推荐环境

- 环境路径：`D:\27004\Fatigue_Experiment_Data\.conda\envs\eeg-py311`
- Python 版本：`3.11.15`

已安装核心库：

- `numpy 2.4.6`
- `scipy 1.17.1`
- `pandas 3.0.3`
- `matplotlib 3.10.9`
- `scikit-learn 1.8.0`
- `numba 0.65.1`
- `h5py 3.16.0`
- `openpyxl 3.1.5`
- `seaborn 0.13.2`
- `statsmodels 0.14.6`
- `antropy 0.2.2`
- `mne 1.12.1`
- `mne-bids 0.19.0`
- `mne-connectivity 0.8.1`

精确环境清单已导出到：

- `Anlysis/eeg_environment/eeg_py311_pip_freeze.txt`

### MNE 工作区隔离

已新增：

- `Anlysis/eeg_runtime_env.py`

作用：

- 将 `MNE` 的配置目录、数据目录、临时目录都固定到工作区内部
- 避免 `MNE` 默认写入 `C:\Users\27004\.mne\mne-python.json` 时触发权限问题

后续任何 `MNE` 脚本都应在 `import mne` 之前先执行：

```python
from eeg_runtime_env import prepare_eeg_runtime_env
prepare_eeg_runtime_env()
import mne
```

工作区内对应目录：

- `.runtime/mne_home_root`
- `.runtime/mne_data`
- `.runtime/joblib_temp`

额外验证：

- 已使用 `mne.io.read_raw_brainvision(..., preload=False)` 成功读取
  `Subject_04fy+/physio/1.vhdr`
- 当前 `MNE` 环境不仅可以导入，也可以直接读取 BrainVision 原始头文件并抽取片段数据

## 后续优先级

### 第一优先级

- 先用当前 `3` 个配对被试做完整的 `EEG + 行为` 初稿分析链条
- 先把能写进论文方法和结果的核心图表、表格做出来

### 第二优先级

- 整合 `EEG + 行为`，优先对齐 `R3 -> R4` 恢复量
- 做主分析与敏感性分析对照
- 形成论文结果段落的表述草稿

### 第三优先级

- 补做更多成对被试，优先补齐缺失条件
- 等成对样本增加后，再考虑连接分析和更复杂模型

## 当前建议的写作定位

如果最终样本仍不完整，论文应定位为：

- 基于当前可用样本的探索性/阶段性研究
- 以行为恢复结果为主结果
- 以 EEG 频谱与熵指标作为机制解释支持
- 对缺失与断连问题做透明说明，不做不诚实处理

## 备注

- `Anlysis/` 文件夹名当前沿用已有命名，不主动改名为 `Analysis`，以免影响已存在脚本路径。
- 后续如果继续上 `ECG/sEMG/呼吸`，仍应以行为时间戳作为主时钟对齐。

## 2026-05-30 主分析重跑更新

### 本轮改动

- 已修正 `behavior_trend_analysis.py`、`eeg_inventory_alignment.py`、`subject_completion_audit.py` 的盘点规则
- 正式盘点范围现只保留 `Subject_01` 到 `Subject_15`
- 排除 `Subject_00*` 预实验和 `Subject_0# - 副本*`
- `behavior/behavior_s` 条件判断现在只按目录，不再用文件名前缀 `s-` 反推条件
- `physio/physio_s` 条件判断现在只按目录，`s / s1 / 1 / Untitled / cog / S2` 都只作为同条件下的分段名

### 本轮重跑的脚本

- `Anlysis/behavior_trend_analysis.py`
- `Anlysis/eeg_inventory_alignment.py`
- `Anlysis/eeg_analysis_v1_skeleton.py`
- `Anlysis/subject_completion_audit.py`
- `Anlysis/eeg_analysis_v1_extract_features.py --statuses ready_main --skip-entropy`
- `Anlysis/eeg_v1_extract_entropy.py --statuses ready_main`
- `Anlysis/eeg_v1_paired_summary.py`
- `Anlysis/eeg_v1_make_figures.py`
- `Anlysis/eeg_v1_make_roi_brain_figures.py`

### 本轮正式结果

- `features_v1/eeg_v1_feature_extraction_summary.md`
  - `Sessions selected`: `19`
  - `Epochs processed`: `1076`
  - `Entropy enabled`: `False`
  - `Epoch feature rows`: `35596`
  - `Session feature rows`: `760`
- `features_v1/eeg_v1_entropy_summary.md`
  - `Sessions selected`: `19`
  - `Epochs processed`: `1076`
  - `Epoch feature rows`: `3686`
  - `Session feature rows`: `76`

### 当前可进入配对 EEG 主分析的被试

- `Subject_03ysn+`
- `Subject_04fy+`
- `Subject_07qkz+`
- `Subject_11gzc+`
- `Subject_12wgl+`

### 当前仅进入敏感性分析的被试

- `Subject_08lj++`

### 当前频谱方向性摘要（5 个配对主分析被试）

- `frontal theta_over_beta`：`exercise` 低于 `rest`，且 `5/5` 被试方向一致
- `parieto_occipital theta_over_beta`：`exercise` 低于 `rest`，且 `5/5` 被试方向一致
- `parieto_occipital beta`：`exercise` 高于 `rest`，且 `5/5` 被试方向一致
- `midline theta_over_beta`：`exercise` 低于 `rest`，`4/5` 被试同向
- `parieto_occipital theta_over_alpha`：`exercise` 低于 `rest`，`4/5` 被试同向

### 当前样本熵方向性摘要（5 个配对主分析被试）

- `parieto_occipital sample_entropy`：`exercise` 高于 `rest`，且 `5/5` 被试方向一致
- `frontal sample_entropy`：组均值略高于 `rest`，`3/5` 被试同向
- `central sample_entropy`：组均值略低于 `rest`，`3/5` 被试同向
- `midline sample_entropy`：组均值接近零，但方向不稳定

### 图表状态

- 已按这轮 `5` 个配对主分析被试更新：
  - `Anlysis/eeg_v1/figures_v1/eeg_v1_frequency_delta_heatmap.png`
  - `Anlysis/eeg_v1/figures_v1/eeg_v1_key_subject_panels.png`
  - `Anlysis/eeg_v1/figures_v1/eeg_v1_ratio_roi_profiles.png`
  - `Anlysis/eeg_v1/figures_v1/eeg_v1_entropy_subject_panels.png`
  - `Anlysis/eeg_v1/figures_v1/eeg_v1_roi_projection_frequency.png`
  - `Anlysis/eeg_v1/figures_v1/eeg_v1_roi_projection_entropy.png`

### 重要说明

- 本轮频谱特征提取明确使用了 `--skip-entropy`
- 原因是主特征脚本内置的 `sample_entropy_naive` 在 session 增加后运行时间过长
- 正式熵结果已改由独立脚本 `eeg_v1_extract_entropy.py` 生成
- 因此当前 `features_v1/` 下的频谱与熵结果已经与最新的 `19` 个 `ready_main` session 对齐
