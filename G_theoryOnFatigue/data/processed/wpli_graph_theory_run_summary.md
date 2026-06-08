# wpli Graph Theory Run Summary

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
| characteristic_path_length | 5 | 3.01695 | 3.08317 | 0.06622 | 4 | 1 |
| clustering_coefficient | 5 | 0.21244 | 0.21265 | 0.00021 | 1 | 4 |
| degree_centrality_mean | 5 | 0.20000 | 0.20002 | 0.00002 | 5 | 0 |
| global_efficiency | 5 | 0.36438 | 0.35664 | -0.00774 | 1 | 4 |
| local_efficiency | 5 | 0.26353 | 0.25352 | -0.01001 | 1 | 4 |
| nodal_efficiency_mean | 5 | 0.36438 | 0.35664 | -0.00774 | 1 | 4 |
| node_strength_mean | 5 | 7.85313 | 7.62655 | -0.22658 | 2 | 3 |

## Most Consistent ROI Edge Deltas

| Band | ROI edge | N | Exercise-rest | Higher | Lower |
| --- | --- | --- | --- | --- | --- |
| alpha | frontal - parieto_occipital | 5 | -0.02623 | 1 | 4 |
| alpha | central - parieto_occipital | 5 | -0.02484 | 1 | 4 |
| alpha | frontal - central | 5 | -0.02147 | 2 | 3 |
| beta | frontal - parieto_occipital | 5 | -0.01045 | 1 | 4 |
| beta | central - parieto_occipital | 5 | -0.01093 | 2 | 3 |
| beta | frontal - central | 5 | -0.00582 | 2 | 3 |
| theta | frontal - parieto_occipital | 5 | -0.02276 | 0 | 5 |
| theta | central - parieto_occipital | 5 | 0.00499 | 3 | 2 |
| theta | frontal - central | 5 | -0.00464 | 2 | 3 |

## Interpretation Boundary

These are exploratory sensor-space graph metrics from a small paired sample. They should be reported as preliminary until sample size increases and sensitivity checks are complete.