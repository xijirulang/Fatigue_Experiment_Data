# wpli_subject_common Graph Theory Run Summary

This run used raw BrainVision EEG only for the paired main-analysis subjects approved by the user.

- Node scope: `subject_common`
- Subjects: Subject_03ysn+, Subject_04fy+, Subject_07qkz+, Subject_11gzc+, Subject_12wgl+
- Clean epochs read: 459
- Epoch graph metric rows: 1377
- ROI edge epoch rows: 4131
- Graph session rows: 30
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
| characteristic_path_length | 5 | 2.94745 | 3.01266 | 0.06521 | 4 | 1 |
| clustering_coefficient | 5 | 0.18588 | 0.18542 | -0.00045 | 2 | 3 |
| degree_centrality_mean | 5 | 0.19973 | 0.19973 | -0.00000 | 1 | 2 |
| global_efficiency | 5 | 0.35603 | 0.35028 | -0.00575 | 1 | 4 |
| local_efficiency | 5 | 0.21347 | 0.20354 | -0.00994 | 1 | 4 |
| nodal_efficiency_mean | 5 | 0.35603 | 0.35028 | -0.00575 | 1 | 4 |
| node_strength_mean | 5 | 4.76861 | 4.66349 | -0.10512 | 1 | 4 |

## Most Consistent ROI Edge Deltas

| Band | ROI edge | N | Exercise-rest | Higher | Lower |
| --- | --- | --- | --- | --- | --- |
| alpha | frontal - central | 5 | 0.01583 | 4 | 1 |
| alpha | frontal - parieto_occipital | 5 | -0.00593 | 3 | 2 |
| alpha | central - parieto_occipital | 5 | -0.00280 | 2 | 3 |
| beta | frontal - parieto_occipital | 5 | -0.00051 | 1 | 4 |
| beta | central - parieto_occipital | 5 | -0.00488 | 3 | 2 |
| beta | frontal - central | 5 | -0.00098 | 3 | 2 |
| theta | frontal - parieto_occipital | 5 | -0.01242 | 0 | 5 |
| theta | central - parieto_occipital | 5 | 0.00999 | 3 | 2 |
| theta | frontal - central | 5 | 0.00643 | 2 | 3 |

## Interpretation Boundary

These are exploratory sensor-space graph metrics from a small paired sample. They should be reported as preliminary until sample size increases and sensitivity checks are complete.