# 基于图论的疲劳 EEG 分析阶段性总结

日期：2026-06-01

## 一、阶段目标

本阶段围绕“基于图论的疲劳脑电信号分析”方向展开，目标是在既有 EEG V1 频谱与样本熵结果基础上，进一步建立功能连接与图论指标分析链条，用于解释运动与静息两种干预方式在认知疲劳恢复中的神经网络机制差异。

参考思路主要来自 `G_theoryOnFatigue/参考文献.md` 中整理的 Lou et al. (2025) 研究：先比较频段活动，再基于 wPLI 构建功能连接矩阵，并计算全局效率、局部效率、聚类系数、特征路径长度、节点效率和度中心性等图论指标。

本阶段分析严格限定在当前可进入 EEG 主分析的 5 个配对被试：

- `Subject_03ysn+`
- `Subject_04fy+`
- `Subject_07qkz+`
- `Subject_11gzc+`
- `Subject_12wgl+`

原始 EEG 读取范围仅限上述被试的 BrainVision `.eeg` 数据；未读取 `.xls` 或 `.xlsx` 文件，行为耦合分析使用的是既有处理结果 `behavior_recovery_deltas.csv`。

## 二、项目结构与主要产物

本阶段在 `G_theoryOnFatigue/` 下建立了图论分析工作区：

- `configs/graph_theory_v1_config.toml`
- `scripts/build_dynamic_roi_trajectories.py`
- `scripts/build_connectivity_manifests.py`
- `scripts/extract_wpli_graph_metrics.py`
- `scripts/compare_node_scope_sensitivity.py`
- `scripts/summarize_density_sweep.py`
- `scripts/couple_graph_behavior_recovery.py`
- `docs/method_blueprint.md`
- `docs/graph_theory_results_summary.md`
- `docs/current_status.md`

主要结果文件位于 `G_theoryOnFatigue/data/processed/`，包括：

- `debiased_wpli_*`
- `wpli_*`
- `debiased_wpli_subject_common_*`
- `wpli_subject_common_*`
- `node_scope_sensitivity_summary.md`
- `density_sweep_sensitivity_summary.md`
- `graph_behavior_coupling_summary.md`

## 三、分析流程

### 1. 先行安全分析：动态 ROI 轨迹

在不读取原始 EEG 的前提下，先使用已有 epoch 级 ROI 特征表进行了动态 ROI 轨迹分析。该部分用于衔接既有频谱/熵结果与后续图论结果，但不被表述为功能连接分析。

主要方向为：

- `parieto_occipital theta_over_beta` 在运动后低于静息，`5/5` 被试方向一致。
- `frontal theta_over_beta` 在运动后低于静息，`5/5` 被试方向一致。
- `parieto_occipital beta` 在运动后高于静息，`5/5` 被试方向一致。
- `parieto_occipital sample_entropy` 在运动后高于静息，`5/5` 被试方向一致。

这些结果支持继续开展图论分析，但不能替代真正的功能连接矩阵。

### 2. 功能连接与图论主分析

正式图论分析读取 5 个配对被试的 clean EEG epoch，共 `459` 个 30 秒 epoch。

分析设置：

- 频段：`theta`、`alpha`、`beta`
- 连接指标：`debiased_wPLI` 与普通 `wPLI`
- 图节点：通道级 EEG sensor
- ROI 边摘要：`frontal`、`central`、`parieto_occipital`
- 主图密度：`0.20`
- 图指标：全局效率、局部效率、聚类系数、特征路径长度、节点强度、节点效率、度中心性

其中 wPLI 计算基于 analytic signal cross-product 的 imaginary part；密度阈值使用精确 top-k 选边，并记录实际 density。

### 3. fixed-node 敏感性分析

为避免 epoch 级坏道变化导致节点集合不一致，进一步进行了 fixed-node 敏感性分析。

规则为：对每个被试取 exercise/rest 条件共同通道，并剔除该被试任一 clean epoch 中曾被标记为坏道的通道。

固定节点数：

- `Subject_03ysn+`: `35`
- `Subject_04fy+`: `32`
- `Subject_07qkz+`: `34`
- `Subject_11gzc+`: `39`
- `Subject_12wgl+`: `37`

fixed-node 分析结果显示，alpha 频段的全局图指标方向较稳定，但 ROI 边差异明显减弱，因此当前更适合强调图层级结果，而不是强调某一条 ROI 边。

### 4. density sweep 阈值敏感性分析

在 fixed-node `debiased_wPLI` 基础上，进一步测试 `0.15`、`0.20`、`0.25`、`0.30` 四个图密度。

结果显示 alpha 频段的以下方向在四个 density 下均稳定：

- `global_efficiency`：运动低于静息
- `local_efficiency`：运动低于静息
- `node_strength_mean`：运动低于静息
- `characteristic_path_length`：运动高于静息
- `nodal_efficiency_mean`：运动低于静息

不稳定指标：

- `clustering_coefficient` 在不同 density 下方向变化，不宜作为核心结果。

因此，alpha 频段的图层级结果不仅通过 fixed-node 检查，也通过了密度阈值敏感性检查。

### 5. 图论-行为恢复耦合

最后，将 fixed-node `debiased_wPLI` alpha 图指标与行为恢复量进行探索性耦合。

行为恢复优势定义为：

- RT 指标：`rest R3->R4 delta - exercise R3->R4 delta`
- 准确率指标：`exercise R3->R4 delta - rest R3->R4 delta`
- 正值代表运动相对静息恢复更好

结果显示，在主密度 `0.20` 下，alpha graph shift score 与行为恢复不是单一同向关系：

- 与 RT 恢复优势呈负相关倾向，尤其是 PVT median RT 和 RT composite。
- 与 Stroop accuracy 恢复优势呈正相关倾向。
- 与 `1-back` accuracy 和 PVT accuracy 的关系较弱或不稳定。

该结果提示：alpha 图拓扑重构不宜简单解释为“越强越好”，更适合表述为运动恢复过程中的补偿性或策略转移相关网络变化，其对速度与准确率恢复的关系可能不同。

## 四、阶段性主要发现

当前最稳妥的 EEG 图论发现是：

1. 运动恢复相较静息恢复，在 alpha 频段表现出更低的全局效率、局部效率和节点强度，以及更高的特征路径长度。
2. 该方向在 variable-node、fixed-node 和 density sweep 中均较稳定。
3. ROI 边层面的连接差异在 fixed-node 后明显减弱，因此不应过度强调单条 ROI 边。
4. theta 频段可能存在不同方向的局部组织变化，但当前稳定性不如 alpha 图层级指标。
5. 图论变化与行为恢复之间存在任务维度差异：可能与准确率恢复同向，却与反应时恢复呈反向或权衡关系。

一句话概括：

> 当前结果支持“运动恢复并不是简单增强脑网络整合，而可能伴随 alpha 频段功能网络的重新配置；这种重新配置与行为恢复之间可能存在速度-准确率维度上的差异化关系。”

## 五、可写入论文的谨慎表述

可以写：

- 本研究在 5 个配对被试中探索性构建了基于 wPLI 的 EEG 功能连接网络。
- 在 alpha 频段，运动恢复相较静息恢复表现为更低的全局效率、局部效率和节点强度，以及更长的特征路径长度。
- 该方向在固定节点和多密度阈值敏感性分析中保持一致。
- 图论结果提示运动恢复可能涉及 alpha 频段脑网络拓扑的重配置，而不是单纯的网络整合增强。
- 图论指标与行为恢复的耦合呈任务维度差异，提示速度与准确率恢复可能对应不同的网络调节模式。

不应写：

- 运动显著优于静息。
- 运动必然增强全脑网络整合。
- 已证明前额-顶叶连接增强。
- 图论结果已经具有统计显著性。
- 当前结果可直接支持分类模型或 GNN 结论。

## 六、当前限制

1. 配对样本量仍为 `n=5`，所有图论结果应视为探索性趋势。
2. fixed-node 方法较保守，删除了较多通道，提升了可比性但降低了空间覆盖。
3. ROI 边结果对节点选择较敏感，目前稳健性弱于全局图指标。
4. 行为耦合分析存在多重比较和小样本相关系数不稳定问题，只能作为假设生成。
5. 目前尚未完成图表化输出，也未将图论结果正式整合入论文结果段。

## 七、下一步建议

优先级最高的下一步是生成论文可用图表：

1. alpha 图指标 density sweep 折线图。
2. variable-node vs fixed-node 对照图。
3. graph-behavior coupling subject scatter。

随后可继续：

1. 将图论结果整合进 `thesis_draft_stage1.md` 或新建图论结果段。
2. 对图论结果进行更规范的配对统计描述，但避免强显著性结论。
3. 在补齐更多配对被试后，重新运行整套图论 pipeline。
4. 如样本量增加，再考虑连接边特征选择或更复杂的图模型。
