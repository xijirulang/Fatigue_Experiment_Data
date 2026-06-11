# Behavior Trend Summary

## Dataset Audit
- Session files analyzed: 132
- Rest condition subjects: 14 (Subject_01gtz-, Subject_02zbh+, Subject_03ysn+, Subject_04fy+, Subject_05hjz-, Subject_06kzk-, Subject_07qkz+, Subject_08lj+, Subject_10lyr+, Subject_11gzc+, Subject_12wgl+, Subject_14yyw, Subject_15tsc+, Subject_17zjz)
- Exercise condition subjects: 19 (Subject_02zbh+, Subject_03ysn+, Subject_04fy+, Subject_07qkz+, Subject_08lj+, Subject_09hw-, Subject_10lyr+, Subject_11gzc+, Subject_12wgl+, Subject_13xzh-, Subject_14yyw, Subject_15tsc+, Subject_16wya, Subject_17zjz, Subject_18csy, Subject_19lyx, Subject_20lyq, Subject_21qjy, Subject_22tzl)
- Paired subjects with both conditions: 11 (Subject_02zbh+, Subject_03ysn+, Subject_04fy+, Subject_07qkz+, Subject_08lj+, Subject_10lyr+, Subject_11gzc+, Subject_12wgl+, Subject_14yyw, Subject_15tsc+, Subject_17zjz)
- Files with inferred round labels: 4
  - Subject_01gtz- rest experiment_data_2026-05-19T01-02-05-366Z.jsonl -> round 1
  - Subject_01gtz- rest experiment_data_2026-05-19T01-58-23-370Z.jsonl -> round 2
  - Subject_01gtz- rest experiment_data_2026-05-19T02-56-41-562Z.jsonl -> round 3
  - Subject_01gtz- rest experiment_data_2026-05-19T03-31-43-681Z.jsonl -> round 4
- Files with repeated 1-back blocks: 1
  - Subject_04fy+ rest FY_20260521_093130_R1.jsonl -> blocks 2

## Stage-Wise Median RT Trends

### Rest
| Round | Stage | n | SP fatigue | PVT median RT (ms) | 1-back median RT (ms) | Stroop median RT (ms) |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 1 | baseline | 14 | 1.79 | 263.00 | 780.25 | 938.75 |
| 2 | fatigue_1 | 14 | 2.71 | 276.00 | 753.50 | 866.00 |
| 3 | fatigue_2 | 14 | 4 | 284.00 | 709.75 | 952.00 |
| 4 | post_intervention | 14 | 2.57 | 269.75 | 694.00 | 884.25 |

### Exercise
| Round | Stage | n | SP fatigue | PVT median RT (ms) | 1-back median RT (ms) | Stroop median RT (ms) |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 1 | baseline | 19 | 1.84 | 255 | 776.50 | 952.00 |
| 2 | fatigue_1 | 19 | 3.05 | 266.00 | 722.00 | 862.00 |
| 3 | fatigue_2 | 19 | 4.16 | 280.00 | 694 | 894 |
| 4 | post_intervention | 19 | 2.79 | 260.50 | 641.00 | 818 |

## Recovery Focus: R4 - R3
Negative RT delta means faster performance after the intervention.

### Rest recovery sessions: 14
| Metric | Mean delta | Median delta | Sessions improved |
| --- | ---: | ---: | ---: |
| SP fatigue | -1.43 | -1.00 | 12/14 |
| PVT median RT | -6.82 | -16.00 | 10/14 |
| 1-back median RT | 15.04 | -2.50 | 7/14 |
| Stroop median RT | 19.18 | -32.25 | 8/14 |

### Exercise recovery sessions: 19
| Metric | Mean delta | Median delta | Sessions improved |
| --- | ---: | ---: | ---: |
| SP fatigue | -1.37 | -2 | 14/19 |
| PVT median RT | -19.16 | -9.50 | 15/19 |
| 1-back median RT | -35.32 | -60.50 | 14/19 |
| Stroop median RT | -25.13 | -11.00 | 12/19 |

## Paired Comparison on Recovery Delta
Here the comparison is exercise delta minus rest delta on the same subject. Negative values favor exercise for RT metrics.

| Subject | PVT diff (ms) | 1-back diff (ms) | Stroop diff (ms) | SP diff |
| --- | ---: | ---: | ---: | ---: |
| Subject_02zbh+ | -27.50 | 98.50 | 14.50 | 0 |
| Subject_03ysn+ | 45.00 | 288.50 | 286.50 | 0 |
| Subject_04fy+ | 2.50 | -127.00 | -59.50 | 1 |
| Subject_07qkz+ | -8.50 | 14.00 | 43.00 | 3 |
| Subject_08lj+ | -5.00 | -90.50 | -92.00 | 1 |
| Subject_10lyr+ | -6.50 | 9.00 | 63.00 | 0 |
| Subject_11gzc+ | -28.50 | 52.00 | -77.50 | -3 |
| Subject_12wgl+ | -79.00 | -35.50 | 5.50 | -1 |
| Subject_14yyw | -29.50 | -133.00 | -214.50 | -2 |
| Subject_15tsc+ | -23.00 | -179.00 | 103.50 | 2 |
| Subject_17zjz | 38.00 | 61.00 | 55.50 | 4 |
| Mean | -11.09 | -3.82 | 11.64 | 0.45 |
| Median | -8.50 | 9.00 | 14.50 | 0 |

## Notes
- 1-back was recalculated from trial-level data. The first non-scorable row with corr=None is excluded from accuracy and RT.
- One file contains duplicated 1-back blocks. The analysis keeps the last complete 51-row block and records this choice in the audit section.
- Subject_01gtz had missing round labels in metadata. Rounds were inferred by chronological order within the rest condition.
- These results are trend summaries only, not formal inferential statistics.