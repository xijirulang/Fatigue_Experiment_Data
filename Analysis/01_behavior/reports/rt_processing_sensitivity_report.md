# RT 处理敏感性报告

## 结论先行
- `pvt` 最稳的方法是 `abs_median_100_1000`，综合趋势分数 0.750。
- `1back` 最稳的方法是 `ies_150_2000`，综合趋势分数 0.622。
- `stroop` 最稳的方法是 `raw_median`，综合趋势分数 0.472。

## 如何判断“方法好不好”
- 同时看三件事：`R1 -> R3` 是否朝疲劳方向变化、`R3 -> R4` 在运动组是否回到更好方向、配对比较里运动是否比静息更有利。
- 对 RT 指标，理想方向是 `R1 -> R3` 变慢，`R3 -> R4` 变快，且运动组回落幅度更大。
- 对 `1/RT` 速度指标，方向相反：疲劳阶段应下降，恢复阶段应回升。

## 方法比较
### pvt
- `abs_median_100_1000`: fatigue mean 18.380, paired recovery mean -16.750, fatigue support 17/25, exercise-favored paired support 8/10, score 0.750.
- `raw_median`: fatigue mean 18.900, paired recovery mean -16.000, fatigue support 17/25, exercise-favored paired support 8/10, score 0.750.
- `trim3sd_mean_100_1000`: fatigue mean 21.589, paired recovery mean -19.201, fatigue support 16/25, exercise-favored paired support 7/10, score 0.729.
- `inv_speed_100_1000`: fatigue mean -0.218, paired recovery mean 0.205, fatigue support 16/25, exercise-favored paired support 7/10, score 0.729.

### 1back
- `ies_150_2000`: fatigue mean -65.840, paired recovery mean -54.390, fatigue support 8/25, exercise-favored paired support 7/10, score 0.622.
- `trim3sd_mean_150_2000`: fatigue mean -65.347, paired recovery mean -15.101, fatigue support 6/25, exercise-favored paired support 7/10, score 0.570.
- `raw_mean`: fatigue mean -86.281, paired recovery mean -15.768, fatigue support 6/25, exercise-favored paired support 6/10, score 0.562.
- `abs_mean_150_2000`: fatigue mean -71.905, paired recovery mean -19.933, fatigue support 6/25, exercise-favored paired support 6/10, score 0.536.

### stroop
- `raw_median`: fatigue mean -27.820, paired recovery mean 7.250, fatigue support 10/25, exercise-favored paired support 4/10, score 0.472.
- `raw_mean`: fatigue mean -3.401, paired recovery mean 26.901, fatigue support 13/25, exercise-favored paired support 4/10, score 0.461.
- `ies_150_2000`: fatigue mean -11.649, paired recovery mean 33.477, fatigue support 14/25, exercise-favored paired support 4/10, score 0.448.
- `log_mean_150_2000`: fatigue mean -19.089, paired recovery mean 18.301, fatigue support 12/25, exercise-favored paired support 4/10, score 0.447.

## 最影响趋势的被试
- `raw_mean` 中 `Subject_11gzc+` 的影响值最大，完整均值 -21.364，剔除后 -9.391，绝对改变量 11.973，不改方向。
- `abs_mean_100_1000` 中 `Subject_12wgl+` 的影响值最大，完整均值 -16.840，剔除后 -7.307，绝对改变量 9.533，不改方向。
- `winsor3sd_mean_100_1000` 中 `Subject_12wgl+` 的影响值最大，完整均值 -17.782，剔除后 -8.571，绝对改变量 9.211，不改方向。
- `raw_mean` 中 `Subject_12wgl+` 的影响值最大，完整均值 -21.364，剔除后 -12.333，绝对改变量 9.030，不改方向。
- `trim3sd_mean_100_1000` 中 `Subject_12wgl+` 的影响值最大，完整均值 -19.201，剔除后 -10.360，绝对改变量 8.841，不改方向。
- `log_mean_100_1000` 中 `Subject_12wgl+` 的影响值最大，完整均值 -16.257，剔除后 -8.248，绝对改变量 8.009，不改方向。
- `raw_median` 中 `Subject_12wgl+` 的影响值最大，完整均值 -16.000，剔除后 -9.000，绝对改变量 7.000，不改方向。
- `abs_median_100_1000` 中 `Subject_12wgl+` 的影响值最大，完整均值 -16.750，剔除后 -9.833，绝对改变量 6.917，不改方向。

## 可疑坏数据
- `Subject_09hw- exercise 1back baseline`: acc=90.0%, median=1485.0 ms, sd=526.4 ms, reasons=`very_slow_median_rt;high_rt_variability`.
- `Subject_07qkz+ rest 1back baseline`: acc=92.0%, median=806.0 ms, sd=642.7 ms, reasons=`high_rt_variability`.
- `Subject_15tsc+ exercise 1back baseline`: acc=92.0%, median=899.5 ms, sd=322.2 ms, reasons=`high_rt_variability`.
- `Subject_04fy+ rest 1back baseline`: acc=94.0%, median=783.0 ms, sd=214.8 ms, reasons=`repeated_task_block`.
- `Subject_10lyr+ rest 1back baseline`: acc=94.0%, median=710.0 ms, sd=337.3 ms, reasons=`high_rt_variability`.
- `Subject_14yyw exercise 1back baseline`: acc=96.0%, median=776.5 ms, sd=325.3 ms, reasons=`high_rt_variability`.
- `Subject_07qkz+ exercise 1back baseline`: acc=98.0%, median=751.0 ms, sd=458.8 ms, reasons=`high_rt_variability`.
- `Subject_08lj+ rest 1back baseline`: acc=98.0%, median=870.0 ms, sd=312.0 ms, reasons=`high_rt_variability`.
- `Subject_11gzc+ exercise 1back baseline`: acc=100.0%, median=943.0 ms, sd=347.8 ms, reasons=`high_rt_variability`.
- `Subject_09hw- exercise 1back fatigue_1`: acc=94.0%, median=1212.0 ms, sd=414.6 ms, reasons=`very_slow_median_rt;high_rt_variability`.
- `Subject_14yyw exercise 1back fatigue_1`: acc=94.0%, median=816.0 ms, sd=424.0 ms, reasons=`high_rt_variability`.
- `Subject_08lj+ rest 1back fatigue_1`: acc=96.0%, median=821.5 ms, sd=333.3 ms, reasons=`high_rt_variability`.

## 建议口径
- `PVT` 优先用绝对阈值清洗后的 `median RT` 或 `log mean RT`，因为它们最能压住长尾 lapse，同时保留疲劳和恢复趋势。
- `1-back` 和 `Stroop` 不建议只看 raw mean RT；更稳的是 `median RT` 或带准确率惩罚的 `IES`。
- 对论文主结论，建议把 `PVT` 作为主行为证据，再把 `1-back`/`Stroop` 作为趋势支持。
- 对明显崩坏的 session，不要直接静默删除，建议先在审计表中说明，再做敏感性分析展示“含/不含该 session”结果是否改变方向。
