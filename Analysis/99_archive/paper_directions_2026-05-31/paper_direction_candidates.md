# 基于现有数据的可写论文方向整理

## 一、先说结论

你现在的数据量和模态结构，确实不止够支撑一篇论文。更准确地说，它适合拆成三层：

1. `现在就能写`
   - 不需要再读原始 `.eeg`
   - 直接用 `Analysis/` 里的行为结果、EEG 特征表、vision summary 就能开工

2. `再补一步就能写`
   - 不需要重做实验
   - 但需要把行为锚点对应的 `R1/R2/R3` EEG 窗口特征补提出来

3. `拿到原始 EEG 读取许可后最有潜力写`
   - 重点是连接度、图网络、动态网络重构
   - 热度高，方法先进，但对预处理质量要求更高

## 二、结合现有数据后最推荐的 5 个方向

| 编号 | 方向 | 当前可行性 | 热度 | 说明 |
| --- | --- | --- | --- | --- |
| D1 | 运动 vs 静息对认知疲劳恢复的行为-EEG 联合研究 | 现在就能写 | 高 | 这是主论文方向 |
| D2 | 基于恢复窗口 EEG 的“恢复效果预测模型” | 现在就能写 | 很高 | 最适合先做成方法型短文 |
| D3 | EEG + 面部疲劳 + 行为的多模态恢复识别 | 现在就能写 | 很高 | 很贴近当前热点 |
| D4 | 基于阶段标签的认知负荷/疲劳状态分类 | 再补一步就能写 | 很高 | 需要补 `R1/R2/R3` EEG 特征 |
| D5 | 基于脑区连接度和图指标的恢复网络重构 | 需原始 EEG 许可 | 很高 | 后续最像“高方法价值”论文 |

## 三、为什么这些方向是热点

### 1. 疲劳检测正在从“手工特征分类”走向“可解释建模 + 跨被试泛化”

- 2024 年的疲劳检测综述已经明确把“信号模态组合”“实验生态效度”“模型泛化能力”列为核心问题：[Designing a practical fatigue detection system: A review on recent developments and challenges](https://doi.org/10.1016/j.jsr.2024.05.015)
- 2024-2026 年的工作越来越强调轻量化 EEG、跨被试泛化、以及缺失模态下的鲁棒识别，而不再只是追求单数据集高精度。

### 2. 认知负荷/疲劳研究正在从频谱走向连接度和图模型

- 2025 年 workload 综述指出，EEG 工作负荷估计的主线已经进入 ML/DL 与连接分析并行推进阶段：[EEG workload estimation and classification: a systematic review](https://pubmed.ncbi.nlm.nih.gov/39151457/)
- 2024-2026 年认知负荷与疲劳建模中，图卷积、脑连接矩阵、动态图结构已经成为高频方法簇，例如：
  - [EEG-CogNet: A deep learning framework for cognitive state assessment using EEG brain connectivity](https://doi.org/10.1016/j.bspc.2024.106770)
  - [A spatiotemporal separable graph convolutional network for oddball paradigm classification under different cognitive-load scenarios](https://doi.org/10.1016/j.eswa.2024.125303)
  - [Riemannian spatio-temporal graph neural network for enhanced cognitive load detection using EEG](https://doi.org/10.1016/j.neucom.2026.133650)

### 3. 多模态融合已经成为疲劳识别与工作负荷识别的主流热点

- 2025-2026 年的趋势非常明确：不是争论“单一模态有没有用”，而是研究“多模态融合是否稳定优于单模态”“模态缺失时模型还能不能工作”：
  - [Multimodal Cognitive Workload Recognition with Missing Modalities](https://doi.org/10.3233/FAIA250102)
  - [A multimodal functional structure-based graph neural network for fatigue detection](https://doi.org/10.1016/j.brainresbull.2025.111420)
  - [Multimodal Phenotyping Dataset of Driving Fatigue](https://www.nature.com/articles/s41597-026-06634-4)

### 4. 非线性复杂度与熵特征仍然是疲劳方向的重要增长点

- 你的 `sample entropy` 方向没有过时，反而是比较好的“可解释复杂度指标”：
  - [Mental fatigue decreases complexity: Evidence from multiscale entropy analysis of instantaneous frequency variation in alpha rhythm](https://doi.org/10.3389/fnhum.2022.906735)
  - [Multiple entropy fusion predicts driver fatigue using forehead EEG](https://www.frontiersin.org/journals/neuroscience/articles/10.3389/fnins.2025.1567146/full)

## 四、5 个方向的详细建议与初稿

---

## D1 主论文方向

### 题目建议

**运动与静息干预对模拟空管任务后认知疲劳恢复的影响：来自行为与 ROI 级脑电的阶段性证据**

### 为什么值得写

- 这是你当前数据最成熟、风险最低、最快能形成完整叙事的方向。
- 行为和 EEG 结果已经可以互相支撑，不需要再等新增模态。
- 这个方向更像“论文主线”，其他方向可以从它分化出去。

### 当前现成数据

- `behavior_session_metrics.csv`
- `behavior_recovery_deltas.csv`
- `eeg_v1_session_features.csv`
- `eeg_v1_entropy_session_features.csv`
- `eeg_v1_paired_group_summary.csv`
- `eeg_v1_entropy_paired_group_summary.csv`

### 初稿摘要

本研究比较了 `2 小时` 模拟空管任务后中等强度运动与静息休息两种干预方式在认知疲劳恢复中的差异。行为结果显示，以 `R3 -> R4` 为恢复量时，运动条件在 `PVT`、`1-back` 和 `Stroop` 反应时上整体呈现较静息更积极的恢复方向，而静息在主观疲劳下降方面并不弱于运动。EEG 描述性结果显示，运动条件下 `frontal theta/beta` 与 `parieto_occipital theta/beta` 更低，`parieto_occipital beta` 和 `sample entropy` 更高，提示运动后的恢复可能伴随前额补偿性控制负荷下降、后部信息处理准备性增强以及脑电复杂度回升。当前结果支持将运动视为高负荷任务后客观认知恢复的潜在促进方式，但鉴于样本量仍有限，相关结论应界定为阶段性、探索性证据。

### 适合投稿/写作定位

- 毕业论文主线
- 也可以拆成一篇偏应用神经工效学或脑电解释型的中文核心/英文 pilot paper

---

## D2 模型型方向

### 题目建议

**基于恢复窗口 EEG 特征的认知疲劳恢复效果预测：来自模拟空管任务的初步证据**

### 为什么值得写

- 这是当前最适合直接起模型的方向。
- 你已经有 `session-level` EEG 特征，不用回到原始 `.eeg`。
- 相比“疲劳检测”，这个题目更诚实，也更贴合当前特征窗口。

### 当前最适合回答的问题

1. 恢复窗口的 EEG 特征能否预测某个被试是否会出现更好的客观恢复？
2. 哪些 EEG 特征最能对应 `PVT`、`1-back`、`Stroop` 的恢复差异？
3. 运动条件下的恢复 EEG 模式能否与静息条件区分开？

### 推荐标签

- 二分类：`objective_recovery_responder`
  - 定义：`PVT / 1-back / Stroop` 中至少 2 项反应时改善
- 回归：`PVT` 恢复量、`1-back` 恢复量、`Stroop` 恢复量
- 条件识别：`exercise vs rest`

### 推荐方法

- 先做可解释基线：Logistic Regression、Ridge、Random Forest
- 再做小样本稳健方案：LOSO（leave-one-subject-out）
- 强调“特征贡献”而不是一味追求精度

### 初稿摘要

本研究基于模拟空管任务后的恢复窗口 EEG 特征，探索构建认知疲劳恢复效果预测模型的可行性。以 `R3 结束 -> R4 开始` 的 EEG 恢复窗口为输入，提取四个 ROI 的相对 `theta/alpha/beta` 功率、`theta/alpha`、`theta/beta` 及 `sample entropy` 等特征，并将行为恢复量定义为 `R4 - R3` 的变化值。模型目标包括客观恢复响应者识别、单任务恢复量预测以及运动/静息条件区分。该方向的核心价值不在于当前样本下获得高精度结果，而在于验证“恢复窗口 EEG 是否携带足够的行为恢复信息”，并找出最具解释力的 ROI 特征组合，为后续扩大样本和构建个体化恢复预测模型提供基础。

### 发表价值

- 很适合做一篇“方法探索 + 解释性结果”的短文
- 也适合作为毕业论文中的一个子研究

---

## D3 多模态方向

### 题目建议

**EEG、面部疲劳与行为指标融合的认知疲劳恢复识别：基于模拟空管任务的多模态探索**

### 为什么值得写

- 这是当前最贴近热点的方向之一。
- 你手里已经有 `vision summary JSONL`，并不是“只有 EEG”。
- 多模态的价值不只是提高精度，更在于说明不同模态对疲劳恢复的敏感性不同。

### 当前最稳的模态组合

- EEG：ROI 频谱 + `theta/beta` + `sample entropy`
- 面部：`earAvg`、`closedRatio`、`blinkRate`、`perclos`、`headMoveAvg`
- 行为：`PVT / 1-back / Stroop` 恢复量、主观疲劳评分

### 不建议作为核心指标

- `yawnAlerts`
  - 依据你自己的数据约束和既有观察，这个指标稳定性不足
- 单独使用 `marAvg`
  - 可以保留，但不建议作为主结论变量

### 推荐研究问题

1. 多模态融合是否优于单模态 EEG？
2. 哪类模态更敏感于“主观恢复”，哪类更敏感于“客观恢复”？
3. 面部疲劳特征能否补充 EEG 在恢复窗口中的判别盲区？

### 初稿摘要

多模态疲劳识别已成为当前疲劳建模研究的重要方向，但在高负荷认知任务后的恢复阶段，EEG、面部指标与行为表现之间的互补关系仍缺少直接证据。本研究基于模拟空管任务后的恢复窗口，融合 ROI 级 EEG 频谱与复杂度特征、面部疲劳 summary 指标以及行为恢复量，探索构建多模态恢复识别模型。研究重点不是单纯比较模型精度，而是识别不同模态对主观疲劳缓解和客观认知恢复的不同敏感性。该方向有望揭示：EEG 更贴近中枢恢复机制，面部指标更贴近日常可部署监测，而行为指标提供最终功能结果，从而为未来构建轻量化、可部署的疲劳恢复监测框架提供依据。

### 发表价值

- 非常符合 2025-2026 的研究热点
- 后续还能衍生出“缺失模态鲁棒性”或“低成本替代模态”子论文

---

## D4 认知负荷/阶段分类方向

### 题目建议

**基于行为锚点与 EEG 特征的认知负荷阶段分类：模拟空管任务中的四阶段建模框架**

### 为什么值得写

- 这是更容易对接“认知负荷预测”热点的方向。
- 你已经有清楚的四阶段结构：`R1 / R2 / R3 / R4`。
- 一旦把每个阶段对应的 EEG 窗口特征补提出来，就可以直接做多分类或序列分类。

### 当前还差什么

- 当前现成 EEG 特征只覆盖 `R3 结束 -> R4 开始` 恢复窗口。
- 如果要做 `R1/R2/R3/R4` 阶段分类，需要继续从原始 EEG 中补提：
  - `R1` 基线窗口
  - `R2` 疲劳 1 窗口
  - `R3` 疲劳 2 窗口
  - `R4` 干预后窗口

### 一旦补齐后可做的标签

- 四分类：`baseline / fatigue_1 / fatigue_2 / post_intervention`
- 三分类：`low load / high fatigue / post-recovery`
- 有序标签：疲劳逐步上升再下降的阶段轨迹

### 初稿摘要

认知负荷与疲劳阶段识别是当前 EEG 工作负荷建模领域的核心热点之一。本研究依托模拟空管任务清晰的四阶段行为结构，以行为时间戳为锚点构建 EEG 分阶段建模框架，计划提取 `R1` 基线、`R2` 第一轮疲劳诱发后、`R3` 第二轮疲劳诱发后和 `R4` 干预后对应的 EEG 窗口特征，并建立多分类认知负荷模型。该方向的意义不只在于识别当前阶段，更在于把“疲劳形成”和“恢复发生”纳入同一个序列框架中，从而为高负荷岗位中的动态负荷评估提供更高生态效度的证据。

### 发表价值

- 一旦特征补齐，这个方向非常容易和当前热点对上
- 也适合后续接入 GNN、时序模型或 domain generalization

---

## D5 连接度/图模型方向

### 题目建议

**运动与静息恢复后的脑网络重构：基于 EEG 功能连接与图指标的认知疲劳机制分析**

### 为什么值得写

- 这是方法学价值最高的方向之一。
- 目前认知负荷与疲劳研究越来越重视“脑区之间如何协同变化”，而不是只看单 ROI 功率。
- 这个方向最容易做出“机制味”更强的论文。

### 当前还差什么

- 需要读取原始 EEG 或至少读取按窗口切好的多通道时序
- 需要补提功能连接特征，例如：
  - PLI / wPLI
  - coherence / imaginary coherence
  - phase-based connectivity
  - graph metrics：degree、efficiency、clustering、MST 等

### 推荐研究问题

1. 运动与静息恢复是否对应不同的额顶-顶枕网络重构模式？
2. 哪些网络指标最能对应行为恢复量？
3. 恢复窗口中的连接模式能否预测后续认知表现？

### 初稿摘要

与传统频谱分析相比，功能连接和脑网络指标能够更直接刻画认知疲劳恢复过程中的系统级神经重组。本研究拟基于行为时间锚点提取恢复窗口 EEG 多通道时序，构建 `exercise` 与 `rest` 条件下的功能连接矩阵，并进一步计算额顶、中央和顶枕相关网络的图指标。核心问题在于：运动恢复是否不仅改变局部频谱特征，还改变跨脑区协同模式，并由此支持更优的行为恢复。该方向将把当前 ROI 级发现推进到“网络级机制解释”，是后续最有潜力形成高价值扩展论文的路线之一。

### 发表价值

- 热度高
- 方法升级空间大
- 但前提是你愿意后续正式进入原始 EEG 连接分析

## 五、我建议的优先顺序

### 第一优先级：立刻能写、风险最低

1. `D1` 主论文
2. `D2` 恢复效果预测模型

### 第二优先级：热点更强、但需要一点补工作

3. `D3` 多模态恢复识别
4. `D4` 认知负荷阶段分类

### 第三优先级：方法价值最高、但依赖原始 EEG 授权

5. `D5` 连接度 / 图模型

## 六、如果按“多篇论文路线”来拆

### 路线 A：先稳后强

1. 第一篇：`D1` 主论文
2. 第二篇：`D2` 恢复效果预测模型
3. 第三篇：`D5` 连接度与网络机制

### 路线 B：热点优先

1. 第一篇：`D3` 多模态恢复识别
2. 第二篇：`D4` 认知负荷阶段分类
3. 第三篇：`D5` 图网络机制论文

### 路线 C：毕业论文 + 期刊并行

1. 毕业论文主线：`D1`
2. 方法型短文：`D2`
3. 后续扩展投稿：`D3` 或 `D5`

## 七、最实际的建议

如果我们要兼顾“毕业论文安全落地”和“后续还能拆出几篇文章”，最稳的组合是：

1. 把 `D1` 作为毕业论文主线
2. 立刻启动 `D2` 的数据集整理和基线模型
3. 同步把 `D3` 的多模态窗口特征先聚合出来
4. 等你确认可以读原始 EEG 后，再冲 `D5`

这样做的好处是，我们不是在赌一个方向，而是在把同一批数据整理成一条连续产线。

