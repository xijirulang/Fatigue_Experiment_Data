# Node-Scope Sensitivity Summary

This compares the first variable-node graph run with the subject-common fixed-node sensitivity run.

## Fixed-Node Rule

For each paired subject, the fixed-node run used the common channel list across exercise/rest and removed every channel that was marked bad in any clean epoch for that subject.

## Alpha Graph Metric Comparison

| Method | Metric | Variable delta | Fixed delta | Same direction | Variable H/L | Fixed H/L |
| --- | --- | --- | --- | --- | --- | --- |
| debiased_wpli | characteristic_path_length | 0.20192 | 0.15950 | True | 4/1 | 4/1 |
| debiased_wpli | clustering_coefficient | 0.00004 | -0.00047 | False | 1/4 | 2/3 |
| debiased_wpli | global_efficiency | -0.01444 | -0.01103 | True | 1/4 | 1/4 |
| debiased_wpli | local_efficiency | -0.01486 | -0.01172 | True | 2/3 | 1/4 |
| debiased_wpli | node_strength_mean | -0.37107 | -0.15796 | True | 1/4 | 1/4 |
| wpli | characteristic_path_length | 0.06622 | 0.06521 | True | 4/1 | 4/1 |
| wpli | clustering_coefficient | 0.00021 | -0.00045 | False | 1/4 | 2/3 |
| wpli | global_efficiency | -0.00774 | -0.00575 | True | 1/4 | 1/4 |
| wpli | local_efficiency | -0.01001 | -0.00994 | True | 1/4 | 1/4 |
| wpli | node_strength_mean | -0.22658 | -0.10512 | True | 2/3 | 1/4 |

## Key ROI Edge Comparison

| Method | Band | ROI edge | Variable delta | Fixed delta | Same direction | Variable H/L | Fixed H/L |
| --- | --- | --- | --- | --- | --- | --- | --- |
| debiased_wpli | alpha | central - parieto_occipital | -0.02080 | -0.00373 | True | 1/4 | 2/3 |
| debiased_wpli | alpha | frontal - central | -0.01481 | 0.00950 | False | 1/4 | 3/2 |
| debiased_wpli | alpha | frontal - parieto_occipital | -0.03005 | -0.00732 | True | 1/4 | 2/3 |
| debiased_wpli | theta | central - parieto_occipital | 0.00281 | 0.00542 | True | 3/2 | 4/1 |
| debiased_wpli | theta | frontal - parieto_occipital | -0.01342 | -0.00666 | True | 0/5 | 2/3 |
| wpli | alpha | central - parieto_occipital | -0.02484 | -0.00280 | True | 1/4 | 2/3 |
| wpli | alpha | frontal - central | -0.02147 | 0.01583 | False | 2/3 | 4/1 |
| wpli | alpha | frontal - parieto_occipital | -0.02623 | -0.00593 | True | 1/4 | 3/2 |
| wpli | theta | central - parieto_occipital | 0.00499 | 0.00999 | True | 3/2 | 3/2 |
| wpli | theta | frontal - parieto_occipital | -0.02276 | -0.01242 | True | 0/5 | 0/5 |

## Interpretation

- Alpha global efficiency, local efficiency, node strength, and characteristic path length keep the same direction after fixing the node set.
- Alpha ROI edge deltas weaken under the conservative fixed-node rule, so ROI-edge claims should be made cautiously.
- Theta frontal-parieto-occipital connectivity remains lower after exercise in ordinary wPLI, but is less stable in debiased wPLI fixed-node output.
- The graph-level alpha result is more robust than the individual ROI-edge result.