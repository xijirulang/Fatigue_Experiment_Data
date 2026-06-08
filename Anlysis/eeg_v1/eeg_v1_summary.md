# EEG V1 Skeleton Summary

## Fixed Decisions
- Key window: `R3_end_to_R4_start_intervention_window`
- Epoching: `30 s` non-overlapping, minimum `3` clean epochs
- Main filter: `1.0-40.0 Hz`; sensitivity filter: `0.5-40.0 Hz`
- ROIs: `central, frontal, midline, parieto_occipital`
- Features: relative theta/alpha/beta power, theta/alpha, theta/beta, ROI-level sample entropy

## Session Status Counts
- ready_main: 19
- ready_sensitivity: 2

## Candidate Sessions
- Subject_01gtz / rest: ready_main, coverage=100.00%, epochs=58, files=Untitled2.vhdr
- Subject_02zbh / rest: ready_main, coverage=93.63%, epochs=51, files=1.vhdr
- Subject_03ysn+ / exercise: ready_main, coverage=100.00%, epochs=60, files=s.vhdr
- Subject_03ysn+ / rest: ready_main, coverage=80.74%, epochs=48, files=2.vhdr
- Subject_04fy+ / exercise: ready_main, coverage=89.31%, epochs=53, files=s1.vhdr; s2.vhdr; s3.vhdr
- Subject_04fy+ / rest: ready_main, coverage=100.00%, epochs=60, files=1.vhdr
- Subject_05hjz / rest: ready_main, coverage=100.00%, epochs=54, files=1.vhdr
- Subject_06kzk / rest: ready_main, coverage=100.00%, epochs=60, files=1.vhdr
- Subject_07qkz+ / exercise: ready_main, coverage=83.49%, epochs=50, files=s.vhdr; s2.vhdr; s1.vhdr
- Subject_07qkz+ / rest: ready_main, coverage=100.00%, epochs=60, files=1.vhdr
- Subject_08lj++ / exercise: ready_sensitivity, coverage=77.71%, epochs=45, files=s1.vhdr; s2.vhdr; s3.vhdr
- Subject_08lj++ / rest: ready_sensitivity, coverage=78.38%, epochs=47, files=1.vhdr
- Subject_09hw / exercise: ready_main, coverage=93.00%, epochs=56, files=s1.vhdr; s2.vhdr
- Subject_10lyr / exercise: ready_main, coverage=94.10%, epochs=54, files=s.vhdr; s1.vhdr; s2.vhdr
- Subject_11gzc+ / exercise: ready_main, coverage=98.74%, epochs=59, files=s2.vhdr
- Subject_11gzc+ / rest: ready_main, coverage=100.00%, epochs=60, files=2.vhdr
- Subject_12wgl+ / exercise: ready_main, coverage=100.00%, epochs=60, files=s1.vhdr
- Subject_12wgl+ / rest: ready_main, coverage=100.00%, epochs=60, files=s.vhdr
- Subject_13xzh / exercise: ready_main, coverage=100.00%, epochs=60, files=s1.vhdr
- Subject_14yyw / exercise: ready_main, coverage=93.50%, epochs=55, files=s.vhdr; s1.vhdr
- Subject_15tsc / exercise: ready_main, coverage=97.69%, epochs=58, files=s1.vhdr; S2.vhdr

## Next Build Step
- Replace the `todo` feature extraction placeholders with actual FFT-based relative power and sample entropy computation.
- Add epoch-level artifact rejection so session inclusion is based on clean epochs rather than candidate epochs.
- Export a subject-condition level feature matrix after ROI aggregation.
- Sessions already eligible for the next step: 21