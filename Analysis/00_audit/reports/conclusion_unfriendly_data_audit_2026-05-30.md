# 当前不利于结论的数据与问题数据清单（2026-05-30）

## 文档目的

- 这份文档专门整理当前**不利于“运动恢复优于静息恢复”结论**的证据。
- 分为两类：
  - `硬问题`：数据重复、缺失、轮次推断、仅敏感性纳入等，会影响纳入可信度。
  - `软问题`：即使数据可纳入，但结果方向本身不完全支持“运动更优”。
- 本文档只基于当前分析产物、行为文件、可读元数据和已生成的审计结果整理，不涉及对原始 `.eeg` 内容的新增人工判读。

## 一、硬问题：会削弱结论可信度的数据问题

### 1. 面部疲劳 `vision` 数据存在跨被试重复文件

这类问题意味着 `vision` 当前不适合作为本轮主结论证据，只适合后续做保守筛选后局部使用。

#### 重复组 1

- `D:\27004\Fatigue_Experiment_Data\Subject_09hw\vision_s\20260525_175638_summary.jsonl`
- `D:\27004\Fatigue_Experiment_Data\Subject_12wgl+\vision_s\20260525_175638_summary.jsonl`
- 两文件 `SHA256` 完全一致：`14D28E846ABBC2A2394505B92B37CB4D545B9BB861E4E807DA100FB5A5F5B1CF`

#### 重复组 2

- `D:\27004\Fatigue_Experiment_Data\Subject_03ysn+\vision_s\s-20260521_093158_summary.jsonl`
- `D:\27004\Fatigue_Experiment_Data\Subject_04fy+\vision\20260521_093158_summary.jsonl`
- 两文件 `SHA256` 完全一致：`52205994D7864852FB1F8FA5C777704CA630042445A607E75B553A587264E021`

#### 对结论的影响

- 这说明 `vision` 至少存在跨被试文件放置错误或重复复制问题。
- 因此，本轮论文主结果不应依赖 `vision` 来支撑“运动优于静息”的结论。

### 2. 配对样本仍然偏少，且行为与 EEG 的配对样本数不一致

#### 行为配对样本

- 当前同时完成静息与运动行为数据的被试共 `6` 名。
- 依据文件：`D:\27004\Fatigue_Experiment_Data\Analysis\\01_behavior\\data\behavior_trend_summary.md`

#### EEG 主分析配对样本

- 当前满足 `ready_main` 标准、可进入 EEG 主分析的配对被试仅 `5` 名：
  - `Subject_03ysn+`
  - `Subject_04fy+`
  - `Subject_07qkz+`
  - `Subject_11gzc+`
  - `Subject_12wgl+`
- 依据文件：
  - `D:\27004\Fatigue_Experiment_Data\Analysis\eeg_v1\features_v1\eeg_v1_paired_summary.md`
  - `D:\27004\Fatigue_Experiment_Data\Analysis\\00_audit\\reports\subject_completion_overview.csv`

#### 仅能进入敏感性分析的被试

- `Subject_08lj++` 当前不是主分析样本，只达到敏感性分析标准。
- 位置：
  - `D:\27004\Fatigue_Experiment_Data\Analysis\eeg_v1\eeg_v1_session_plan.csv`
- 当前状态：
  - `rest`: `coverage_ratio = 0.7837952133634645`, `inclusion_tier = sensitivity`
  - `exercise`: `coverage_ratio = 0.777086320635205`, `inclusion_tier = sensitivity`

#### 对结论的影响

- 目前行为主结论和 EEG 机制解释不是完全基于同一批被试。
- 这会削弱“行为变化与 EEG 机制一一对应”的论证强度。

### 3. 多名被试仍然只有单条件，无法进入真正的配对比较

#### 缺运动条件

- `D:\27004\Fatigue_Experiment_Data\Subject_01gtz`
- `D:\27004\Fatigue_Experiment_Data\Subject_02zbh`
- `D:\27004\Fatigue_Experiment_Data\Subject_05hjz`
- `D:\27004\Fatigue_Experiment_Data\Subject_06kzk`

#### 缺静息条件

- `D:\27004\Fatigue_Experiment_Data\Subject_09hw`
- `D:\27004\Fatigue_Experiment_Data\Subject_10lyr`
- `D:\27004\Fatigue_Experiment_Data\Subject_13xzh`
- `D:\27004\Fatigue_Experiment_Data\Subject_14yyw`
- `D:\27004\Fatigue_Experiment_Data\Subject_15tsc`

#### 依据文件

- `D:\27004\Fatigue_Experiment_Data\Analysis\\00_audit\\reports\subject_completion_overview.csv`
- `D:\27004\Fatigue_Experiment_Data\Analysis\\00_audit\\reports\subject_completion_overview.md`

#### 对结论的影响

- 当前真正能支撑“运动 vs 静息”配对比较的样本规模仍然有限。
- 样本不平衡会降低结论稳定性，也不利于后续正式统计检验。

### 4. 行为数据中存在轮次推断和重复 block 问题

#### `Subject_01gtz` 的轮次并非原始元数据直接给出，而是按时间顺序推断

- `D:\27004\Fatigue_Experiment_Data\Subject_01gtz\behavior\experiment_data_2026-05-19T01-02-05-366Z.jsonl`
- `D:\27004\Fatigue_Experiment_Data\Subject_01gtz\behavior\experiment_data_2026-05-19T01-58-23-370Z.jsonl`
- `D:\27004\Fatigue_Experiment_Data\Subject_01gtz\behavior\experiment_data_2026-05-19T02-56-41-562Z.jsonl`
- `D:\27004\Fatigue_Experiment_Data\Subject_01gtz\behavior\experiment_data_2026-05-19T03-31-43-681Z.jsonl`
- 依据文件：`D:\27004\Fatigue_Experiment_Data\Analysis\\01_behavior\\data\behavior_session_metrics.csv`

#### `Subject_04fy+` 的静息 R1 存在重复 `1-back` block

- 文件位置：
  - `D:\27004\Fatigue_Experiment_Data\Subject_04fy+\behavior\FY_20260521_093130_R1.jsonl`
- 当前审计结果：
  - `nback_block_count = 2`
- 当前处理方式：
  - 保留最后一个完整 `51` 行 block
- 依据文件：
  - `D:\27004\Fatigue_Experiment_Data\Analysis\\01_behavior\\data\behavior_session_metrics.csv`
  - `D:\27004\Fatigue_Experiment_Data\Analysis\\01_behavior\\data\behavior_trend_summary.md`

#### 对结论的影响

- 这类问题会降低部分行为指标的原始整洁度。
- 虽然目前已有保守处理规则，但它仍然属于论文中需要透明说明的局限。

## 二、软问题：结果方向本身并不总是支持“运动更优”

### 1. 行为配对结果并非所有被试、所有任务都支持运动更优

这里采用的是 `exercise delta - rest delta` 的解释方式。

- 对反应时指标来说，负值更有利于运动。
- 正值表示静息恢复幅度更大，或运动恢复更差。

#### `Subject_03ysn+`：三项 RT 都不支持运动优于静息

- 差值结果：
  - `PVT diff = 45.00 ms`
  - `1-back diff = 288.50 ms`
  - `Stroop diff = 286.50 ms`
- 对应原始阶段文件：
  - 运动：
    - `D:\27004\Fatigue_Experiment_Data\Subject_03ysn+\behavior_s\S-YSN_20260521_202633_R3.jsonl`
    - `D:\27004\Fatigue_Experiment_Data\Subject_03ysn+\behavior_s\S-YSN_20260521_210204_R4.jsonl`
  - 静息：
    - `D:\27004\Fatigue_Experiment_Data\Subject_03ysn+\behavior\YSN_20260520_213157_R3.jsonl`
    - `D:\27004\Fatigue_Experiment_Data\Subject_03ysn+\behavior\YSN_20260520_220735_R4.jsonl`

#### `Subject_07qkz+`：`1-back`、`Stroop` 和主观疲劳不支持运动更优

- 差值结果：
  - `1-back diff = 14.00 ms`
  - `Stroop diff = 43.00 ms`
  - `SP diff = 3`
- 对应原始阶段文件：
  - 运动：
    - `D:\27004\Fatigue_Experiment_Data\Subject_07qkz+\behavior_s\s-QKZ_20260524_112434_R3.jsonl`
    - `D:\27004\Fatigue_Experiment_Data\Subject_07qkz+\behavior_s\s-QKZ_20260524_120020_R4.jsonl`
  - 静息：
    - `D:\27004\Fatigue_Experiment_Data\Subject_07qkz+\behavior\QKZ_20260523_115341_R3.jsonl`
    - `D:\27004\Fatigue_Experiment_Data\Subject_07qkz+\behavior\QKZ_20260523_122931_R4.jsonl`

#### `Subject_11gzc+`：`1-back` 不支持运动更优

- 差值结果：
  - `1-back diff = 52.00 ms`
- 对应原始阶段文件：
  - 运动：
    - `D:\27004\Fatigue_Experiment_Data\Subject_11gzc+\behavior_s\GZC_20260527_112744_R3.jsonl`
    - `D:\27004\Fatigue_Experiment_Data\Subject_11gzc+\behavior_s\GZC_20260527_120256_R4.jsonl`
  - 静息：
    - `D:\27004\Fatigue_Experiment_Data\Subject_11gzc+\behavior\GZC_20260529_112322_R3.jsonl`
    - `D:\27004\Fatigue_Experiment_Data\Subject_11gzc+\behavior\GZC_20260529_115842_R4.jsonl`

#### `Subject_12wgl+`：`Stroop` 对运动优势支持较弱

- 差值结果：
  - `Stroop diff = 5.50 ms`
- 对应原始阶段文件：
  - 运动：
    - `D:\27004\Fatigue_Experiment_Data\Subject_12wgl+\behavior_s\s-WGL_20260526_201058_R3.jsonl`
    - `D:\27004\Fatigue_Experiment_Data\Subject_12wgl+\behavior_s\s-WGL_20260526_204613_R4.jsonl`
  - 静息：
    - `D:\27004\Fatigue_Experiment_Data\Subject_12wgl+\behavior\WGL_20260529_200326_R3.jsonl`
    - `D:\27004\Fatigue_Experiment_Data\Subject_12wgl+\behavior\WGL_20260529_203854_R4.jsonl`

#### 组层面也不是所有任务都用“均值”支持运动更优

- 依据文件：`D:\27004\Fatigue_Experiment_Data\Analysis\\01_behavior\\data\behavior_trend_summary.md`
- 配对差值均值：
  - `PVT mean diff = -12.25 ms`，支持运动更优
  - `1-back mean diff = 16.92 ms`，不支持运动更优
  - `Stroop mean diff = 17.67 ms`，不支持运动更优
- 配对差值中位数：
  - `PVT median diff = -6.75 ms`
  - `1-back median diff = -10.75 ms`
  - `Stroop median diff = -27.00 ms`

#### 对结论的影响

- 如果只看均值，`1-back` 和 `Stroop` 并不支持“运动更优”。
- 这说明当前行为结果存在明显个体差异，结论不能写得过满。

### 2. 静息组恢复量的“均值”和“中位数”方向不一致，提示存在明显离群影响

依据文件：`D:\27004\Fatigue_Experiment_Data\Analysis\\01_behavior\\data\behavior_trend_summary.md`

#### 静息组 `R4 - R3`

- `PVT mean delta = 1.15 ms`，但 `median delta = -3.25 ms`
- `1-back mean delta = 22.85 ms`，但 `median delta = -2.50 ms`
- `Stroop mean delta = 46.35 ms`，但 `median delta = -4.75 ms`

这说明静息组中存在少数恢复很差甚至明显恶化的 session，把均值抬高了。

#### 典型例子：`Subject_06kzk`

- 文件位置：
  - `D:\27004\Fatigue_Experiment_Data\Subject_06kzk\behavior\KZK_20260522_202322_R3.jsonl`
  - `D:\27004\Fatigue_Experiment_Data\Subject_06kzk\behavior\KZK_20260522_210045_R4.jsonl`
- 当前恢复量：
  - `PVT median delta = 87.0 ms`
  - `1-back median delta = 644.0 ms`
  - `Stroop median delta = 781.0 ms`

#### 对结论的影响

- 这说明当前小样本结果对个别异常 session 比较敏感。
- 如果只报均值，结果很容易被离群值带偏。

### 3. EEG 并不是所有指标都一致支持运动更优

依据文件：

- `D:\27004\Fatigue_Experiment_Data\Analysis\eeg_v1\features_v1\eeg_v1_paired_group_summary.csv`
- `D:\27004\Fatigue_Experiment_Data\Analysis\eeg_v1\features_v1\eeg_v1_entropy_paired_group_summary.csv`

#### 中央区结果较混合

- `central theta_over_alpha`：`exercise - rest = +0.062257`，方向上更像运动更高，且仅 `3/5` 同向
- `central theta_over_beta`：`exercise - rest = -0.063784`，但同向性也只有 `3/5`
- `central alpha`：`3` 名被试运动更高，`2` 名更低
- `central beta`：`2` 名被试运动更高，`3` 名更低

#### 额区并非所有特征都同向

- `frontal beta`：`exercise - rest = +0.009261`，`3/5` 被试运动更高
- `frontal theta`：`exercise - rest = -0.008444`，`3/5` 被试运动更低
- 说明额区并不是所有单一频段都稳定支持同一个方向

#### 样本熵结果也有稳定性差异

- `parieto_occipital sample_entropy`：支持最稳定，`5/5` 运动更高
- `frontal sample_entropy`：`3/5` 运动更高，稳定性一般
- `central sample_entropy`：`2/5` 运动更高，`3/5` 更低
- `midline sample_entropy`：均值差 `0.007150`，接近零，方向不稳定

#### 对结论的影响

- EEG 目前最稳定支持的是“额区/顶枕区 `theta_over_beta` 下降”和“顶枕区 `beta`、样本熵升高”。
- 但如果把结论写成“运动使所有脑区、所有指标都更优”，将与当前数据不符。

## 三、当前最稳妥的写法建议

### 可以写

- 当前结果**支持一种阶段性趋势**：运动干预后，行为恢复在部分指标上优于静息，且 EEG 在额区和顶枕区出现了若干一致方向的变化。
- 运动优势在 `PVT` 和顶枕区 EEG 指标上相对更稳定。

### 不建议直接写

- “运动显著优于静息”
- “所有行为指标均支持运动更优”
- “所有 EEG 指标均支持运动更优”
- “vision、EEG、行为三模态一致证明运动优于静息”

### 更合适的表述

- “当前小样本结果提示运动干预可能较静息干预带来更有利的恢复趋势”
- “这一趋势在 PVT、顶枕区 `beta`、顶枕区 `theta_over_beta` 以及顶枕区样本熵指标上更为一致”
- “但 1-back、Stroop 和部分 ROI 指标仍存在个体差异，需在扩大样本后进一步验证”


