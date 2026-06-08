# AGENTS.md

## 项目定位

本工作区用于毕业论文相关的多模态认知疲劳研究。当前不再把“运动 vs 静息干预对比”视为唯一主线，而是将项目拆分为 3 条并行方向：

1. `运动 vs 静息` 干预对比分析
2. `脑电疲劳图论分析`
3. `脑电疲劳熵分析`

这 3 条方向可以并行推进、分别写作、后期再整合。后续任何分析、脚本修改、图表生成、论文草稿更新，都应先判断自己属于哪一条方向，再进入对应分支和 worktree 工作。

## 总体原则

- 所有分析产物统一放在 `Analysis/` 下。
- 不主动把 `Analysis/` 改名为 `Analysis`，避免破坏既有脚本路径。
- 行为时间戳是多模态对齐的主时钟；后续如扩展到 `ECG`、`sEMG`、`呼吸`，仍以行为时间锚点优先。
- 如果存在缺失、断连、改名、重录、多段录制、元数据不一致等问题，优先采用：
  - 审计记录
  - 时间戳对齐
  - 排除或部分纳入
  - 敏感性分析
- 不伪造、不克隆、不静默覆盖缺失被试数据；如确需伪造或克隆，必须先征得用户明确同意，并清楚标注。
- 结果表述默认采用保守口径，避免把探索性趋势写成正式显著性结论。

## 原始数据访问约束

- 未经用户明确批准，不批量读取全部原始生理数据。
- 读取原始 `.eeg`、`.xls`、`.xlsx` 前，需要用户明确同意。
- 可优先使用已生成的汇总表、审计表、摘要文档和图表，避免无必要反复扫描原始文件。
- 已获批准的特殊修复事项：
  - 可在必要时修正 BrainVision 头文件内的 `DataFile` / `MarkerFile` 引用，使其与实际磁盘文件名一致。
  - 任何此类修复都应明确记录触及了哪些文件。

## 目录与命名约定

### 被试目录

- `Subject_*`
  - `behavior` / `behavior_s`：行为任务数据
  - `physio` / `physio_s`：EEG / ECG / sEMG / 呼吸等生理数据
  - `vision` / `vision_s`：面部疲劳特征数据

### 条件判断

- 条件判断以目录为准：
  - `behavior`、`physio`、`vision` 通常对应 `静息`
  - `behavior_s`、`physio_s`、`vision_s` 通常对应 `运动`
- 文件名中的 `s`、`s1`、`s2`、`1`、`Untitled`、`cog`、`S2` 等只视为同条件下的分段名，不单独用来反推条件。
- 文件名或文件夹名带 `s` / `_s` 的经验规则只可作为辅助手段，必须结合时间戳和实验流程核对。

### 行为时间锚点

- `R1`：基线
- `R2`：第一轮疲劳诱发后
- `R3`：第二轮疲劳诱发后
- `R4`：干预后

### 正式盘点范围

- 正式范围仅包含 `Subject_01` 到 `Subject_15`
- 排除：
  - `Subject_00*` 预实验
  - `Subject_0# - 副本*`
  - `Test_*`
- 如果后续任务要纳入这些目录，必须在分析说明里单独声明。

## 三条研究方向

### 方向 A：运动 vs 静息干预对比分析

这是当前论文中最直观、最容易组织结果段的一条线，但它只是 `3` 条方向中的一条，不应默认覆盖全部分析工作。

#### 关注点

- 比较被试完成 `2 小时` 模拟空管管制任务后，`运动` 与 `静息` 两种干预方式对疲劳恢复的差异。
- 行为指标优先：
  - `PVT`
  - `Stroop`
  - `1-back`
- 当前最稳妥的比较窗口是 `R3 -> R4` 恢复变化。
- EEG 在这一方向里主要作为机制解释支持，不默认要求上分类模型。

#### 当前基线结论

- 疲劳诱发总体上是成功的。
- 行为层面当前最稳妥的写法是聚焦 `R3 -> R4`。
- 现有趋势支持“运动恢复可能优于静息”，但样本量仍偏小，只能视为阶段性结果。

#### 当前可直接做配对 EEG 主分析的被试

- `Subject_03ysn+`
- `Subject_04fy+`
- `Subject_07qkz+`
- `Subject_11gzc+`
- `Subject_12wgl+`

#### 当前仅进入敏感性分析的被试

- `Subject_08lj++`

#### 已有高价值产物

- `Analysis/behavior_trend_analysis.py`
- `Analysis/behavior_trends/`
- `Analysis/eeg_behavior_combined_figures/`
- `Analysis/thesis_draft_stage1.md`
- `Analysis/thesis_results_interpretation_2026-05-30.md`

### 方向 B：脑电疲劳图论分析

这是一个独立方向，不要求所有图论指标都围绕“运动 vs 静息”配对比较展开。它也可以单独研究疲劳形成、疲劳维持、恢复阶段的网络拓扑变化。

#### 关注点

- 以 EEG 网络特征解释疲劳状态与恢复状态的差异。
- 可关注：
  - 功能连接
  - 图论拓扑指标
  - 疲劳阶段间网络重组
  - 干预前后网络恢复模式
- 允许先做方法探索、参数稳定性验证、图示化总结，再决定是否进入正式统计比较。

#### 工作约束

- 多段 EEG 必须显式拼接或分段处理，不能默认当作单段连续数据。
- 必须清楚记录连接构建方式、频段、阈值化策略、图指标定义。
- 不把 ROI 平均值投影图写成“源定位”或“皮层源成像”。

#### 当前相关目录

- `G_theoryOnFatigue/`
- `Analysis/graph_theory_figures/`
- `Analysis/eeg_connectivity_hotspots_2024_2026.md`

### 方向 C：脑电疲劳熵分析

这是一个独立方向，不应只被当作频谱分析的附属指标。熵指标可单独形成一条机制解释线，尤其适合讨论复杂度、信息不确定性和恢复状态变化。

#### 关注点

- 当前已跑通的是 ROI 级 `sample entropy`。
- 后续可扩展到：
  - 多时间窗对比
  - 疲劳阶段对比
  - 干预恢复对比
  - 其他复杂度指标
- 熵分析可以与行为恢复量联动，也可以单独作为 EEG 方向结果。

#### 当前基线方向

- `parieto_occipital sample_entropy`：`exercise` 高于 `rest`，且 `5/5` 配对主分析被试方向一致。
- `frontal sample_entropy`：组均值略高于 `rest`，但方向不完全一致。
- `central sample_entropy`：组均值略低于 `rest`，方向中等一致。
- `midline sample_entropy`：组均值接近零，方向不稳定。

#### 当前相关目录

- `Analysis/eeg_v1_extract_entropy.py`
- `Analysis/sample_entropy_fatigue_assessment/`
- `Analysis/eeg_v1/features_v1/`

## 已知数据问题

- 行为文件内的 `summary` 结果不能直接无条件信任。
- `1-back` 常见 `51` 行记录，通常有 `1` 行 `corr=None`，正式统计应以 `trial` 级重算为准。
- 至少有 `1` 个文件出现过重复 `1-back block`，需要单独审计。
- 生理数据存在断连、重录、多段录制、覆盖率不齐等问题。
- 面部数据中的 `哈欠` 指标在本实验里不稳定，不适合作为主指标。
- 部分 BrainVision 文件曾被手动改名，可能导致 `.vhdr` / `.vmrk` 内部引用与磁盘文件名不一致。
- 同一条件目录中的多段 EEG 应按 `.vmrk` / `New Segment` 时间进入同一 session 对齐流程。

## EEG 环境约定

### 推荐环境

- 环境路径：`D:\27004\Fatigue_Experiment_Data\.conda\envs\eeg-py311`
- Python：`3.11.15`

### MNE 运行隔离

- 使用：`Analysis/eeg_runtime_env.py`
- 任何 `MNE` 脚本都应在 `import mne` 前执行：

```python
from eeg_runtime_env import prepare_eeg_runtime_env
prepare_eeg_runtime_env()
import mne
```

- 工作区内对应目录：
  - `.runtime/mne_home_root`
  - `.runtime/mne_data`
  - `.runtime/joblib_temp`

## Git / Worktree 管理规则

后续采用“`一个研究方向 = 一个长期分支 = 一个独立 worktree`”的方式管理。

### 基本规则

- 不在同一个 worktree 里混做 2 条以上研究方向的实质性修改。
- 进入任务前，先判断任务属于哪条方向，再切到对应 worktree。
- 共享基础设施修改应单独处理，避免把图论、熵、干预对比的改动缠在一起。
- 同一方向的脚本、图、说明文档尽量在同一分支内闭环推进。

### 建议分支命名

- `direction/behavior-intervention`
- `direction/eeg-graph-theory`
- `direction/eeg-entropy`
- 如需共享基础设施，可额外使用：
  - `infra/shared-analysis`

### 建议提交前缀

- `[behavior]`
- `[graph]`
- `[entropy]`
- `[infra]`

### 建议 worktree 用法

- 主工作树保持相对稳定，只放已确认的公共版本。
- 各方向分别建立独立 worktree。
- 若某次任务同时影响多个方向，优先把公共部分拆到 `infra/shared-analysis`，再分别合入各方向分支。

## 当前写作定位

如果最终样本仍不完整，论文整体定位应保持为：

- 基于当前可用样本的探索性 / 阶段性研究
- 行为恢复结果、图论结果、熵结果可分别成段，再做整合讨论
- 对缺失、断连、重录、覆盖率不足等问题做透明说明
- 不做不诚实处理，不对结论做超出样本支持范围的夸大

## 备注

- 后续 agent 在动手前，应先判断当前请求主要属于：
  - `运动 vs 静息干预对比`
  - `脑电疲劳图论`
  - `脑电疲劳熵`
- 如果请求跨越多个方向，应先说明哪些部分属于共享基础设施，哪些部分属于各方向独立分析。
- 新增图表、表格、草稿时，文件名和目录名应尽量能直接体现所属方向，减少混淆。

