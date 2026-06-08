# 运动与静息干预对模拟空管任务后认知疲劳恢复的影响：来自行为与 ROI 级脑电的阶段性证据

## 文档定位

- 本文为基于当前可用样本与既有分析产物形成的中文论文草稿。
- 行为结果以 `R3 -> R4` 恢复变化为主线。
- EEG 结果以 `R3 结束 -> R4 开始` 恢复窗口的 ROI 级频谱和样本熵为机制性支持。
- 当前结果均按探索性、阶段性证据表述；除非后续补做正式推断统计，否则不写“显著优于”“显著提高”等结论。
- 本稿未读取 `Subject_*` 下原始 `.eeg`、`.xls`、`.xlsx` 文件，全部结论均来自 `Analysis/` 下已生成的脚本、摘要和结果表。

## 摘要

### 中文摘要

目的：比较被试完成 `2 小时` 模拟空管任务后，`运动` 与 `静息` 两种干预方式对认知疲劳恢复的差异，并结合脑电指标对行为恢复背后的神经机制进行探索性解释。  
方法：实验按 `R1` 基线、`R2` 第一轮疲劳诱发后、`R3` 第二轮疲劳诱发后和 `R4` 干预后四个阶段组织。行为层面纳入 `52` 个 session，静息条件 `8` 名被试、运动条件 `5` 名被试、双条件配对 `4` 名被试。行为分析以 trial 级重算后的 `PVT`、`1-back`、`Stroop` 反应时中位数及主观疲劳评分为主，并以 `R3 -> R4` 作为恢复量。EEG 层面依据行为时间戳定义 `R3 结束 -> R4 开始` 恢复窗口，采用 `30 s` 无重叠 epoch、`1-40 Hz` 主滤波、`frontal`、`central`、`midline`、`parieto_occipital` 四个 ROI，提取相对 `theta/alpha/beta` 功率、`theta/alpha`、`theta/beta` 和 `sample entropy`。可进入配对 EEG 主分析的被试为 `3` 名。  
结果：主观疲劳从基线到 `R3` 在两种条件下均上升，提示疲劳诱发总体成功。恢复阶段中，运动条件在客观行为上呈现更积极的方向性结果：`PVT` 中位恢复量为 `-7.50 ms`，优于静息的 `-3.25 ms`；`1-back` 为 `-67.00 ms`，优于静息的 `-2.50 ms`；`Stroop` 为 `-11.00 ms`，而静息为 `+15.25 ms`。但主观疲劳平均变化上，静息为 `-1.12`，运动为 `-0.60`，提示主观恢复与客观恢复可能不同步。EEG 描述性结果显示，运动条件下 `frontal theta/beta` 与 `parieto_occipital theta/beta` 均低于静息，组均差分别为 `-0.829` 和 `-0.941`，且 `3/3` 配对被试方向一致；`parieto_occipital beta` 在运动条件下更高，组均差 `+0.0369`，`parieto_occipital theta` 更低，组均差 `-0.0128`；`parieto_occipital sample entropy` 在运动条件下更高，组均差 `+0.0538`，同样为 `3/3` 一致方向。  
结论：当前阶段性结果支持如下判断：中等强度运动相较静息休息，更可能促进模拟空管任务后客观认知绩效的恢复，尤其体现在警觉性、执行控制和部分工作记忆指标上；相对地，静息在主观疲劳缓解方面并不一定弱于运动。脑电结果提示，运动后的恢复可能伴随额区补偿性控制负荷下降、顶枕区信息处理准备性增强以及后部脑区信号复杂度回升。鉴于当前配对行为样本仅 `4` 名、配对 EEG 主分析样本仅 `3` 名，以上结论应界定为探索性证据。  

关键词：认知疲劳；空中交通管制；急性有氧运动；静息恢复；脑电；theta/beta；样本熵

## 1 引言

### 1.1 研究背景

认知疲劳是持续高负荷任务中常见的功能状态变化，通常表现为警觉性下降、反应速度减慢、执行控制效率降低以及主观疲劳感增强。空中交通管制任务具有持续时间长、信息密度高、监控要求强、错误代价高等特征，因此是研究认知疲劳诱发与恢复机制的典型情境。既有航空与神经工效学研究已经证明，专业空管员在真实或高生态效度模拟场景中会出现可被神经生理指标捕捉的警觉与认知控制波动，说明此类任务非常适合开展疲劳恢复研究（Borghini et al., 2017；Sebastiani et al., 2020；Dasari et al., 2010）。

在干预路径上，静息休息因实施简单、对主观舒适度友好，常被视为默认恢复方式；但越来越多研究提示，短时中等强度有氧运动可能通过提升唤醒水平、调节儿茶酚胺系统、改善脑血流和资源分配效率，对认知恢复尤其是执行控制恢复产生更积极影响。问题在于，这种益处是否能够稳定迁移到持续监控和空管式高负荷场景，仍然缺乏直接证据。

### 1.2 文献现状与争议

急性运动对认知功能的促进作用已有较多综述支持。Chang 等（2012）的元分析指出，单次运动对总体认知表现存在小幅正效应，但具体受任务类型、运动强度和测试时点调节。Ludyga 等（2016）进一步指出，中等强度急性有氧运动对执行功能并非均匀影响，不同认知成分的敏感性不同。因此，在本研究中分别考察 `PVT`、`Stroop` 和 `1-back`，比使用单一总分更合理。

与本课题更直接相关的是“疲劳后恢复”文献。Oberste 等（2021）在受试者经历高认知负荷后比较中等强度骑行、拉伸和被动观看情景喜剧，发现运动在认知灵活性、疲倦感、自评认知能力和继续完成认知任务的动机上表现更优。Dong 等（2025）则表明，中等强度有氧运动可以促进 mental fatigue 后工作记忆恢复。这些证据说明，运动对执行控制和工作记忆恢复具有可期待的促进作用。

但对持续警觉性，证据远没有这么一致。Jeyarajan 等（2025）在 sustained vigilance 范式下比较主动骑行、被动骑行和不运动，发现运动虽能带来部分即时执行功能获益，却未能明显减轻随后 `PVT` 中呈现的 mental fatigue。Shirzad 等（2026）比较咖啡因、急性有氧运动和安慰剂后，也未发现运动在 `PVT` 和主观 mental fatigue 上稳定优于对照。这意味着，运动优势更可能首先出现在执行控制、认知灵活性和部分工作记忆，而不一定稳定覆盖持续警觉。

### 1.3 EEG 机制证据

在认知疲劳的 EEG 表征方面，Tran 等（2020）的系统综述和元分析表明，`theta` 升高是最稳健的疲劳脑电现象，常见于 frontal、central 以及 posterior 区域；`alpha` 也是重要指标，但稳定性受采集状态和任务类型影响更大；`beta` 变化较复杂，更依赖脑区和任务情境。Wascher 等（2014）进一步指出，`frontal theta` 往往反映疲劳状态下为维持表现而增加的补偿性控制负荷。Tanaka 等（2012）和 Li 等（2020）则表明，fatigue 不只是“全局低频升高”，还包括顶叶/后部 `beta` 下降等脑区特异性变化。

近年来，复杂度指标被视为补充频谱指标的重要方向。Zhai 等（2022）在模拟飞行任务中发现，mental fatigue 伴随脑电复杂度下降。Wang 等（2018）在驾驶疲劳研究中发现，`theta/beta` 上升和 `sample entropy` 下降与反应时恶化同步。这为本研究提供了重要解释框架：如果疲劳状态表现为 `theta/beta` 上升和复杂度下降，那么恢复过程可能表现为 `theta/beta` 回落与 `sample entropy` 回升。

### 1.4 研究空白与研究意义

综合来看，现有研究尚存在三个空白。第一，直接比较“运动 vs 静息”在长时持续监控任务后恢复效果的研究仍然偏少。第二，行为层面的恢复优势是否能被 EEG 指标支持，尤其是能否在额区与顶枕区形成一致的机制线索，仍未充分回答。第三，空管或类空管高生态效度任务中的研究比实验室标准范式少，因而对实际排班间歇安排的外推仍不稳。

因此，本研究的意义主要体现在三个层面。理论层面，它有助于澄清急性运动对不同认知成分的恢复作用是否存在任务特异性。方法层面，它将行为时间戳作为多模态主锚，尝试建立从行为恢复到 EEG 恢复窗口的可追溯链条。应用层面，它旨在为空管员高负荷班次后的间歇恢复方式提供阶段性证据，为未来排班休息方案优化提供依据。

## 2 研究目的与假设

本研究围绕以下核心问题展开：在 `2 小时` 模拟空管任务诱发认知疲劳后，中等强度运动相较静息休息，是否在 `R3 -> R4` 恢复阶段表现出更优的行为恢复趋势，并伴随额区和顶枕区 ROI 级 EEG 频谱及样本熵的方向性变化？

基于现有文献与既有分析结果，提出以下阶段性假设：

1. 长时模拟空管任务能够总体诱发认知疲劳，表现为主观疲劳评分升高及部分行为指标变慢。
2. 相较静息恢复，中等强度运动在 `Stroop` 和 `1-back` 等执行控制与工作记忆指标上更可能呈现积极恢复方向；在 `PVT` 上则可能存在更大不确定性。
3. 若运动确有恢复优势，则其 EEG 更可能表现为 `frontal/parieto-occipital theta/beta` 下降、`parieto_occipital beta` 上升，以及 `parieto_occipital sample entropy` 回升。

## 3 研究方法

### 3.1 研究设计

本研究采用阶段性对照设计，比较运动与静息两种干预方式在认知疲劳恢复中的差异。现阶段数据尚处于补充与清理过程中，因此本文将结果界定为探索性、阶段性分析，而非最终定论。

### 3.2 实验流程与阶段定义

行为数据是当前全部模态对齐的主锚点。每个行为 session 包含四个阶段：

- `R1`：基线
- `R2`：第一轮疲劳诱发后
- `R3`：第二轮疲劳诱发后
- `R4`：干预后

本文将 `R3 -> R4` 定义为最关键的恢复比较区间。EEG 则以 `R3 结束 -> R4 开始` 的恢复窗口作为主要分析对象。

### 3.3 样本与可用性

根据当前行为审计结果，共整理 `52` 个行为 session，其中静息条件 `8` 名被试，运动条件 `5` 名被试，双条件行为配对 `4` 名。根据 EEG 可用性审计，`ready_main` session 为 `11` 个，`ready_sensitivity` session 为 `2` 个；可进入双条件配对 EEG 主分析的被试为 `3` 名：`Subject_03ysn+`、`Subject_04fy+` 和 `Subject_07qkz+`。`Subject_08lj++` 当前仅适合进入配对敏感性分析。

### 3.4 行为数据处理

考虑到行为文件 `summary` 结果不能无条件直接信任，本文优先使用 trial 级重算指标。行为指标包括：

- 主观疲劳评分
- `PVT` 反应时中位数
- `1-back` 反应时中位数
- `Stroop` 反应时中位数

其中，`1-back` 常存在 `51` 行记录且首行 `corr=None` 的情况，因此正式计分时排除首个不可评分记录。对重复 `1-back block` 的文件，保留最后一个完整 `51` 行 block，并保留审计记录。对轮次标签缺失的个别文件，则按同条件下时间顺序补推轮次。

考虑到小样本和波动较大的特点，本文结果优先报告 `RT 中位数`，并同时保留阶段水平与 `R3 -> R4` 恢复差值。

### 3.5 EEG 预处理与特征提取

当前 EEG 分析采用保守的 ROI 级方案，关键决策如下：

- 关键窗口：`R3_end_to_R4_start_intervention_window`
- epoch：`30 s` 无重叠切段
- 最低 clean epoch 数：`3`
- 主滤波：`1-40 Hz`
- 敏感性分析滤波：`0.5-40 Hz`
- ROI：`frontal`、`central`、`midline`、`parieto_occipital`

提取的 EEG 特征包括：

- 相对 `theta` 功率
- 相对 `alpha` 功率
- 相对 `beta` 功率
- `theta/alpha`
- `theta/beta`
- `sample entropy`

样本熵计算基于清洗后的 `1-40 Hz` ROI 级信号，参数设定为 `m = 2`、`r = 0.2 × SD`，并下采样到 `250 Hz`。当前全部 EEG 结果均为 ROI 平均后的描述性结果，不应解释为源定位证据。

### 3.6 报告原则

鉴于当前配对行为样本仅 `4` 名、配对 EEG 主分析样本仅 `3` 名，本文暂不进行“显著性”结论表述。所有发现均按以下原则报告：

- 行为结果表述为“恢复趋势”“方向性差异”或“描述性优势”
- EEG 结果表述为“一致方向结果”“探索性机制线索”
- 凡可能受个体差异、窗口覆盖率或异常文件处理影响的结果，均在讨论中注明

## 4 结果

### 4.1 数据审计与纳入情况

当前已完成 `52` 个行为 session 的整理，发现 `1` 个文件存在重复 `1-back block`，另有 `1` 名被试在静息条件下存在轮次标签缺失问题，均已按统一审计规则处理。行为层面可用于趋势描述的条件样本包括静息 `8` 名、运动 `5` 名；双条件行为配对样本为 `4` 名。EEG 层面可进入双条件主分析的被试为 `3` 名，另有 `1` 名仅适合进入敏感性分析。

### 4.2 疲劳诱发是否成功

从阶段趋势看，两种条件下被试在 `R3` 均表现出不同程度的疲劳积累。主观疲劳评分从基线到 `R3` 上升，`PVT` 反应时也表现出变慢方向，这说明 `2 小时` 模拟任务总体上达到了疲劳诱发目的。该判断主要基于主观评分与行为趋势的共同变化，而非正式推断统计结果。

### 4.3 `R3 -> R4` 恢复阶段的行为结果

本文以 `R4 - R3` 作为恢复量，反应时负值表示干预后更快。两种条件的描述性结果如下：

| 指标 | 静息恢复中位数 | 运动恢复中位数 | 方向解释 |
| --- | ---: | ---: | --- |
| 主观疲劳 | -1.50 | 0.00 | 静息在主观缓解上更积极 |
| PVT 中位 RT | -3.25 ms | -7.50 ms | 运动恢复方向更优 |
| 1-back 中位 RT | -2.50 ms | -67.00 ms | 运动恢复方向更优 |
| Stroop 中位 RT | +15.25 ms | -11.00 ms | 运动恢复方向更优 |

从均值与配对差值看，个体差异较大，但若优先依据中位数和方向性判断，运动条件在 `PVT`、`1-back` 和 `Stroop` 上均呈现出较积极的恢复趋势。对应地，4 名双条件配对被试的 `exercise - rest` 恢复量中位差分别为：

- `PVT`: `-1.25 ms`
- `1-back`: `-38.25 ms`
- `Stroop`: `-8.25 ms`

这说明在当前样本下，运动相较静息更可能促进客观认知绩效恢复，但优势大小并不稳定，且受个体差异影响明显。

另一方面，主观疲劳的平均变化上，静息为 `-1.12`，运动为 `-0.60`。这提示“主观感觉更放松”与“客观表现恢复更快”并不总是同步，静息更接近主观舒适恢复，而运动更接近功能性恢复。

### 4.4 EEG 频谱结果

正式频谱提取共处理 `11` 个 session 和 `610` 个 epoch。3 名双条件配对主分析被试中，最稳定的频谱结果集中在额区与顶枕区：

| ROI | 指标 | 静息均值 | 运动均值 | 运动-静息 | 一致方向 |
| --- | --- | ---: | ---: | ---: | --- |
| frontal | theta/beta | 2.301 | 1.471 | -0.829 | 3/3 运动更低 |
| parieto_occipital | theta/beta | 2.109 | 1.169 | -0.941 | 3/3 运动更低 |
| parieto_occipital | theta | 0.1255 | 0.1126 | -0.0128 | 3/3 运动更低 |
| parieto_occipital | beta | 0.0787 | 0.1156 | +0.0369 | 3/3 运动更高 |

这些结果共同指向一个方向：运动恢复后，额区和顶枕区的疲劳相关慢波负荷可能更低，而顶枕区较快频段活动相对更强。这一模式与“后部视觉-注意网络恢复到更高准备状态”的解释是一致的。

### 4.5 EEG 样本熵结果

样本熵提取同样覆盖 `11` 个 session 和 `610` 个 epoch。四个 ROI 中，最稳定的结果出现在顶枕区：

| ROI | 指标 | 静息均值 | 运动均值 | 运动-静息 | 一致方向 |
| --- | --- | ---: | ---: | ---: | --- |
| parieto_occipital | sample_entropy | 0.5589 | 0.6127 | +0.0538 | 3/3 运动更高 |

相比之下，`central`、`frontal` 和 `midline` 的样本熵方向不稳定。这说明当前复杂度结果并不支持“全脑一致恢复”的解释，而更适合表述为“后部脑区信号复杂度在运动条件下出现较一致回升”。

## 5 讨论

### 5.1 运动是否比静息更有利于客观认知恢复

当前结果最清楚的结论不是“运动全面优于静息”，而是“运动更可能优先促进客观行为恢复”。这一结论与既有文献高度一致。Oberste 等（2021）发现，急性有氧运动在认知灵活性和主观恢复上优于低活动对照；Dong 等（2025）表明，运动可促进 mental fatigue 后的工作记忆恢复；Yanagisawa 等（2010）和 Endo 等（2013）则为 `Stroop` 类执行控制恢复提供了稳健支持。与之对应，本研究中 `Stroop` 和 `1-back` 的恢复方向均优于静息，而 `PVT` 也呈现较好的中位恢复趋势。

不过，这种优势并不意味着运动对所有认知成分都稳定有效。Jeyarajan 等（2025）在 `PVT` 上没有观察到运动对 vigilance fatigue 的明确缓解，Shirzad 等（2026）也未发现运动在 `PVT` 与主观 fatigue 上明显优于安慰剂。这与本研究形成了重要对照：如果未来补足样本后 `PVT` 优势减弱甚至消失，并不会推翻本研究，而是提示“持续警觉”本来就是急性运动效应最不稳定的领域之一。

### 5.2 主观恢复与客观恢复为何不同步

本研究中静息在主观疲劳缓解上并不弱于运动，但在客观行为恢复上落后于运动。这一结果值得重视，因为它可能反映两类恢复过程并不相同：静息更容易提升主观舒适感，运动则更可能提升执行控制和加工效率。文献中也存在类似现象，即运动后的主观状态改善面通常更广，而客观行为获益更集中在某些认知成分上。

从应用角度看，这一区分具有现实意义。如果排班间歇的目标是“让人感觉放松”，静息依然有价值；如果目标是“让人在短时间内重新进入更高效的监控与判断状态”，运动可能更有潜力。因此，未来工作不应简单把“疲劳恢复”视作单一维度，而应区分主观恢复、警觉恢复和执行控制恢复。

### 5.3 EEG 结果的机制解释

本研究最稳定的 EEG 结果是 `frontal theta/beta` 和 `parieto_occipital theta/beta` 在运动条件下下降，以及 `parieto_occipital beta` 与 `sample entropy` 上升。结合文献，可以形成一个相对连贯的机制框架。

第一，`frontal theta/beta` 下降可解释为前额补偿性控制负荷下降。Tran 等（2020）指出，认知疲劳最稳健的脑电表征之一是 `theta` 上升；Wascher 等（2014）进一步提出，`frontal theta` 升高代表为维持任务表现而增加的补偿性控制。因而，在运动恢复后若该比值下降，更合理的解释不是“前额系统更弱”，而是“前额系统不再需要像静息恢复后那样高负荷补偿”。

第二，`parieto_occipital theta/beta` 下降与 `parieto_occipital beta` 上升，说明后部视觉-注意网络可能从疲劳相关的低警觉状态转向更高准备状态。Tanaka 等（2012）和 Li 等（2020）都提示，顶叶/后部 `beta` 对 fatigue 很敏感，且不同采集状态下后部频谱变化具有很强的任务相关性。Ciria 等（2019）和 Hosang 等（2022）则从运动 EEG 的角度说明，运动能够重整与注意和信息加工相关的振荡模式。因此，本研究观察到的顶枕区快频成分增强，与“信息采样和视觉-注意耦合恢复”是相容的。

第三，`parieto_occipital sample entropy` 上升为“恢复中的网络灵活性回升”提供了复杂度视角支持。Zhai 等（2022）指出，mental fatigue 伴随复杂度下降；Wang 等（2018）进一步显示，`theta/beta` 上升和 `sample entropy` 下降常与反应时恶化同步。本研究中 `theta/beta` 回落与 `sample entropy` 回升同时出现，方向上正好与“从疲劳状态向恢复状态移动”一致。需要强调的是，这一结果目前仅限于顶枕区，不能泛化为全脑复杂度普遍提升。

综合这些结果，可以把当前 EEG 发现概括为：运动并非简单“降低脑活动”，而是可能促使额区从高补偿负荷状态退出，同时提升顶枕区与持续注意、视觉处理相关网络的准备性和动态灵活性。这样的解释与本研究的行为结果是互相支撑的。

### 5.4 与空管场景的关系

本研究之所以具有应用价值，关键在于任务场景与空管工作特征高度贴近。Borghini 等（2017）证明，专业空管员在生态化任务中可呈现可区分的 EEG 认知控制模式；Sebastiani 等（2020）则进一步表明，在专业空管员和高生态效度 ATM 场景中，EEG 指标能够较高准确率表征 vigilance 变化。Dasari 等（2010）还发现，在 `2 小时` 模拟空管任务中，中央与顶叶皮层的 `theta/alpha/beta` 模式会随 time-on-task 发生显著变化。

因此，本研究并不是把一般实验室结果简单外推到空管情境，而是在已有空管 EEG 研究基础上，进一步讨论“在疲劳已经形成之后，何种间歇恢复方式更值得优先考虑”。从当前证据看，中等强度运动更可能服务于“快速恢复客观认知功能”，而静息更可能服务于“快速获得主观放松感”。这一差异本身就值得在排班与间歇设计中被纳入考虑。

### 5.5 局限性

本研究的局限性主要包括以下几点：

1. 样本量有限。当前行为双条件配对仅 `4` 名，EEG 主分析配对仅 `3` 名。
2. 数据完整性仍有限。部分被试缺少某一条件，个别 EEG 窗口覆盖率不足，仅能进入敏感性分析。
3. 当前 EEG 结果为 ROI 级描述，不是源定位结论，也尚未纳入连接分析和正式推断统计。
4. 行为数据中存在重复 `1-back block` 和轮次补推等问题，虽然已记录处理规则，但仍可能带来不确定性。
5. 本稿暂未整合 ECG、sEMG、呼吸和面部疲劳指标，因此对“多模态机制”的解释仍以 EEG 为主。

### 5.6 后续分析建议

在现有结果基础上，后续最值得推进的工作包括：

1. 继续补齐双条件样本，优先完成 `Subject_01gtz`、`Subject_02zbh`、`Subject_05hjz`、`Subject_06kzk` 的运动条件，以及 `Subject_09hw` 的静息条件。
2. 对当前 `R3 -> R4` 行为恢复量与 EEG 恢复量开展相关分析，增强“机制解释”部分的说服力。
3. 在样本稍有扩大后，优先对 `PVT`、`1-back`、`Stroop` 的恢复量做正式统计检验，并报告效应量与置信区间。
4. 在 EEG 层面继续推进敏感性分析、连接分析以及与其他模态的时间对齐。

## 6 结论

基于当前可用样本和已完成分析，可以得到如下阶段性结论。第一，`2 小时` 模拟空管任务总体上能够诱发认知疲劳。第二，与静息休息相比，中等强度运动在 `R3 -> R4` 阶段更可能促进客观认知绩效恢复，尤其体现在 `PVT`、`1-back` 和 `Stroop` 反应时的方向性改善上。第三，静息在主观疲劳缓解上并不一定弱于运动，提示主观恢复与功能性恢复可能属于不同维度。第四，运动后的 EEG 恢复窗口表现为 `frontal/parieto-occipital theta/beta` 下降、`parieto_occipital beta` 上升和 `parieto_occipital sample entropy` 回升，这一模式可被解释为前额补偿负荷下降、顶枕区信息处理准备性增强以及后部脑区动态复杂度恢复。总体而言，当前证据支持把本研究定位为一项基于现有样本的探索性研究：行为结果是主结果，EEG 结果为机制性支持。

## 附录：本研究与核心文献的对应关系

| 主题 | 核心文献 | 对本研究的意义 |
| --- | --- | --- |
| 急性运动总体认知效应 | Chang et al., 2012；Ludyga et al., 2016 | 支持按任务成分拆分行为指标，而非用单一总分 |
| 疲劳后运动恢复 | Oberste et al., 2021；Dong et al., 2025 | 支持运动对执行控制和工作记忆恢复的可能优势 |
| 持续警觉的不一致证据 | Jeyarajan et al., 2025；Shirzad et al., 2026 | 支持对 `PVT` 结果保持谨慎解释 |
| Stroop/前额叶机制 | Yanagisawa et al., 2010；Endo et al., 2013 | 支持运动与执行控制改善的神经机制路径 |
| 疲劳 EEG 综述 | Tran et al., 2020；Wascher et al., 2014 | 支持 `theta` 和 `theta/beta` 的疲劳解释框架 |
| 顶枕区疲劳表征 | Tanaka et al., 2012；Li et al., 2020 | 支持后部 `beta` 与疲劳/恢复状态关系 |
| 复杂度恢复 | Zhai et al., 2022；Wang et al., 2018 | 支持 `sample entropy` 回升可被解释为复杂度恢复 |
| 空管生态效度背景 | Borghini et al., 2017；Sebastiani et al., 2020；Dasari et al., 2010 | 支持本研究场景选择与 EEG 指标应用价值 |

## 参考文献

1. Borghini, G., Aricò, P., Di Flumeri, G., et al. (2017). EEG-Based Cognitive Control Behaviour Assessment: an Ecological study with Professional Air Traffic Controllers. *Scientific Reports, 7*, 547. [https://doi.org/10.1038/s41598-017-00633-7](https://doi.org/10.1038/s41598-017-00633-7)
2. Chang, Y.-K., Labban, J. D., Gapin, J. I., & Etnier, J. L. (2012). The effects of acute exercise on cognitive performance: a meta-analysis. *Brain Research, 1453*, 87-101. [https://doi.org/10.1016/j.brainres.2012.02.068](https://doi.org/10.1016/j.brainres.2012.02.068)
3. Ciria, L. F., Luque-Casado, A., Sanabria, D., et al. (2019). Oscillatory brain activity during acute exercise: Tonic and transient neural response to an oddball task. *Psychophysiology, 56*(6), e13326. [https://doi.org/10.1111/psyp.13326](https://doi.org/10.1111/psyp.13326)
4. Dasari, D., Crowe, C., Ling, C., Zhu, M., & Ding, L. (2010). EEG Pattern Analysis for Physiological Indicators of Mental Fatigue in Simulated Air Traffic Control Tasks. *Proceedings of the Human Factors and Ergonomics Society Annual Meeting, 54*(3), 205-209. [https://doi.org/10.1177/154193121005400304](https://doi.org/10.1177/154193121005400304)
5. Dong, W., Hu, L., & Hu, Q. (2025). The recovery effect of acute aerobic exercise and music intervention on working memory under mental fatigue. *Experimental Brain Research*. [https://doi.org/10.1007/s00221-025-07140-6](https://doi.org/10.1007/s00221-025-07140-6)
6. Endo, K., Matsukawa, K., Liang, N., et al. (2013). Dynamic exercise improves cognitive function in association with increased prefrontal oxygenation. *Journal of Physiological Sciences, 63*, 287-298. [https://doi.org/10.1007/s12576-013-0267-6](https://doi.org/10.1007/s12576-013-0267-6)
7. Hosang, L., Mouchlianitis, E., Guérin, S. M. R., & Karageorghis, C. I. (2022). Effects of exercise on electroencephalography-recorded neural oscillations: a systematic review. *International Review of Sport and Exercise Psychology*. [https://doi.org/10.1080/1750984X.2022.2103841](https://doi.org/10.1080/1750984X.2022.2103841)
8. Jeyarajan, G., Buwadi, L., Ayaz, A., et al. (2025). Passive and active exercise do not mitigate mental fatigue during a sustained vigilance task. *Experimental Brain Research*. [https://doi.org/10.1007/s00221-024-06950-4](https://doi.org/10.1007/s00221-024-06950-4)
9. Li, G., Huang, S., Xu, W., et al. (2020). The impact of mental fatigue on brain activity: a comparative study both in resting state and task state using EEG. *BMC Neuroscience, 21*, 20. [https://doi.org/10.1186/s12868-020-00569-1](https://doi.org/10.1186/s12868-020-00569-1)
10. Liu, X., Liu, J., Gai, S., Meyer, K., Xu, S., & Cai, X. (2016). Time-frequency distribution properties of event-related potentials in mental fatigue induced by visual memory tasks. *NeuroReport, 27*(14), 1031-1036. [https://doi.org/10.1097/WNR.0000000000000651](https://doi.org/10.1097/WNR.0000000000000651)
11. Ludyga, S., Gerber, M., Brand, S., Holsboer-Trachsler, E., & Pühse, U. (2016). Acute effects of moderate aerobic exercise on specific aspects of executive function in different age and fitness groups: a meta-analysis. *Psychophysiology, 53*(11), 1611-1626. [https://doi.org/10.1111/psyp.12736](https://doi.org/10.1111/psyp.12736)
12. Mou, H., Tian, S., Fang, Q., & Qiu, F. (2022). The Immediate and Sustained Effects of Moderate-Intensity Continuous Exercise and High-Intensity Interval Exercise on Working Memory. *Frontiers in Psychology, 13*, 766679. [https://doi.org/10.3389/fpsyg.2022.766679](https://doi.org/10.3389/fpsyg.2022.766679)
13. Oberste, M., de Waal, P., et al. (2021). Acute aerobic exercise to recover from mental exhaustion – a randomized controlled trial. *Physiology & Behavior, 239*, 113588. [https://doi.org/10.1016/j.physbeh.2021.113588](https://doi.org/10.1016/j.physbeh.2021.113588)
14. Sebastiani, M., et al. (2020). Neurophysiological Vigilance Characterisation and Assessment: Laboratory and Realistic Validations Involving Professional Air Traffic Controllers. *Brain Sciences, 10*(1), 48. [https://doi.org/10.3390/brainsci10010048](https://doi.org/10.3390/brainsci10010048)
15. Shirzad, A., Frewen, N., Morava, A., Elshawish, N., & Prapavessis, H. (2026). Differential effects of caffeine, acute aerobic exercise, and placebo on mental fatigue. *PLOS ONE*. [https://doi.org/10.1371/journal.pone.0348279](https://doi.org/10.1371/journal.pone.0348279)
16. Tanaka, M., Shigihara, Y., Ishii, A., et al. (2012). Effect of mental fatigue on the central nervous system: an electroencephalography study. *Behavioral and Brain Functions, 8*, 48. [https://doi.org/10.1186/1744-9081-8-48](https://doi.org/10.1186/1744-9081-8-48)
17. Tran, Y., Craig, A., Craig, R., Chai, R., & Nguyen, H. (2020). The influence of mental fatigue on brain activity: Evidence from a systematic review with meta-analyses. *Psychophysiology, 57*(5), e13554. [https://doi.org/10.1111/psyp.13554](https://doi.org/10.1111/psyp.13554)
18. Wang, H., Dragomir, A., Abbasi, N. I., et al. (2018). A novel real-time driving fatigue detection system based on wireless dry EEG. *Cognitive Neurodynamics, 12*, 365-376. [https://doi.org/10.1007/s11571-018-9481-5](https://doi.org/10.1007/s11571-018-9481-5)
19. Wascher, E., Rasch, B., Sänger, J., et al. (2014). Frontal theta activity reflects distinct aspects of mental fatigue. *Biological Psychology, 96*, 57-65. [https://doi.org/10.1016/j.biopsycho.2013.11.010](https://doi.org/10.1016/j.biopsycho.2013.11.010)
20. Yanagisawa, H., Dan, I., Tsuzuki, D., et al. (2010). Acute moderate exercise elicits increased dorsolateral prefrontal activation and improves cognitive performance with Stroop test. *NeuroImage, 50*(4), 1702-1710. [https://doi.org/10.1016/j.neuroimage.2009.12.023](https://doi.org/10.1016/j.neuroimage.2009.12.023)
21. Zhai, Y., Li, Y., Zhou, S., et al. (2022). Mental fatigue decreases complexity: Evidence from multiscale entropy analysis of instantaneous frequency variation in alpha rhythm. *Frontiers in Human Neuroscience, 16*, 906735. [https://doi.org/10.3389/fnhum.2022.906735](https://doi.org/10.3389/fnhum.2022.906735)
22. Zheng, K., Zou, L., Wei, G., & Huang, T. (2021). Concurrent Performance of Executive Function during Acute Bouts of Exercise in Adults: A Systematic Review. *Brain Sciences, 11*(10), 1364. [https://doi.org/10.3390/brainsci11101364](https://doi.org/10.3390/brainsci11101364)

## 写作备注

- 当前版本已经把“研究思路、数据处理方法、研究意义、研究结果”完整串联起来。
- 若下一步用于正式提交，优先补三类内容：正式统计检验、图表编号与图注、参考文献终校。
- 参考文献已尽量按 DOI 或官方页面核对；若用于最终提交，仍建议统一按目标学校或期刊格式再做一轮格式校正。

