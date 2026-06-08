# 2024-2026 EEG 功能连接/脑网络/图建模/认知负荷-疲劳预测热点调研

## 1. 结论先行

结合 2024-2026 年综述和代表性原始研究，当前 EEG 疲劳/认知负荷方向的热点已经明显从“单通道频段功率分类”转向以下五条主线：

1. `functional connectivity` 从静态相关扩展到 `effective connectivity` 与更稳健的抗体积传导指标。
2. `graph metrics` 不再只是辅助描述，而是直接作为可解释生物标志物，例如 `global efficiency`、`local efficiency`、`small-worldness`、`clustering`、`hubness`、`nodal efficiency`。
3. `dynamic functional connectivity (dFC)` 成为核心增长点，重点不只是“连没连上”，而是网络如何在疲劳-恢复过程中重构与波动。
4. `GNN / graph attention / spatio-temporal graph models` 正在从疾病分类扩展到 `mental workload`、`mental fatigue`、跨任务泛化与动态脑网络识别。
5. “可解释性”开始从传统图指标和特征选择，向 `SHAP`、重要边/重要节点、可解释子图、前额-顶叶控制网络的动态恢复机制推进。

对你当前本地数据最重要的判断是：

- 你现在已经可以做的是：`恢复窗内 ROI 频谱/比值/熵` 的可解释扩展、行为恢复耦合、以及 `epoch` 级时间轨迹分析。
- 你现在还不能直接声称做的是：严格意义上的 `functional connectivity`、`dynamic connectivity`、`graph topology` 或 `GNN on connectomes`，因为当前正式产物里还没有通道级或 ROI×ROI 的连接矩阵。

## 2. 近两年综述给出的主趋势

### 2.1 EEG connectome 正在从“相关”走向“可转化网络框架”

2025 年 Nature Biomedical Engineering 的 Perspective 指出，`EEG connectomes` 已经从传统相干性分析走向更系统的连接体框架，强调多频段、跨尺度、机器学习和转化应用的结合，尤其重视研究设计、预处理、连接估计与跨被试可比性的一致化。[Zhang & Chen, 2025](https://www.nature.com/articles/s41551-025-01442-4)

对你这套数据的启发是：

- 后续如果要补做连接分析，最好一开始就按 `connectome pipeline` 来设计，而不是零散算几个指标。
- 你当前的 `R3->R4` 恢复窗天然适合做“疲劳恢复 connectome”而不是泛化疲劳分类。

### 2.2 动态功能连接已经成为 EEG 网络研究的主方法学增长点

2025 年 J Neural Engineering 的综述系统总结了 EEG/MEG 的 `dFC` 方法，指出研究重点已经从经典 `sliding window` 扩展到 `instantaneous dFC`、`microstate-based dFC` 和数据驱动 dFC，并强调不同方法适用于不同时间尺度和实验设计。[Coelli et al., 2025](https://pubmed.ncbi.nlm.nih.gov/41082873/)

对你最关键的现实意义：

- 你已有 `30 s` 非重叠 epoch，并保留了 `epoch` 级 ROI 特征表，这已经允许你先做“恢复过程中 ROI 指标随时间变化”的 `dynamic feature trajectory`。
- 但这还不是严格的 `dFC`。真正的 dFC 仍然需要每个 epoch 或更短窗口的连接矩阵。

### 2.3 GNN 在 EEG 中越来越依赖图结构先验，但可解释性和泛化仍是痛点

2024 年 IEEE TNSRE 的综述显示，EEG-GNN 研究中最常见的节点特征仍是 `raw EEG` 与 `differential entropy`，图卷积层以 `spectral graph convolution` 更常见，并把 `transfer learning`、`cross-frequency interaction` 和泛化能力列为下一步重点。[Klepl et al., 2024](https://pubmed.ncbi.nlm.nih.gov/38236670/)

2025 年 Brain Sciences 的综述进一步把脑连接 GNN 的重点概括为：`multimodal integration`、`dynamic graphs`、`interpretability`、`longitudinal data`，同时明确指出样本量、解释性和跨数据集泛化仍是主要瓶颈。[Mohammadi & Karwowski, 2025](https://www.mdpi.com/2076-3425/15/1/17)

对你这套数据的现实意义：

- 你后续若上 GNN，最合理的不是直接把 4 个 ROI 均值喂给 GNN，而是先构建 `epoch-level connectivity graphs`。
- 在当前样本量下，GNN 更适合作为“后续扩展方向”而不是论文当前主体。

### 2.4 认知负荷/工作负荷文献正在转向“泛化、复现、生态有效性”

2025 年一篇系统综述总结了 83 篇 EEG mental workload 机器学习研究，指出该领域持续增长，但存在任务范式异质性高、标签定义不一致、窗口切分与数据泄漏风险、跨任务与跨被试泛化差等问题。[systematic review, 2025](https://pmc.ncbi.nlm.nih.gov/articles/PMC12477150/)

2024 年 Frontiers 的复现性文章则明确提出，EEG workload 分类最容易高估效果的环节包括：同一 session 切片泄漏、任务差异被模型误当作工作负荷差异、跨 session/跨 subject 评估不足。[reproducibility paper, 2024](https://pmc.ncbi.nlm.nih.gov/articles/PMC11039816/)

这两点对你非常重要：

- 你的论文主线更适合定位为 `机制解释/恢复差异`，而不是现在就做一个看起来很准但不稳的疲劳分类器。
- 即便后续上 ML，也应该优先做 `paired within-subject recovery modeling` 或 `condition discrimination with strict subject-level splits`。

## 3. 代表性原始研究与热点方向

### 3.1 有效连接 + 特征选择：连接矩阵开始直接进入预测

2024 年 Scientific Reports 的研究在 STEW 数据集上使用 `dDTF` 提取有效连接，先筛出各频段最显著连接，再用传统机器学习完成 mental workload 分类，最佳结果约 `89.53%`。这说明连接边本身已经可作为核心特征，而不只是附属指标。[Safari et al., 2024](https://www.nature.com/articles/s41598-024-59652-w)

热点含义：

- `effective connectivity` 比简单功率更接近信息流方向。
- `边选择 + 可解释模型` 仍然是很强的路线，尤其适合小样本。

对本地数据的可行性：

- 你当前 `ROI power/entropy` 结果不能直接复现这条路线。
- 必须回原始 EEG，至少提取 `channel×channel` 或 `ROI×ROI` 的 directed/functional connectivity。

### 3.2 图指标与跨任务泛化：不仅看分类，还看网络拓扑

2025 年 Sensors 的 SGATCN 研究针对跨任务认知负荷识别，使用 `PLV`、`PLI`、`PCC`、`MI` 构建功能脑网络，并同时分析 `small-world properties`、`global efficiency`、`clustering coefficient`、`local efficiency` 等图参数，再用图注意力网络学习空间结构。其重点不只是精度，而是证明网络拓扑在不同任务负荷下可迁移地变化。[Wei et al., 2025](https://pmc.ncbi.nlm.nih.gov/articles/PMC12031105/)

热点含义：

- `graph metrics + GNN` 的组合已经成为 workload 方向的标准候选架构之一。
- 真正难点不再是“能不能建图”，而是“建出来的图跨任务还能不能工作”。

对本地数据的可行性：

- 当前 4 ROI 均值特征不够支撑这类分析。
- 需要至少补出每个 epoch 的连接矩阵，然后再计算图指标。

### 3.3 疲劳检测开始显式利用空间通道间连接，而不是只看通道功率

2024 年 Artificial Intelligence in Medicine 的研究明确把“疲劳状态下不同脑区相关模式变化”作为核心问题，用 `GCN dual-stream` 学习通道间的谱域与时域连接结构，说明 mental fatigue 检测正在从通道特征走向 `inter-channel connectivity modeling`。[Chen et al., 2024](https://pubmed.ncbi.nlm.nih.gov/39406075/)

热点含义：

- mental fatigue 方向里，“连接结构”本身已经被当作一等公民。
- GCN 不只是深度学习包装，而是在利用 EEG 的非欧几里得拓扑。

对本地数据的可行性：

- 当前已有结果只能支持“疲劳恢复相关的 ROI 频谱/熵变化解释”。
- 若要做真正的图疲劳模型，必须补提连接图。

### 3.4 真正前沿：恢复不是静态回到基线，而是网络动态重构

2026 年 NeuroImage 的研究非常关键。作者在 `120 min` 持续任务中发现，行为表现的恢复并不是简单回到疲劳前状态，而是伴随 `alpha-band` 前顶叶网络功能连接时间变异性上升；该变异性与 alpha 功率交互，可直接预测行为恢复。[Peng et al., 2026](https://pubmed.ncbi.nlm.nih.gov/41633414/)

这篇文章对你最有价值，因为它直接提示：

- 恢复期最值得看的不是单一静态均值，而是 `network flexibility / temporal variability`。
- “恢复机制”很可能体现为 `fronto-parietal` 网络在 alpha 频段的动态重组。

对本地数据的可行性：

- 你现在就能做一个“弱版本”的对应分析：利用现有 `epoch` 级 ROI 特征，计算恢复窗内 `alpha`、`theta_over_beta`、`sample_entropy` 的时间变异性、斜率、前后半窗差异，并看它们是否与行为恢复量相关。
- 但若要真正对标该文的 `alpha-band FPN connectivity variability`，仍然必须补做连接矩阵。

### 3.5 与你课题几乎正面对接：运动与静息导致不同的恢复网络拓扑

2026 年 International Journal of Neural Systems 的最新研究直接比较了 `exercise`、`rest` 和无干预在 mental fatigue 后的恢复差异，发现虽然行为改善可能相近，但脑网络层面的恢复路径不同：运动更偏向 `functional integration`，静息更偏向 `segregation`，并且恢复判别特征中包含可靠的 `frontal` 网络信息。[Gao et al., 2026](https://pubmed.ncbi.nlm.nih.gov/42121328/)

这篇文章对你的论文几乎是最贴脸的外部证据：

- 它说明“运动优于静息”不一定体现在所有行为指标都显著更好，而可能首先体现在网络组织方式不同。
- 这与您当前 ROI 结果里 `frontal theta_over_beta` 和 `parieto_occipital theta_over_beta` 在运动后普遍下降、`parieto_occipital beta` 普遍升高的模式是可以对话的。

## 4. 放到你当前本地数据上，哪些能现在做，哪些不能

## 4.1 当前已有恢复窗口 ROI 特征就能做的

你现在已有的正式资产包括：

- `R3_end_to_R4_start_intervention_window`
- `30 s` 非重叠 epoch
- `4` 个 ROI
- `theta/alpha/beta` 相对功率
- `theta_over_alpha`、`theta_over_beta`
- `ROI sample_entropy`
- `epoch` 级与 `session` 级特征表
- 配对被试 `5` 个主分析样本，另有 `1` 个敏感性样本

基于这些资产，以下方向现在就能做：

### A. 恢复机制的“可解释 ROI 指标链”

建议把当前主线从“单纯 EEG 差异”升级为：

- `behavioral recovery delta`
- `ROI spectral recovery signature`
- `ROI complexity recovery signature`

可直接回答的问题：

- 哪些 ROI 指标最稳定地区分 `exercise` 与 `rest` 恢复？
- 哪些指标与 `PVT / Stroop / 1-back` 的 `R3->R4` 恢复量同向？
- `frontal theta_over_beta`、`parieto_occipital beta`、`parieto_occipital sample_entropy` 是否形成一个可解释的恢复组合？

### B. 恢复窗内的“动态单变量轨迹”

虽然你还没有 dFC，但已有 `epoch` 级 ROI 特征，因此现在可以做：

- 每个 ROI、每个指标在恢复窗内的 `slope`
- 前半窗 vs 后半窗差值
- `within-window SD / CV / range`
- `exercise-rest` 在这些动态摘要上的配对差

这条路线的价值在于：

- 它能借鉴 2026 年 Peng 论文的“恢复依赖动态波动而非静态回归”思路。
- 它不需要回原始 EEG。

但必须明确写法：

- 这是 `dynamic ROI feature trajectory`
- 不是 `dynamic functional connectivity`

### C. 解释性建模，但先不用 GNN

在当前样本量下，更稳妥的是：

- 配对差值层面的 `effect-size + consistency` 排序
- 简单线性模型 / `PLS` / `elastic net` 的探索性分析
- `SHAP` 只作为辅助解释，而不是主要证据

原因：

- 当前配对主分析仅 `5` 人，直接上 GNN 不稳。
- 但用现有 ROI 特征做“解释性恢复预测框架”是现实可行的。

### D. 网络启发式讨论可以写，但不能冒充连接分析

你现在可以写成“网络启发的解释”：

- 运动后前额-顶叶控制相关指标朝更有利恢复的方向变化
- 枕顶区 `beta` 上升与 `sample_entropy` 上升可能提示更积极的信息处理/网络灵活性

但不能写成：

- 已证实前额-顶叶连接增强
- 已证实网络整合或分离改变

因为当前还没有连接矩阵或图指标。

## 4.2 必须补提取原始 EEG 连接特征后才能做的

以下方向都需要重新回到原始 EEG，并以 `epoch` 为单位提取连接：

### A. 真正的 functional connectivity

至少需要得到每个 epoch、每个频段的：

- `PLI / wPLI / debiased wPLI`
- `imaginary coherence`
- `AEC` 或带正交化的振幅包络相关
- 如果想做方向性，再考虑 `DTF / dDTF / PDC`

为什么推荐先用这些：

- 它们比直接相关/普通相干性更适合 EEG，较能减轻体积传导影响。

### B. ROI×ROI 或 channel×channel 图指标

一旦有连接矩阵，就能做：

- `global efficiency`
- `local efficiency`
- `clustering coefficient`
- `characteristic path length`
- `modularity`
- `small-worldness`
- `node strength`
- `betweenness`
- `MST` 指标

这时才可以正式讨论：

- 运动后恢复更偏 `integration` 还是 `segregation`
- 哪些 ROI/节点是恢复相关 hub

### C. 真正的 dynamic connectivity

如果每个恢复窗只有 `30 s` epoch，一个保守做法是：

- 先以 `30 s` 为静态连接单元
- 把多个 epoch 串起来，计算连接强度的时间变异性

若信号质量允许，可进一步做：

- 更短窗口 `5-10 s`
- `sliding window dFC`
- `instantaneous phase-based dFC`
- `microstate-informed connectivity`

这条线最适合对应 Peng 2026。

### D. connectome-based prediction 与 GNN

真正适合 GNN 的输入应是：

- `channel×channel` 或 `ROI×ROI` 图
- 节点特征可用 `band power / entropy / DE`
- 边特征可用 `PLI/wPLI/MI/PCC/dDTF`

但对你当前数据更现实的顺序应是：

1. 先做可解释图指标
2. 再做传统机器学习
3. 最后才考虑 GNN

原因很直接：

- 当前样本量仍偏小
- 论文目标是解释恢复机制，不是先追一个黑箱精度

## 5. 对你最适合的后续扩展路线

如果以“最小新增工作量/最大论文增益”排序，我建议：

### 第一优先级：先做现有 ROI 特征的动态恢复分析

这是现在立刻能做、且最符合你论文主线的扩展：

- 以 `epoch` 级 `alpha`、`theta_over_beta`、`sample_entropy` 为主
- 比较 `exercise` 与 `rest` 在恢复窗内的时间斜率、波动性、前后半窗差异
- 与 `PVT / Stroop / 1-back` 恢复量联动

这个方向的优点：

- 不需要再读取更多原始数据
- 能把“静态均值结果”提升为“恢复过程结果”
- 与 2026 年关于动态恢复的文献非常接轨

### 第二优先级：补做 ROI×ROI 连接矩阵与图指标

这是最值得投入的下一步连接分析，而不是一上来做 GNN。

建议的最小可行方案：

1. 在 `theta / alpha / beta` 三个频段上提取 `wPLI` 或 `debiased wPLI`
2. 先把通道连接聚合为 `4 ROI × 4 ROI`
3. 计算每个 epoch 的：
   - `within-ROI mean connectivity`
   - `between-ROI mean connectivity`
   - `global efficiency`
   - `local efficiency`
   - `clustering`
4. 再比较 `exercise` 与 `rest` 的恢复轨迹

为什么这条最适合你：

- 与当前 ROI 框架兼容
- 比全通道 connectome 更稳健、更易写论文
- 能直接对接 “integration vs segregation” 和 “fronto-parietal recovery” 文献

### 第三优先级：等样本更大后再考虑 GNN

GNN 更适合在以下条件满足后上：

- 至少有更完整的成对样本
- 已有稳定的连接矩阵提取流程
- 已先验证图指标层面的可重复方向

在那之前，GNN 最好的定位是：

- 论文讨论中的未来方向
- 或补充性方法，不宜作为当前主分析主体

## 6. 最适合你后续扩展的 2 个论文题目建议

### 题目建议 1

**运动与静息干预对认知疲劳恢复的 EEG 机制差异：基于恢复窗口 ROI 频谱、熵及时间轨迹的探索性研究**

适用情形：

- 你短期内不追加连接矩阵提取
- 以当前已有 `ROI + epoch` 特征为主体扩展论文

优势：

- 与现有数据完全匹配
- 写作风险低
- 结果链条完整：行为恢复 -> ROI 指标 -> 动态恢复轨迹

### 题目建议 2

**运动与静息对认知疲劳恢复的脑网络调节差异：基于 EEG 恢复窗口功能连接与图指标的探索性研究**

适用情形：

- 你愿意补做原始 EEG 连接提取
- 希望把论文从 ROI 特征层提升到脑网络层

优势：

- 与 2025-2026 热点最接轨
- 与你的实验问题“运动 vs 静息恢复方式差异”高度贴合
- 更容易在讨论部分与最新文献形成正面对话

## 7. 我对本地数据的最终建议

最稳妥的路径不是直接上 GNN，而是：

1. 先把现有 `epoch` 级 ROI 特征做成恢复过程分析。
2. 再补一个保守的 `ROI×ROI connectivity + graph metrics` 版本。
3. 样本进一步补齐后，再考虑 `dynamic connectome` 或 `GNN`。

换句话说，你现在最应该做的不是“追最新模型”，而是把当前已经很有方向性的恢复窗结果，升级成一个更像 2025-2026 文献语言的机制框架：

- 静态恢复差异
- 动态恢复轨迹
- 条件差异的网络化解释

这条路线最符合你手头数据、论文阶段和样本现实。

## 8. 参考文献入口

- Zhang Y, Chen ZS. 2025. *Harnessing electroencephalography connectomes for cognitive and clinical neuroscience*. Nature Biomedical Engineering. https://www.nature.com/articles/s41551-025-01442-4
- Coelli S, Corda M, Bianchi AM. 2025. *The time-varying brain: a comprehensive review of dynamic functional connectivity analysis in EEG and MEG*. Journal of Neural Engineering. https://pubmed.ncbi.nlm.nih.gov/41082873/
- Klepl D, Wu M, He F. 2024. *Graph Neural Network-Based EEG Classification: A Survey*. IEEE TNSRE. https://pubmed.ncbi.nlm.nih.gov/38236670/
- Mohammadi H, Karwowski W. 2025. *Graph Neural Networks in Brain Connectivity Studies: Methods, Challenges, and Future Directions*. Brain Sciences. https://www.mdpi.com/2076-3425/15/1/17
- systematic review on EEG workload estimation/classification. 2025. https://pmc.ncbi.nlm.nih.gov/articles/PMC12477150/
- reproducible ML research in EEG workload classification. 2024. https://pmc.ncbi.nlm.nih.gov/articles/PMC11039816/
- Safari M, Shalbaf R, Bagherzadeh S, et al. 2024. *Classification of mental workload using brain connectivity and machine learning on electroencephalogram data*. Scientific Reports. https://www.nature.com/articles/s41598-024-59652-w
- Wei C, Zhao X, Song Y. 2025. *Task-Independent Cognitive Workload Discrimination Based on EEG with Stacked Graph Attention Convolutional Networks*. Sensors. https://pmc.ncbi.nlm.nih.gov/articles/PMC12031105/
- Chen K, Chai S, Xie T, Liu Q, Ma L. 2024. *EEG spatial inter-channel connectivity analysis: A GCN-based dual stream approach to distinguish mental fatigue status*. Artificial Intelligence in Medicine. https://pubmed.ncbi.nlm.nih.gov/39406075/
- Peng M, Zhao W, Li P, et al. 2026. *Alpha-band temporal variability in the Fronto-parietal network facilitates active recovery from mental fatigue*. NeuroImage. https://pubmed.ncbi.nlm.nih.gov/41633414/
- Gao L, Zhu L, Wang S, et al. 2026. *Network-Level Mechanisms of Sustained Recovery from Mental Fatigue Differentially Modulated by Acute Exercise and Rest*. International Journal of Neural Systems. https://pubmed.ncbi.nlm.nih.gov/42121328/
