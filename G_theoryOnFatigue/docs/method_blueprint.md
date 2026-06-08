# Method Blueprint

## Target Question

Do exercise and rest produce different recovery patterns after cognitive fatigue,
and can graph-theory EEG features explain those differences beyond the existing
ROI power and entropy results?

## Literature Anchor

The local reference note summarizes Lou et al. (2025), which uses:

- PSD comparison across theta, alpha, and beta.
- wPLI connectivity matrices in the most fatigue-sensitive band.
- Global graph metrics: global efficiency, local efficiency, clustering
  coefficient, characteristic path length, and small-worldness.
- Local graph metrics: nodal efficiency and degree centrality.
- Paired statistics and correlation between graph changes and fatigue/recovery
  measures.

## Adaptation to This Dataset

The current experiment is not a pre-fatigue vs post-fatigue design. The most
defensible primary contrast is:

- Same subject, post-fatigue recovery window.
- `exercise - rest` paired contrast.
- Window: `R3_end_to_R4_start_intervention_window`.
- Epoch: 30 seconds, no overlap.
- Main inclusion: `ready_main`.

## Layer 1: Safe Dynamic ROI Trajectory

This layer uses already-extracted epoch-level features:

- theta, alpha, beta relative power.
- theta/alpha and theta/beta.
- sample entropy.

It computes within-window trajectory summaries:

- mean, SD, CV, range.
- slope per minute.
- first-half vs second-half change.

This is not functional connectivity. It is a network-inspired dynamic recovery
analysis that can be run without reading raw EEG.

## Layer 2: wPLI Graph Theory

This layer requires explicit raw `.eeg` access permission.

Planned pipeline:

1. Reuse the existing `eeg_v1_epoch_plan.csv` as the clock.
2. Reuse the clean epoch whitelist from `eeg_v1_epoch_features.csv`.
3. Read each clean 30 s BrainVision epoch.
4. Apply the same average reference and filtering logic as EEG V1.
5. Compute wPLI and debiased wPLI in theta, alpha, and beta.
6. Compute channel-level graph metrics after proportional thresholding.
7. Summarize ROI-level edges with median channel-pair connectivity.
8. Compare `exercise - rest` within paired subjects.

## Reporting Rules

- Before Layer 2 is run, only say "network-inspired" or "dynamic ROI feature
  trajectory".
- After Layer 2 is run, it is valid to discuss functional connectivity and graph
  topology.
- Avoid claiming source localization; all results are sensor-space EEG.
- Treat all current graph results as exploratory until the paired sample grows.
