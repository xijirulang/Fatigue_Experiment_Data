# AGENTS.md

## 项目定位

本工作区用于毕业论文和小论文相关的多模态认知疲劳研究。当前管理原则是：

1. 先完成第一篇小论文：`EEG 样本熵 / 复杂度` 方向。
2. 图论连接分析作为第二篇候选论文或毕业论文高阶机制章节。
3. 行为数据作为疲劳诱发和恢复效果的主证据，不单独拆成小论文方向。

核心叙事不再是“三条平行方向”，而是：

- 行为数据证明疲劳诱发和恢复趋势。
- 样本熵解释恢复窗口内 EEG 复杂度变化。
- 脑连接图解释后续可能的网络重构机制。

## 总体原则

- 所有分析产物统一放在 `Analysis/` 下。
- 不再使用旧目录名 `Anlysis/`。
- 行为时间戳是多模态对齐的主时钟。
- 当前第一优先级是把 `Analysis/02_entropy_paper/` 整理成可投稿的小论文工作区。
- 结果表述采用保守口径，避免把探索性趋势写成正式显著性结论。
- 不伪造、不克隆、不静默覆盖缺失被试数据。
- 后续新建任何项目管理、分析或写作目录时，必须同步创建中文 `说明.txt`，说明该目录用途、内容类型和注意事项。

## 原始数据访问约束

- 未经用户明确批准，不批量读取全部原始生理数据。
- 读取原始 `.eeg`、`.xls`、`.xlsx` 前，需要用户明确同意。
- 优先使用已生成的汇总表、审计表、摘要文档和图表。
- 如必须修正 BrainVision 头文件内的 `DataFile` / `MarkerFile` 引用，必须记录触及文件。

## 目录约定

### 根目录

- `Subject_*`：正式被试原始数据，默认不进 Git。
- `Test_*`：测试或预实验数据，默认不进入正式分析。
- `Subject_0# - 副本*`：副本目录，默认排除。
- `Analysis/`：全部分析脚本、结果、图表和论文草稿。
- `G_theoryOnFatigue/`：图论专项工作区，后续逐步并入或映射到图论论文目录。
- `文献调研/`：文献问答、阅读笔记和参考文献线索；其中内容进入正文前必须核验，不直接等同于可引用文献。

### 建议的 Analysis 结构

- `Analysis/00_audit/`：被试完成度、EEG 盘点、数据质量审计。
- `Analysis/01_behavior/`：行为趋势、恢复量、行为图表。
- `Analysis/02_entropy_paper/`：第一篇样本熵小论文。
- `Analysis/03_graph_paper/`：图论连接小论文或毕业论文机制章节。
- `Analysis/90_shared/`：公共配置、运行环境、MNE helper。
- `Analysis/99_archive/`：旧版草稿、废弃探索、历史结果。

现有旧目录不需要一次性全部搬迁。后续每次只整理一个研究单元，避免大规模路径破坏。
每个项目管理目录都应保留中文 `说明.txt`；如果目录用途发生变化，需要同步更新该说明文件。

## 第一篇小论文：样本熵复杂度

### 推荐主线

连续模拟空管任务诱发疲劳；运动干预在部分行为指标上呈现更积极恢复趋势；恢复窗口内运动条件的枕顶区 EEG 样本熵高于静息，提示运动可能促进视觉-注意相关神经动态复杂度恢复。

### 证据层级

- 主行为证据：`PVT median RT` 的 `R3 -> R4` 恢复变化。
- 趋势支持：`1-back RT`、`Stroop RT`。
- 不宜作为运动优于静息证据：主观疲劳 `SP`、多数准确率指标。
- 主 EEG 指标：`parieto_occipital sample_entropy`。
- 解释边界：样本熵不能直接、单独、线性表征疲劳程度；它更适合作为 EEG 复杂度和恢复调节状态指标。

### 推荐工作区

- `Analysis/02_entropy_paper/scripts/`
- `Analysis/02_entropy_paper/data/`
- `Analysis/02_entropy_paper/figures/`
- `Analysis/02_entropy_paper/tables/`
- `Analysis/02_entropy_paper/drafts/`
- `Analysis/02_entropy_paper/notes/`

## 图论连接方向

图论当前不作为第一篇小论文主线。它适合定位为第二篇论文或毕业论文中的网络机制章节。

### 当前解释边界

- 脑连接图不能直接表征“疲劳程度”。
- 它更适合表征恢复过程中的脑网络组织方式和策略变化。
- 当前 alpha 图指标结果可写成“运动恢复可能伴随 alpha 频段网络重构”，不应写成“网络越低越好”。

## EEG 环境约定

- 推荐环境：`D:\27004\Fatigue_Experiment_Data\.conda\envs\eeg-py311`
- Python：`3.11.15`
- MNE 脚本必须在 `import mne` 前执行：

```python
from eeg_runtime_env import prepare_eeg_runtime_env
prepare_eeg_runtime_env()
import mne
```

对应 helper：`Analysis/90_shared/scripts/eeg_runtime_env.py`

## Git 管理规则

当前采用简单稳定的分支策略：

- `main`：稳定公共版本。
- `local`：本地综合工作分支。
- `paper-entropy-complexity`：第一篇样本熵小论文。
- `paper-graph-connectivity`：后续图论连接论文。

由于当前环境对带 `/` 的分支名不稳定，分支名优先使用短横线。

### 提交前缀

- `[infra]`：目录、路径、配置、公共 helper。
- `[behavior]`：行为数据整理与图表。
- `[entropy]`：样本熵小论文。
- `[graph]`：图论连接分析。
- `[draft]`：论文草稿。

### 工作规则

- 同一次提交只做一种类型的修改。
- 第一篇小论文相关文件优先进入 `Analysis/02_entropy_paper/`。
- 图论结果暂时保留在 `G_theoryOnFatigue/`，需要写第二篇时再整理到 `Analysis/03_graph_paper/`。
- 不在熵论文分支里推进图论正文，不在图论分支里顺手改熵论文草稿。

## 当前写作定位

第一篇小论文建议题目方向：

`模拟空管任务后运动与静息恢复的脑电复杂度差异：基于枕顶区样本熵的初步证据`

最稳妥结论：

运动干预可能促进模拟空管任务后恢复窗口内枕顶区 EEG 复杂度回升，该现象与 PVT 等行为恢复趋势相一致，提示样本熵可作为高负荷认知任务后恢复状态评估的候选机制指标。
