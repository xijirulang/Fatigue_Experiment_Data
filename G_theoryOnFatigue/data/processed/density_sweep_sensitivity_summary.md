# Density Sweep Sensitivity Summary

Run: fixed-node `debiased_wPLI` on the 5 paired main-analysis subjects.

Densities tested: `0.15`, `0.20`, `0.25`, `0.30`.

## Alpha Graph Metrics

| Metric | Density 0.15 | Density 0.20 | Density 0.25 | Density 0.30 | Direction stable? |
| --- | --- | --- | --- | --- | --- |
| characteristic_path_length | 0.17931 | 0.15950 | 0.12784 | 0.11920 | True |
| clustering_coefficient | 0.00127 | -0.00047 | 0.00046 | -0.00226 | False |
| global_efficiency | -0.00951 | -0.01103 | -0.01331 | -0.01539 | True |
| local_efficiency | -0.00504 | -0.01172 | -0.01208 | -0.01336 | True |
| nodal_efficiency_mean | -0.00951 | -0.01103 | -0.01331 | -0.01539 | True |
| node_strength_mean | -0.12181 | -0.15796 | -0.19244 | -0.22347 | True |

## Interpretation

- Alpha global efficiency is lower after exercise than rest at all tested densities.
- Alpha local efficiency is lower after exercise than rest at all tested densities.
- Alpha node strength is lower after exercise than rest at all tested densities.
- Alpha characteristic path length is higher after exercise than rest at all tested densities.
- Alpha clustering coefficient is not stable across densities and should not be emphasized.

This supports the fixed-node alpha graph-level result as threshold-robust within the tested density range.