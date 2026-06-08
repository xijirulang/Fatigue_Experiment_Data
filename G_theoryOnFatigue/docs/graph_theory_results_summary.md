# Graph Theory Results Summary

## Raw EEG Access Scope

User approval was given to read raw BrainVision `.eeg` files for the 5 paired
main-analysis subjects only:

- `Subject_03ysn+`
- `Subject_04fy+`
- `Subject_07qkz+`
- `Subject_11gzc+`
- `Subject_12wgl+`

No `.xls` or `.xlsx` files were read.

## Runs

Two sensor-space functional connectivity runs were completed:

1. `debiased_wpli`
2. `wpli`

Both used:

- `459` clean 30 s EEG epochs.
- `theta`, `alpha`, and `beta` bands.
- Channel-level graphs.
- Proportional density threshold `0.20`.
- Non-overlapping ROI edge summaries for `frontal`, `central`, and
  `parieto_occipital`.

## Output Files

Core `debiased_wpli` outputs:

- `data/processed/debiased_wpli_graph_epoch_metrics.csv`
- `data/processed/debiased_wpli_graph_session_metrics.csv`
- `data/processed/debiased_wpli_graph_paired_subject_deltas.csv`
- `data/processed/debiased_wpli_graph_paired_group_summary.csv`
- `data/processed/debiased_wpli_roi_epoch_edges.csv`
- `data/processed/debiased_wpli_roi_session_edges.csv`
- `data/processed/debiased_wpli_roi_paired_subject_deltas.csv`
- `data/processed/debiased_wpli_roi_paired_group_summary.csv`
- `data/processed/debiased_wpli_graph_theory_run_summary.md`

Core `wpli` outputs follow the same naming pattern with the `wpli_` prefix.

Fixed-node sensitivity outputs use the `*_subject_common_*` prefix, for example:

- `data/processed/debiased_wpli_subject_common_graph_theory_run_summary.md`
- `data/processed/wpli_subject_common_graph_theory_run_summary.md`
- `data/processed/node_scope_sensitivity_summary.md`
- `data/processed/density_sweep_sensitivity_summary.md`
- `data/processed/density_sweep_alpha_graph_summary.csv`
- `data/processed/graph_behavior_coupling_summary.md`
- `data/processed/graph_behavior_correlations.csv`
- `data/processed/graph_behavior_subject_table.csv`
- `data/processed/node_scope_sensitivity_graph_comparison.csv`
- `data/processed/node_scope_sensitivity_roi_comparison.csv`

## Main Directional Findings

The strongest common pattern across `debiased_wpli` and ordinary `wpli` is:

- In `alpha`, exercise shows lower global efficiency than rest in `4/5`
  subjects.
- In `alpha`, exercise shows lower local efficiency than rest in `3/5` to `4/5`
  subjects depending on method.
- In `alpha`, frontal-parieto-occipital and central-parieto-occipital ROI edge
  connectivity are lower in exercise than rest in `4/5` subjects.
- In `theta`, frontal-parieto-occipital ROI edge connectivity is lower in
  exercise than rest in `5/5` subjects.
- In `theta`, local efficiency and clustering tend to be higher in exercise,
  suggesting band-specific topology changes rather than one uniform integration
  direction.

These findings do not simply say "exercise increases network integration".
They suggest that exercise recovery may involve reduced alpha-band long-range
lagged coupling together with different theta-band local organization.

## Method Notes

- wPLI is computed from the imaginary part of the analytic-signal cross-product.
- Density thresholding uses exact top-k edge selection and records actual
  density.
- Degree centrality mean is almost fixed by density and should not be emphasized.
- Node count varies by epoch because bad channels are dropped per epoch. This is
  acceptable for a first exploratory run but should be addressed by a fixed-node
  sensitivity analysis before strong claims.

## Fixed-Node Sensitivity

The fixed-node sensitivity analysis has now been completed. For each paired
subject, the sensitivity run used the common exercise/rest channel list and
removed any channel marked bad in any clean epoch for that subject.

Fixed node counts:

- `Subject_03ysn+`: `35`
- `Subject_04fy+`: `32`
- `Subject_07qkz+`: `34`
- `Subject_11gzc+`: `39`
- `Subject_12wgl+`: `37`

Main comparison:

- Alpha global efficiency remains lower after exercise than rest in both
  variable-node and fixed-node runs.
- Alpha local efficiency, node strength, and characteristic path length also keep
  the same direction after fixing nodes.
- Alpha ROI edge deltas become much smaller under the conservative fixed-node
  rule, so individual ROI-edge claims should be cautious.
- The graph-level alpha result is more robust than the ROI-edge result.

## Density Sweep Sensitivity

The fixed-node `debiased_wPLI` run was repeated across proportional graph
densities `0.15`, `0.20`, `0.25`, and `0.30`.

Stable alpha graph-level directions across all four densities:

- `global_efficiency`: exercise lower than rest.
- `local_efficiency`: exercise lower than rest.
- `node_strength_mean`: exercise lower than rest.
- `characteristic_path_length`: exercise higher than rest.
- `nodal_efficiency_mean`: exercise lower than rest.

Unstable:

- `clustering_coefficient` changes sign across densities and should not be used
  as a key result.

This makes the alpha graph-level interpretation stronger than before: the result
is not only stable under the fixed-node rule, but also stable across the tested
threshold range.

## Behavior Coupling

The fixed-node `debiased_wPLI` alpha graph deltas were coupled with behavioral
recovery advantages from `R3 -> R4`.

Behavior coding:

- RT advantage = rest RT delta minus exercise RT delta, so positive means
  exercise reduced RT more than rest.
- Accuracy advantage = exercise accuracy delta minus rest accuracy delta, so
  positive means exercise improved accuracy more than rest.

At the primary density `0.20`, the composite alpha graph shift score shows:

- negative association with RT recovery advantage, especially PVT median RT and
  RT composite;
- positive association with Stroop accuracy recovery advantage;
- weak or inconsistent coupling with `1-back` accuracy and PVT accuracy.

Interpretation:

- The graph shift should not be written as a uniformly "better recovery" marker.
- A more defensible interpretation is that alpha graph reorganization may reflect
  a compensatory or strategy-shift process that relates differently to speed and
  accuracy outcomes.
- Because `n=5` and many correlations were screened, this is hypothesis
  generation rather than inferential evidence.

## Interpretation Boundary

These results are exploratory. They are suitable for deciding whether the graph
direction is worth developing, but not yet for strong thesis claims without:

- channel-coverage sensitivity checks,
- possible ordinary wPLI/debiased wPLI comparison in figures,
- a larger paired sample for graph-behavior coupling.
