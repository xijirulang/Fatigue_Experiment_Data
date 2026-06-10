# Current Status

## Workspace Status

`D:\27004\Fatigue_Experiment_Data` is not currently a git repository, so a
formal `git worktree` could not be created. This folder is therefore organized
as an analysis workspace for the graph-theory direction:

- `G_theoryOnFatigue/configs`
- `G_theoryOnFatigue/scripts`
- `G_theoryOnFatigue/data/processed`
- `G_theoryOnFatigue/data/preprocessed`
- `G_theoryOnFatigue/docs`

## Completed Without Raw EEG Access

The following scripts were run using processed CSV/TOML inputs only:

- `scripts/build_dynamic_roi_trajectories.py`
- `scripts/build_connectivity_manifests.py`

They did not read raw `.eeg`, `.xls`, or `.xlsx` files.

## Generated Outputs

- `data/processed/dynamic_roi_trajectory_features.csv`
- `data/processed/dynamic_roi_paired_deltas.csv`
- `data/processed/dynamic_roi_paired_group_summary.csv`
- `data/processed/dynamic_roi_behavior_coupling.csv`
- `data/processed/dynamic_roi_trajectory_summary.md`
- `data/processed/graph_theory_session_manifest.csv`
- `data/processed/graph_theory_clean_epoch_manifest.csv`
- `data/processed/graph_theory_connectivity_todo.csv`
- `data/processed/graph_theory_manifest_summary.md`

## Dynamic ROI Results

- Paired main-analysis subjects:
  `Subject_03ysn+`, `Subject_04fy+`, `Subject_07qkz+`,
  `Subject_11gzc+`, `Subject_12wgl+`
- Session-level trajectory rows: `456`

Most stable processed-feature directions:

- `parieto_occipital theta_over_beta` mean: exercise lower than rest in `5/5`.
- `frontal theta_over_beta` mean: exercise lower than rest in `5/5`.
- `parieto_occipital beta` mean: exercise higher than rest in `5/5`.
- `parieto_occipital sample_entropy` mean: exercise higher than rest in `5/5`.
- `frontal/central alpha` slope and second-half change show exercise-higher
  directions in `5/5`, which is worth checking after formal connectivity is run.

These are dynamic ROI feature results, not functional connectivity results.

## Connectivity Queue

- Selected sessions: `19`
- Clean epochs queued for connectivity: `863`
- Band-method todo rows: `57`

The guarded graph script is:

- `scripts/extract_wpli_graph_metrics.py`

It refuses to run unless called with `--confirm-raw-eeg-access`, because the
next step requires reading raw BrainVision `.eeg` files.

## Next Decision

The next real graph-theory step is to run `debiased_wPLI/wPLI` extraction on
the clean 30 s EEG epochs, then calculate channel-level graph metrics and ROI
edge summaries.

This requires explicit user approval to read raw `.eeg` data.

## 2026-06-01 Raw EEG Graph Run

User approval was given after the first status note. The raw EEG graph run was
then limited to the `5` paired main-analysis subjects only:

- `Subject_03ysn+`
- `Subject_04fy+`
- `Subject_07qkz+`
- `Subject_11gzc+`
- `Subject_12wgl+`

Completed:

- `debiased_wpli`, `459` clean epochs, density `0.20`
- `wpli`, `459` clean epochs, density `0.20`

Main new summary:

- `docs/graph_theory_results_summary.md`

Core outputs:

- `data/processed/debiased_wpli_graph_theory_run_summary.md`
- `data/processed/wpli_graph_theory_run_summary.md`
- `data/processed/debiased_wpli_graph_paired_group_summary.csv`
- `data/processed/wpli_graph_paired_group_summary.csv`
- `data/processed/debiased_wpli_roi_paired_group_summary.csv`
- `data/processed/wpli_roi_paired_group_summary.csv`

Early direction:

- Alpha-band graph metrics and ROI edges tend to be lower after exercise than
  rest.
- Theta-band local organization shows a different direction, with local
  efficiency/clustering tending higher after exercise.
- This should be treated as exploratory and checked with threshold and fixed-node
  sensitivity analyses.

## 2026-06-01 Fixed-Node Sensitivity

Completed after user approval:

- `debiased_wpli_subject_common`, `459` clean epochs, density `0.20`
- `wpli_subject_common`, `459` clean epochs, density `0.20`

Fixed node counts by subject:

- `Subject_03ysn+`: `35`
- `Subject_04fy+`: `32`
- `Subject_07qkz+`: `34`
- `Subject_11gzc+`: `39`
- `Subject_12wgl+`: `37`

Main comparison file:

- `data/processed/node_scope_sensitivity_summary.md`

Interpretation update:

- Alpha global efficiency, local efficiency, node strength, and characteristic
  path length keep the same exercise-rest direction after fixing nodes.
- ROI edge effects are attenuated in the fixed-node run, so graph-level alpha
  topology is currently more robust than individual ROI-edge claims.

## 2026-06-01 Density Sweep Sensitivity

Completed after user approval:

- fixed-node `debiased_wPLI`
- densities: `0.15`, `0.20`, `0.25`, `0.30`
- clean epochs: `459`
- graph epoch rows: `5508`
- graph session rows: `120`

Main files:

- `data/processed/density_sweep_sensitivity_summary.md`
- `data/processed/density_sweep_alpha_graph_summary.csv`

Interpretation update:

- Alpha global efficiency is lower after exercise than rest at all tested
  densities.
- Alpha local efficiency is lower after exercise than rest at all tested
  densities.
- Alpha node strength is lower after exercise than rest at all tested densities.
- Alpha characteristic path length is higher after exercise than rest at all
  tested densities.
- Alpha clustering coefficient is density-sensitive and should not be emphasized.

## 2026-06-01 Graph-Behavior Coupling

Completed using processed behavior recovery CSV and fixed-node `debiased_wPLI`
graph deltas. No raw `.xls` or `.xlsx` files were read.

Main files:

- `data/processed/graph_behavior_coupling_summary.md`
- `data/processed/graph_behavior_correlations.csv`
- `data/processed/graph_behavior_subject_table.csv`

Primary density `0.20` pattern:

- Alpha graph shift score is negatively associated with RT recovery advantage
  markers in this small sample.
- Alpha graph shift score is positively associated with Stroop accuracy recovery
  advantage.
- The coupling pattern is task-dependent and should be treated as exploratory.

Interpretation update:

- Do not write the alpha graph shift as simply "better".
- Safer wording: alpha-band graph reorganization during exercise recovery may
  index a compensatory or strategy-shift process that relates differently to
  speed and accuracy recovery.

## 2026-06-01 Paper-Ready Figures

Generated from processed CSV outputs only.

Figure directories:

- `G_theoryOnFatigue/figures`
- `Analysis/03_graph_paper/figures`

Figures:

- `graph_density_sweep_alpha`
- `graph_node_scope_alpha`
- `graph_behavior_coupling_scatter`
- `graph_subject_pattern_heatmap`

Each figure was saved as `.png`, `.svg`, and `.pdf`.

Supporting files:

- `figure_manifest.md`
- `figure_captions_zh.md`

Script:

- `G_theoryOnFatigue/scripts/make_graph_theory_figures.py`


