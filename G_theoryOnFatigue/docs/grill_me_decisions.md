# Grill-Me Decision Tree

## Decision 1: What is the first executable analysis?

Recommended answer: run the processed-data dynamic ROI trajectory analysis first.

Reason: it uses existing clean epoch features and does not require raw EEG
permission. It also tests the recovery-dynamics idea before investing in a
heavier connectivity pipeline.

## Decision 2: What is the first true graph-theory analysis?

Recommended answer: channel-level wPLI/debiased wPLI with ROI summaries.

Reason: 4 ROI nodes are too few for robust graph topology, and the current
midline ROI overlaps other ROIs. Channel-level graphs preserve topology; ROI
summaries keep the results interpretable.

## Decision 3: Which band should be primary?

Recommended answer: compute theta, alpha, and beta, then make alpha the primary
graph band if it is also the most sensitive in this dataset.

Reason: the reference paper selected alpha after PSD sensitivity testing. This
dataset already has strong theta/beta and beta recovery signals, so all three
bands should be retained initially.

## Decision 4: Should GNN be part of the current thesis result?

Recommended answer: no, not as a main analysis.

Reason: the current paired main EEG sample is small. Traditional graph metrics
with within-subject paired summaries are more defensible and easier to explain.

## Decision 5: What needs explicit user approval?

Recommended answer: any execution that reads raw `.eeg`, `.xls`, or `.xlsx`.

Reason: project rules require explicit approval. The guarded graph script is
prepared but should not be run until raw EEG access is approved.
