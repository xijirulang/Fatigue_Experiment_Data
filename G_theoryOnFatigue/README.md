# Graph Theory on Fatigue EEG

This folder is the project workspace for the graph-theory fatigue EEG direction.
It is intentionally separate from the existing `Analysis/eeg_v1` outputs while
reusing their reviewed session plans, epoch plans, artifact labels, and ROI
feature tables.

## Scope

The project has two layers:

1. `dynamic ROI trajectory` analysis using already-extracted epoch features.
   This can run without reading raw `.eeg`, `.xls`, or `.xlsx` files.
2. `wPLI + graph theory` analysis following Lou et al. (2025). This requires
   explicit permission to read raw BrainVision `.eeg` data before execution.

## Current Reference

The key local literature note is:

- `G_theoryOnFatigue/参考文献.md`

Main idea adapted from the paper:

- Compare theta, alpha, and beta activity.
- Build functional connectivity using wPLI, especially in alpha if it is the
  most sensitive band.
- Compute graph metrics such as global efficiency, local efficiency,
  clustering, path length, nodal efficiency, and degree centrality.
- Analyze within-subject changes and relate graph changes to behavioral
  recovery.

## Files

- `configs/graph_theory_v1_config.toml` - project configuration.
- `scripts/build_dynamic_roi_trajectories.py` - safe processed-data analysis.
- `scripts/build_connectivity_manifests.py` - safe clean-epoch/session manifests.
- `scripts/extract_wpli_graph_metrics.py` - guarded raw-EEG graph pipeline.
- `docs/method_blueprint.md` - adapted method design.
- `docs/grill_me_decisions.md` - decision tree and recommended choices.

## Outputs

Safe processed-data outputs are written to:

- `data/processed/dynamic_roi_trajectory_features.csv`
- `data/processed/dynamic_roi_paired_deltas.csv`
- `data/processed/dynamic_roi_paired_group_summary.csv`
- `data/processed/dynamic_roi_behavior_coupling.csv`
- `data/processed/dynamic_roi_trajectory_summary.md`
- `data/processed/graph_theory_session_manifest.csv`
- `data/processed/graph_theory_clean_epoch_manifest.csv`
- `data/processed/graph_theory_connectivity_todo.csv`
- `data/processed/graph_theory_manifest_summary.md`

Raw EEG derived outputs, after permission, should also stay under
`G_theoryOnFatigue/data/processed/`.

