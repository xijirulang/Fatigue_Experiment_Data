# 阶段样本熵小论文推进关卡

## Gate D0：实验方案锁定

完成条件：已明确研究问题、纳入范围、阶段定义、主要指标和原始数据读取边界。

当前状态：已完成。对应文件为 `experiment-protocol.md`、`data-processing-pipeline.md` 和 `statistical-analysis-plan.md`。

## Gate D1：方法-证据映射

完成条件：每个论文主张都能对应到方法模块、输出文件和允许写法。

当前状态：已完成初版。对应文件为 `method-experiment-traceability.md`。

## Gate D2：表图数据契约

完成条件：主表、补充表和图形所需数据源明确，且不把规划数据当真实结果。

当前状态：已完成初版。对应文件为 `tables/table-schema.md` 和 `figures/data-manifest.md`。

## Gate D3：正式 EEG 提取与统计

完成条件：用户批准读取计划范围内的 BrainVision EEG epoch；脚本生成 epoch 特征、session 特征、趋势汇总、阶段统计、条件探索统计和行为-脑电关联统计。

当前状态：已完成。当前计划为 20 条 subject-condition、180 个计划 epoch；正式提取后完整 R1-R3 趋势有效 n=16。主结果支持 midline 和 central ROI 样本熵上升，parieto_occipital 不作为主 ROI 结论。

## Gate D4：主图与主表生成

完成条件：基于正式输出生成 R1/R2/R3 样本熵轨迹图、R3-R1 分布图和主要统计表。

当前状态：已完成。表格打包脚本为 `build_stage_entropy_result_package.py`，主图脚本为 `plot_stage_entropy_figures.py`，已生成 10 个表格/图表数据产物和 6 个 PNG/SVG 图形文件。

## Gate D5：正文重写

完成条件：根据正式结果重写摘要、方法、结果和讨论。正文不得保留规划性语言，不得把探索性结果写成验证性结论。

当前状态：待根据正式结果重写。正文应以 midline 和 central 样本熵上升为主线。

## Gate D6：投稿前自审

完成条件：检查样本量口径、统计口径、图表一致性、文献引用真实性和结论边界。

当前状态：待正文重写后执行。
