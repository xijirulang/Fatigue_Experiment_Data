# Behavior Trend Summary

## Dataset Audit
- Session files analyzed: 84
- Rest condition subjects: 10 (Subject_01gtz, Subject_02zbh, Subject_03ysn+, Subject_04fy+, Subject_05hjz, Subject_06kzk, Subject_07qkz+, Subject_08lj++, Subject_11gzc+, Subject_12wgl+)
- Exercise condition subjects: 11 (Subject_03ysn+, Subject_04fy+, Subject_07qkz+, Subject_08lj++, Subject_09hw, Subject_10lyr, Subject_11gzc+, Subject_12wgl+, Subject_13xzh, Subject_14yyw, Subject_15tsc)
- Paired subjects with both conditions: 6 (Subject_03ysn+, Subject_04fy+, Subject_07qkz+, Subject_08lj++, Subject_11gzc+, Subject_12wgl+)
- Files with inferred round labels: 4
  - Subject_01gtz rest experiment_data_2026-05-19T01-02-05-366Z.jsonl -> round 1
  - Subject_01gtz rest experiment_data_2026-05-19T01-58-23-370Z.jsonl -> round 2
  - Subject_01gtz rest experiment_data_2026-05-19T02-56-41-562Z.jsonl -> round 3
  - Subject_01gtz rest experiment_data_2026-05-19T03-31-43-681Z.jsonl -> round 4
- Files with repeated 1-back blocks: 1
  - Subject_04fy+ rest FY_20260521_093130_R1.jsonl -> blocks 2

## Stage-Wise Median RT Trends

### Rest
| Round | Stage | n | SP fatigue | PVT median RT (ms) | 1-back median RT (ms) | Stroop median RT (ms) |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 1 | baseline | 10 | 1.80 | 263.00 | 783.00 | 938.75 |
| 2 | fatigue_1 | 10 | 2.50 | 269.00 | 782.50 | 861.50 |
| 3 | fatigue_2 | 10 | 4 | 280.25 | 753.75 | 952.00 |
| 4 | post_intervention | 10 | 2.80 | 270.00 | 687.50 | 884.25 |

### Exercise
| Round | Stage | n | SP fatigue | PVT median RT (ms) | 1-back median RT (ms) | Stroop median RT (ms) |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 1 | baseline | 11 | 1.82 | 272.00 | 776.50 | 959 |
| 2 | fatigue_1 | 11 | 2.91 | 274 | 753.00 | 937 |
| 3 | fatigue_2 | 11 | 4.09 | 287.50 | 693 | 925 |
| 4 | post_intervention | 11 | 2.55 | 261 | 653.00 | 882.50 |

## Recovery Focus: R4 - R3
Negative RT delta means faster performance after the intervention.

### Rest recovery sessions: 10
| Metric | Mean delta | Median delta | Sessions improved |
| --- | ---: | ---: | ---: |
| SP fatigue | -1.20 | -1.50 | 7/10 |
| PVT median RT | 1.15 | -3.25 | 6/10 |
| 1-back median RT | 22.85 | -2.50 | 5/10 |
| Stroop median RT | 46.35 | -4.75 | 5/10 |

### Exercise recovery sessions: 11
| Metric | Mean delta | Median delta | Sessions improved |
| --- | ---: | ---: | ---: |
| SP fatigue | -1.55 | -2 | 8/11 |
| PVT median RT | -25.14 | -26.00 | 8/11 |
| 1-back median RT | -30.18 | -64.50 | 7/11 |
| Stroop median RT | -30.23 | -11.00 | 8/11 |

## Paired Comparison on Recovery Delta
Here the comparison is exercise delta minus rest delta on the same subject. Negative values favor exercise for RT metrics.

| Subject | PVT diff (ms) | 1-back diff (ms) | Stroop diff (ms) | SP diff |
| --- | ---: | ---: | ---: | ---: |
| Subject_03ysn+ | 45.00 | 288.50 | 286.50 | 0 |
| Subject_04fy+ | 2.50 | -127.00 | -59.50 | 0 |
| Subject_07qkz+ | -8.50 | 14.00 | 43.00 | 3 |
| Subject_08lj++ | -5.00 | -90.50 | -92.00 | 1 |
| Subject_11gzc+ | -28.50 | 52.00 | -77.50 | -3 |
| Subject_12wgl+ | -79.00 | -35.50 | 5.50 | -1 |
| Mean | -12.25 | 16.92 | 17.67 | 0 |
| Median | -6.75 | -10.75 | -27.00 | 0.00 |

## Notes
- 1-back was recalculated from trial-level data. The first non-scorable row with corr=None is excluded from accuracy and RT.
- One file contains duplicated 1-back blocks. The analysis keeps the last complete 51-row block and records this choice in the audit section.
- Subject_01gtz had missing round labels in metadata. Rounds were inferred by chronological order within the rest condition.
- These results are trend summaries only, not formal inferential statistics.