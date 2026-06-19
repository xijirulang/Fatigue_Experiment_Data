# Behavior Trend Summary

## Dataset Audit
- Session files analyzed: 104
- Rest condition subjects: 13 (Subject_01gtz-, Subject_02zbh+, Subject_03ysn+, Subject_04fy+, Subject_05hjz-, Subject_06kzk-, Subject_07qkz+, Subject_08lj+, Subject_10lyr+, Subject_11gzc+, Subject_12wgl+, Subject_14yyw, Subject_15tsc+)
- Exercise condition subjects: 13 (Subject_02zbh+, Subject_03ysn+, Subject_04fy+, Subject_07qkz+, Subject_08lj+, Subject_09hw-, Subject_10lyr+, Subject_11gzc+, Subject_12wgl+, Subject_13xzh-, Subject_14yyw, Subject_15tsc+, Subject_16wya)
- Paired subjects with both conditions: 10 (Subject_02zbh+, Subject_03ysn+, Subject_04fy+, Subject_07qkz+, Subject_08lj+, Subject_10lyr+, Subject_11gzc+, Subject_12wgl+, Subject_14yyw, Subject_15tsc+)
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
| 1 | baseline | 13 | 1.77 | 265 | 783.00 | 960.50 |
| 2 | fatigue_1 | 13 | 2.77 | 278 | 757.00 | 869.50 |
| 3 | fatigue_2 | 13 | 4.15 | 286 | 749.50 | 953.00 |
| 4 | post_intervention | 13 | 2.69 | 270.00 | 694 | 890.50 |

### Exercise
| Round | Stage | n | SP fatigue | PVT median RT (ms) | 1-back median RT (ms) | Stroop median RT (ms) |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 1 | baseline | 13 | 1.85 | 272.00 | 776.50 | 957.50 |
| 2 | fatigue_1 | 13 | 3 | 266.50 | 722.00 | 917 |
| 3 | fatigue_2 | 13 | 4.15 | 287.50 | 701.50 | 925 |
| 4 | post_intervention | 13 | 2.62 | 261 | 641.00 | 882.50 |

## Recovery Focus: R4 - R3
Negative RT delta means faster performance after the intervention.

### Rest recovery sessions: 13
| Metric | Mean delta | Median delta | Sessions improved |
| --- | ---: | ---: | ---: |
| SP fatigue | -1.46 | -1 | 11/13 |
| PVT median RT | -4.46 | -14.50 | 9/13 |
| 1-back median RT | 21.04 | 16.00 | 6/13 |
| Stroop median RT | 24.54 | -19.50 | 7/13 |

### Exercise recovery sessions: 13
| Metric | Mean delta | Median delta | Sessions improved |
| --- | ---: | ---: | ---: |
| SP fatigue | -1.54 | -2 | 10/13 |
| PVT median RT | -22.31 | -22.50 | 10/13 |
| 1-back median RT | -35.85 | -64.50 | 9/13 |
| Stroop median RT | -19.77 | -5 | 8/13 |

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
| Mean | -16.00 | -10.30 | 7.25 | 0.10 |
| Median | -15.75 | -13.25 | 10.00 | 0.00 |

## Notes
- 1-back was recalculated from trial-level data. The first non-scorable row with corr=None is excluded from accuracy and RT.
- One file contains duplicated 1-back blocks. The analysis keeps the last complete 51-row block and records this choice in the audit section.
- Subject_01gtz had missing round labels in metadata. Rounds were inferred by chronological order within the rest condition.
- These results are trend summaries only, not formal inferential statistics.