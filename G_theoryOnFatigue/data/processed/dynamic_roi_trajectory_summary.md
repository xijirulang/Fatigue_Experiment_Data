# Dynamic ROI Trajectory Summary

This analysis uses already-extracted clean epoch features only. It does not read raw EEG.

- Paired main-analysis subjects: Subject_03ysn+, Subject_04fy+, Subject_07qkz+, Subject_11gzc+, Subject_12wgl+
- Session-level trajectory rows: 456
- Interpretation boundary: this is a dynamic ROI feature analysis, not functional connectivity.

## Most Consistent Exercise-Rest Trajectory Deltas

| ROI | Feature | Trajectory metric | N | Exercise-rest mean | Higher | Lower |
| --- | --- | --- | --- | --- | --- | --- |
| parieto_occipital | theta_over_beta | feature_mean | 5 | -0.6761 | 0 | 5 |
| central | theta_over_beta | second_minus_first | 5 | -0.6439 | 0 | 5 |
| frontal | theta_over_beta | feature_mean | 5 | -0.6295 | 0 | 5 |
| frontal | theta_over_beta | feature_std | 5 | -0.5673 | 0 | 5 |
| central | alpha | second_minus_first | 5 | 0.1141 | 5 | 0 |
| frontal | alpha | second_minus_first | 5 | 0.1079 | 5 | 0 |
| parieto_occipital | sample_entropy | feature_mean | 5 | 0.0472 | 5 | 0 |
| parieto_occipital | beta | feature_mean | 5 | 0.0375 | 5 | 0 |
| central | alpha | slope_per_min | 5 | 0.0074 | 5 | 0 |
| frontal | alpha | slope_per_min | 5 | 0.0065 | 5 | 0 |
| parieto_occipital | beta | slope_per_min | 5 | -0.0017 | 0 | 5 |
| midline | theta_over_beta | feature_mean | 5 | -0.3209 | 1 | 4 |
| midline | theta_over_beta | feature_std | 5 | -0.1798 | 1 | 4 |
| central | theta_over_beta | slope_per_min | 5 | -0.0580 | 1 | 4 |
| parieto_occipital | beta | second_minus_first | 5 | -0.0367 | 1 | 4 |
| central | sample_entropy | second_minus_first | 5 | 0.0339 | 4 | 1 |

## Exploratory Behavior Coupling

Behavior coupling uses paired exercise-rest recovery differences. For RT metrics, positive behavior values mean exercise reduced RT more than rest.

| ROI | Feature | EEG metric | Behavior metric | N | Spearman r | Pearson r |
| --- | --- | --- | --- | --- | --- | --- |
| midline | alpha | feature_std | nback_rt_median_delta_ms | 5 | 1.0000 | 0.9958 |
| parieto_occipital | alpha | feature_mean | nback_rt_median_delta_ms | 5 | 1.0000 | 0.9833 |
| parieto_occipital | sample_entropy | feature_std | pvt_acc_delta_pct | 5 | -0.9747 | -0.8189 |
| parieto_occipital | theta_over_beta | feature_mean | pvt_acc_delta_pct | 5 | -0.9747 | -0.9335 |
| central | alpha | feature_mean | nback_rt_mean_delta_ms | 5 | 0.9000 | 0.9542 |
| central | alpha | feature_std | pvt_rt_median_delta_ms | 5 | 0.9000 | 0.8980 |
| frontal | alpha | feature_mean | nback_rt_median_delta_ms | 5 | 0.9000 | 0.9738 |
| frontal | alpha | feature_std | nback_rt_mean_delta_ms | 5 | 0.9000 | 0.8698 |
| frontal | beta | feature_mean | stroop_rt_mean_delta_ms | 5 | 0.9000 | 0.7331 |
| midline | alpha | feature_mean | nback_rt_median_delta_ms | 5 | 0.9000 | 0.9884 |
| midline | alpha | feature_std | nback_rt_mean_delta_ms | 5 | 0.9000 | 0.9762 |
| midline | beta | second_minus_first | pvt_rt_median_delta_ms | 5 | -0.9000 | -0.8653 |

## Recommended Reading

Use these results as a bridge toward the Lou et al. style graph analysis. The next formal step is raw-EEG wPLI extraction after explicit permission.