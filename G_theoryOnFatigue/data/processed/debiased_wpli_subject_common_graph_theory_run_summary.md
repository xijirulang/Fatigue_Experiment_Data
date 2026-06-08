# debiased_wpli_subject_common Graph Theory Run Summary

This run used raw BrainVision EEG only for the paired main-analysis subjects approved by the user.

- Node scope: `subject_common`
- Subjects: Subject_03ysn+, Subject_04fy+, Subject_07qkz+, Subject_11gzc+, Subject_12wgl+
- Clean epochs read: 459
- Epoch graph metric rows: 5508
- ROI edge epoch rows: 4131
- Graph session rows: 120
- ROI session edge rows: 90

## Fixed Channel Sets

| Subject | Fixed nodes | Dropped channels |
| --- | --- | --- |
| Subject_03ysn+ | 35 | 28 |
| Subject_04fy+ | 32 | 31 |
| Subject_07qkz+ | 34 | 29 |
| Subject_11gzc+ | 39 | 24 |
| Subject_12wgl+ | 37 | 26 |

## Alpha Graph Metrics at Density 0.20

| Metric | N | Rest mean | Exercise mean | Exercise-rest | Higher | Lower |
| --- | --- | --- | --- | --- | --- | --- |
| characteristic_path_length | 5 | 4.33187 | 4.49137 | 0.15950 | 4 | 1 |
| clustering_coefficient | 5 | 0.18586 | 0.18539 | -0.00047 | 2 | 3 |
| degree_centrality_mean | 5 | 0.19973 | 0.19973 | -0.00000 | 1 | 2 |
| global_efficiency | 5 | 0.26061 | 0.24957 | -0.01103 | 1 | 4 |
| local_efficiency | 5 | 0.15936 | 0.14764 | -0.01172 | 1 | 4 |
| nodal_efficiency_mean | 5 | 0.26061 | 0.24957 | -0.01103 | 1 | 4 |
| node_strength_mean | 5 | 3.43325 | 3.27530 | -0.15796 | 1 | 4 |

## Most Consistent ROI Edge Deltas

| Band | ROI edge | N | Exercise-rest | Higher | Lower |
| --- | --- | --- | --- | --- | --- |
| alpha | frontal - central | 5 | 0.00950 | 3 | 2 |
| alpha | frontal - parieto_occipital | 5 | -0.00732 | 2 | 3 |
| alpha | central - parieto_occipital | 5 | -0.00373 | 2 | 3 |
| beta | central - parieto_occipital | 5 | -0.00322 | 2 | 3 |
| beta | frontal - central | 5 | -0.00316 | 3 | 2 |
| beta | frontal - parieto_occipital | 5 | 0.00048 | 2 | 3 |
| theta | central - parieto_occipital | 5 | 0.00542 | 4 | 1 |
| theta | frontal - parieto_occipital | 5 | -0.00666 | 2 | 3 |
| theta | frontal - central | 5 | 0.00323 | 3 | 2 |

## Interpretation Boundary

These are exploratory sensor-space graph metrics from a small paired sample. They should be reported as preliminary until sample size increases and sensitivity checks are complete.