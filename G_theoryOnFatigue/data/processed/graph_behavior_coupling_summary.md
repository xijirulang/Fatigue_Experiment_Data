# Graph-Behavior Coupling Summary

This analysis links fixed-node `debiased_wPLI` alpha graph deltas with behavioral recovery advantages.

Behavior definition:

- RT advantage = rest R3->R4 RT delta minus exercise R3->R4 RT delta.
- Accuracy advantage = exercise R3->R4 accuracy delta minus rest R3->R4 accuracy delta.
- Positive values mean exercise recovered more than rest.

Graph shift score:

- Larger score means stronger alpha graph shift in the direction observed in sensitivity analyses: lower global/local efficiency and node strength, higher characteristic path length.

## Primary Density 0.20: Alpha Graph Shift Score

| Behavior feature | N | Spearman r | Spearman p | Pearson r |
| --- | --- | --- | --- | --- |
| pvt_rt_median_delta_ms_exercise_advantage | 5 | -0.900 | 0.037 | -0.706 |
| rt_composite_exercise_advantage_z | 5 | -0.900 | 0.037 | -0.800 |
| stroop_acc_delta_pct_exercise_advantage | 5 | 0.821 | 0.089 | 0.845 |
| pvt_rt_mean_delta_ms_exercise_advantage | 5 | -0.700 | 0.188 | -0.749 |
| stroop_rt_median_delta_ms_exercise_advantage | 5 | -0.700 | 0.188 | -0.798 |
| acc_composite_exercise_advantage_z | 5 | 0.700 | 0.188 | 0.557 |
| stroop_rt_mean_delta_ms_exercise_advantage | 5 | -0.500 | 0.391 | -0.617 |
| nback_rt_mean_delta_ms_exercise_advantage | 5 | -0.300 | 0.624 | -0.597 |
| nback_rt_median_delta_ms_exercise_advantage | 5 | -0.100 | 0.873 | -0.477 |
| pvt_acc_delta_pct_exercise_advantage | 5 | -0.051 | 0.935 | -0.157 |
| nback_acc_delta_pct_exercise_advantage | 5 | 0.051 | 0.935 | 0.203 |

## Strongest Exploratory Couplings

| Density | Graph feature | Behavior feature | N | Spearman r | Spearman p | Pearson r |
| --- | --- | --- | --- | --- | --- | --- |
| 0.15 | characteristic_path_length_delta | rt_composite_exercise_advantage_z | 5 | -1.000 | 0.000 | -0.731 |
| 0.2 | characteristic_path_length_delta | rt_composite_exercise_advantage_z | 5 | -1.000 | 0.000 | -0.797 |
| 0.15 | characteristic_path_length_delta | stroop_acc_delta_pct_exercise_advantage | 5 | 0.975 | 0.005 | 0.884 |
| 0.2 | characteristic_path_length_delta | stroop_acc_delta_pct_exercise_advantage | 5 | 0.975 | 0.005 | 0.914 |
| 0.15 | global_efficiency_delta | pvt_rt_median_delta_ms_exercise_advantage | 5 | 0.900 | 0.037 | 0.748 |
| 0.15 | global_efficiency_delta | rt_composite_exercise_advantage_z | 5 | 0.900 | 0.037 | 0.743 |
| 0.15 | node_strength_mean_delta | pvt_rt_median_delta_ms_exercise_advantage | 5 | 0.900 | 0.037 | 0.742 |
| 0.15 | node_strength_mean_delta | rt_composite_exercise_advantage_z | 5 | 0.900 | 0.037 | 0.886 |
| 0.15 | characteristic_path_length_delta | pvt_rt_mean_delta_ms_exercise_advantage | 5 | -0.900 | 0.037 | -0.926 |
| 0.15 | characteristic_path_length_delta | stroop_rt_median_delta_ms_exercise_advantage | 5 | -0.900 | 0.037 | -0.653 |
| 0.15 | characteristic_path_length_delta | acc_composite_exercise_advantage_z | 5 | 0.900 | 0.037 | 0.919 |
| 0.2 | global_efficiency_delta | pvt_rt_median_delta_ms_exercise_advantage | 5 | 0.900 | 0.037 | 0.732 |
| 0.2 | global_efficiency_delta | rt_composite_exercise_advantage_z | 5 | 0.900 | 0.037 | 0.736 |
| 0.2 | node_strength_mean_delta | pvt_rt_median_delta_ms_exercise_advantage | 5 | 0.900 | 0.037 | 0.744 |
| 0.2 | node_strength_mean_delta | rt_composite_exercise_advantage_z | 5 | 0.900 | 0.037 | 0.873 |
| 0.2 | characteristic_path_length_delta | pvt_rt_mean_delta_ms_exercise_advantage | 5 | -0.900 | 0.037 | -0.940 |

## Interpretation Boundary

The paired sample is only `n=5`, so correlations are descriptive ranking signals, not inferential evidence. Treat large coefficients as hypotheses for the next data collection or sensitivity checks.