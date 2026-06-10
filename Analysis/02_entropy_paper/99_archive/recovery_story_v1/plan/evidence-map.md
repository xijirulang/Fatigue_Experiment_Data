# 证据-论点映射

说明：本表把“文献调研”和“项目已有结果”转成可写进小论文的论点。文献调研中的 AMiner 链接和 AI 摘要只作为线索，进入正文前必须核验 DOI、原文摘要或全文。

| Source ID | Citation / Data | Source type | Abstract-level finding | Usable fact | Supported claim | Citation slot | Risk |
|---|---|---|---|---|---|---|---|
| LIT-01 | Richman & Moorman (2000), sample entropy 原始方法文献 | 方法文献，待 DOI 核验 | SampEn 用于度量生理时间序列的规律性和复杂度 | SampEn 是时间序列不规则性 / 复杂度指标，不是疲劳量表 | 本文将 SampEn 定位为 EEG 复杂度指标，而非单独疲劳程度指标 | Introduction-P3；Methods-2.5 | 需核验 DOI 和公式表述 |
| LIT-02 | 文献调研 `QA.md`：EEG 分析算法由频域、熵、连接、深度学习逐步复杂化 | 本地调研综述 | EEG 疲劳分析方法从传统特征到深度学习和图模型均可用 | 小样本干预研究更适合先使用可解释特征，而不是追求端到端分类 | 第一篇论文应优先采用 SampEn 复杂度分析，深度学习作为未来工作 | Introduction-P2；Discussion-4.5 | 本地综合材料，非可直接引用文献 |
| LIT-03 | 文献调研 `QA.md`：多数驾驶/精神疲劳研究报告 SampEn 随疲劳下降 | 本地文献线索 | 疲劳检测研究常把 SampEn 作为有效非线性特征 | 文献支持 SampEn 与疲劳状态相关 | SampEn 具备疲劳与恢复状态研究价值 | Introduction-P3 | 具体文献需逐篇核验 |
| LIT-04 | 文献调研 `QA.md`：睡眠剥夺和不同任务中 SampEn 方向可能不同 | 本地文献线索 | 不同疲劳类型和任务状态下 SampEn 方向不完全一致 | SampEn 不能被写成方向固定的疲劳刻度 | 本文应避免“样本熵越高疲劳越低”的表述 | Discussion-4.2 | 需核验例外文献 |
| LIT-05 | 文献调研 `QA.md`：SampEn 常用参数 `m=2, r=0.2σ` | 本地文献线索 | EEG 疲劳研究中常采用默认参数 | 主分析可用 `m=2, r=0.2σ`，敏感性分析作为加分项 | 本文参数选择具有文献可比性 | Methods-2.5 | 需核验核心参数文献 |
| LIT-06 | 文献调研 `QA.md`：Mamba、Transformer、TDA、MF-DFA 等新算法 | 本地文献线索 | 新算法有前沿价值，但计算和解释门槛更高 | 这些方法适合后续扩展，不适合当前第一篇主线 | 第一篇聚焦可解释复杂度，避免方法发散 | Discussion-4.5 | 新文献需谨慎核验，尤其 2025-2026 条目 |
| LIT-07 | `memory.md`：实验场景与多模态采集说明 | 用户确认的项目记忆 | 实验聚焦中等强度有氧运动 / 静坐休息对模拟空管任务后认知疲劳恢复的影响 | 小论文应嵌入模拟空管和运动干预场景，而非纯算法论文 | 本文问题来自真实人因工程场景：空管模拟任务后的疲劳恢复 | Introduction-P1；Methods-1.2 | 本轮讨论中优先级高于 `AGENTS.md` |
| LIT-08 | 本轮头脑风暴共识：功率谱作为辅助分析 | 用户确认的方法边界 | 功率谱可提供觉醒、注意和频段活动层面的解释 | 功率谱不作为主创新点，但可帮助解释 SampEn 变化 | 样本熵主线需要功率谱辅助解释，避免孤立解释复杂度变化 | Methods-2.4；Results-3.3；Discussion-4.2 | 需要真实功率谱结果支撑 |
| DATA-01 | `sample_entropy_behavior_stage_context.csv` | 项目数据汇总 | 主观疲劳从 baseline 到 fatigue_2 上升，PVT median RT 从 baseline 到 fatigue_2 增大，post_intervention 后回落 | 行为指标可支持疲劳诱发和总体恢复趋势 | 模拟空管任务诱发疲劳，恢复阶段出现行为回落趋势 | Results-3.1 | 当前为整体汇总，运动 vs 静息条件差异需补充分组分析 |
| DATA-02 | `sample_entropy_recovery_window_summary.csv` | 项目数据汇总 | parieto_occipital SampEn：exercise mean 0.635，rest mean 0.575 | 恢复窗口中运动条件枕顶区 SampEn 高于静息 | 运动恢复可能伴随枕顶区 EEG 复杂度更高 | Results-3.2 | 小样本、描述性结果，需统计和置信区间 |
| DATA-03 | `sample_entropy_recovery_paired_direction_summary.csv` | 项目数据汇总 | parieto_occipital 配对子样本 `paired_n=5`，exercise higher `5/5` | 配对方向检查支持主结果方向一致 | 枕顶区结果在配对被试中方向一致，但仍属初步证据 | Results-3.3 | 配对样本太小，不能夸大显著性 |
| DATA-04 | `sample_entropy_recovery_epoch_trend_summary.csv` | 项目数据汇总 | 恢复窗口 epoch slope 在 parieto_occipital 中两组均偏负，运动不强于静息 | 时间斜率不支持“运动窗口内持续上升”的强表述 | 主结论应聚焦窗口水平差异，而不是窗口内单调上升 | Results-3.3；Discussion-4.1 | 需要解释窗口均值与斜率结果差异 |

## 当前可直接支撑的论文主张

1. 行为数据可支持疲劳诱发和总体恢复趋势。
2. 恢复窗口中，运动条件枕顶区 SampEn 高于静息条件，配对方向也一致。
3. SampEn 可作为疲劳恢复状态的 EEG 复杂度表征指标，但不应被写成单向疲劳量尺。
4. 功率谱适合作为辅助解释，不宜抢占第一篇小论文创新点。
5. 深度学习和图论适合作为后续方向，不应抢占第一篇小论文主线。

## 进入正文前必须补的证据

1. 核验 SampEn 方法文献和 EEG 疲劳综述文献。
2. 补出运动 vs 静息的行为恢复量表，尤其 PVT median RT 的 `R3 -> R4`。
3. 对主 EEG 指标给出效应量、置信区间和适当的小样本统计。
4. 明确 EEG 样本熵结果是否来自全频段、特定频段或特定预处理版本。
5. 补充功率谱辅助结果，用于解释样本熵变化而不是替代样本熵主线。
