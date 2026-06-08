# EEG V1 Paired Summary

## Scope

- Source: `eeg_v1_session_features.csv`
- Filter profile: `main (1-40 Hz)`
- Condition pairing rule: same subject has both `rest` and `exercise` session features
- Paired subjects (5): Subject_03ysn+, Subject_04fy+, Subject_07qkz+, Subject_11gzc+, Subject_12wgl+
- This is a descriptive pilot summary only; no inferential statistics are applied here.

## Group Direction

| ROI | Feature | N | Rest mean | Exercise mean | Exercise-Rest | Higher in exercise | Lower in exercise |
| --- | --- | --- | --- | --- | --- | --- | --- |
| central | alpha | 5 | 0.161479 | 0.136228 | -0.025251 | 3 | 2 |
| central | beta | 5 | 0.105959 | 0.097740 | -0.008220 | 2 | 3 |
| central | theta | 5 | 0.159900 | 0.150096 | -0.009805 | 2 | 3 |
| central | theta_over_alpha | 5 | 1.351545 | 1.413802 | 0.062257 | 3 | 2 |
| central | theta_over_beta | 5 | 1.842472 | 1.778688 | -0.063784 | 3 | 2 |
| frontal | alpha | 5 | 0.157396 | 0.151885 | -0.005511 | 3 | 2 |
| frontal | beta | 5 | 0.106515 | 0.115777 | 0.009261 | 3 | 2 |
| frontal | theta | 5 | 0.151680 | 0.143236 | -0.008444 | 2 | 3 |
| frontal | theta_over_alpha | 5 | 1.485723 | 1.318440 | -0.167282 | 2 | 3 |
| frontal | theta_over_beta | 5 | 2.020653 | 1.391147 | -0.629505 | 0 | 5 |
| midline | alpha | 5 | 0.161129 | 0.150282 | -0.010847 | 2 | 3 |
| midline | beta | 5 | 0.111485 | 0.125444 | 0.013959 | 3 | 2 |
| midline | theta | 5 | 0.144372 | 0.128650 | -0.015722 | 1 | 4 |
| midline | theta_over_alpha | 5 | 1.225970 | 1.151422 | -0.074548 | 2 | 3 |
| midline | theta_over_beta | 5 | 1.513108 | 1.192218 | -0.320890 | 1 | 4 |
| parieto_occipital | alpha | 5 | 0.176410 | 0.172939 | -0.003471 | 4 | 1 |
| parieto_occipital | beta | 5 | 0.086219 | 0.123696 | 0.037476 | 5 | 0 |
| parieto_occipital | theta | 5 | 0.121951 | 0.112935 | -0.009017 | 1 | 4 |
| parieto_occipital | theta_over_alpha | 5 | 1.174262 | 0.947292 | -0.226970 | 1 | 4 |
| parieto_occipital | theta_over_beta | 5 | 1.793546 | 1.117491 | -0.676055 | 0 | 5 |

## Notes

- Positive `Exercise-Rest` means the feature is higher in exercise.
- Negative `Exercise-Rest` means the feature is lower in exercise.
- Unpaired sessions are excluded from this summary.