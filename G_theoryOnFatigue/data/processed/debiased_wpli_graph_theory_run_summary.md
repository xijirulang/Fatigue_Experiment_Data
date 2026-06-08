# debiased_wpli Graph Theory Run Summary

This run used raw BrainVision EEG only for the paired main-analysis subjects approved by the user.

- Subjects: Subject_03ysn+, Subject_04fy+, Subject_07qkz+, Subject_11gzc+, Subject_12wgl+
- Clean epochs read: 459
- Epoch graph metric rows: 1377
- ROI edge epoch rows: 4131
- Graph session rows: 30
- ROI session edge rows: 90

## Alpha Graph Metrics at Density 0.20

| Metric | N | Rest mean | Exercise mean | Exercise-rest | Higher | Lower |
| --- | --- | --- | --- | --- | --- | --- |
| characteristic_path_length | 5 | 4.57987 | 4.78179 | 0.20192 | 4 | 1 |
| clustering_coefficient | 5 | 0.21243 | 0.21247 | 0.00004 | 1 | 4 |
| degree_centrality_mean | 5 | 0.20000 | 0.20002 | 0.00002 | 5 | 0 |
| global_efficiency | 5 | 0.26125 | 0.24681 | -0.01444 | 1 | 4 |
| local_efficiency | 5 | 0.19181 | 0.17695 | -0.01486 | 2 | 3 |
| nodal_efficiency_mean | 5 | 0.26125 | 0.24681 | -0.01444 | 1 | 4 |
| node_strength_mean | 5 | 5.53480 | 5.16374 | -0.37107 | 1 | 4 |

## Most Consistent ROI Edge Deltas

| Band | ROI edge | N | Exercise-rest | Higher | Lower |
| --- | --- | --- | --- | --- | --- |
| alpha | frontal - parieto_occipital | 5 | -0.03005 | 1 | 4 |
| alpha | central - parieto_occipital | 5 | -0.02080 | 1 | 4 |
| alpha | frontal - central | 5 | -0.01481 | 1 | 4 |
| beta | frontal - parieto_occipital | 5 | -0.01168 | 1 | 4 |
| beta | central - parieto_occipital | 5 | -0.00767 | 2 | 3 |
| beta | frontal - central | 5 | -0.00689 | 2 | 3 |
| theta | frontal - parieto_occipital | 5 | -0.01342 | 0 | 5 |
| theta | central - parieto_occipital | 5 | 0.00281 | 3 | 2 |
| theta | frontal - central | 5 | -0.00076 | 3 | 2 |

## Interpretation Boundary

These are exploratory sensor-space graph metrics from a small paired sample. They should be reported as preliminary until sample size increases and sensitivity checks are complete.