# Expanded Paired Evidence Strategy Analysis

- Queries: 40
- Strategies: 5
- Observations: 200
- Bootstrap iterations: 10000
- Random seed: 42
- Unit of analysis: paired query
- Confidence intervals: 95% percentile bootstrap

## Mean performance by strategy

| Strategy | Precision@5 | Recall@5 | nDCG@5 | Direct coverage | Prerequisite coverage | Redundancy |
|---|---:|---:|---:|---:|---:|---:|
| A_direct_only | 0.61500 | 0.50827 | 0.68017 | 0.99375 | 0.07500 | 0.61875 |
| B_prerequisite_only | 0.02000 | 0.01250 | 0.02172 | 0.00000 | 0.54167 | 0.45833 |
| C_combined | 0.52500 | 0.44071 | 0.59358 | 0.98875 | 0.54167 | 0.42000 |
| D_balanced | 0.48000 | 0.41338 | 0.58463 | 0.97875 | 0.54167 | 0.38833 |
| E_adaptive | 0.50500 | 0.42862 | 0.57566 | 0.98875 | 0.54167 | 0.40583 |

## C_combined vs A_direct_only

Positive differences favour the first strategy.

### precision_at_k
- Mean paired difference: -0.09000
- Query wins / ties / losses: 1 / 23 / 16
- 95% bootstrap CI: [-0.13000, -0.05000]

### recall_at_k
- Mean paired difference: -0.06756
- Query wins / ties / losses: 1 / 23 / 16
- 95% bootstrap CI: [-0.10411, -0.03480]

### ndcg_at_k
- Mean paired difference: -0.08659
- Query wins / ties / losses: 1 / 20 / 19
- 95% bootstrap CI: [-0.12401, -0.05104]

### direct_concept_coverage
- Mean paired difference: -0.00500
- Query wins / ties / losses: 0 / 39 / 1
- 95% bootstrap CI: [-0.01500, 0.00000]

### prerequisite_coverage
- Mean paired difference: 0.46667
- Query wins / ties / losses: 21 / 19 / 0
- 95% bootstrap CI: [0.32083, 0.62083]

### concept_redundancy_at_k
- Mean paired difference: -0.19875
- Query wins / ties / losses: 0 / 17 / 23
- 95% bootstrap CI: [-0.26292, -0.13750]



## C_combined vs E_adaptive

Positive differences favour the first strategy.

### precision_at_k
- Mean paired difference: 0.02000
- Query wins / ties / losses: 4 / 36 / 0
- 95% bootstrap CI: [0.00500, 0.04000]

### recall_at_k
- Mean paired difference: 0.01208
- Query wins / ties / losses: 4 / 36 / 0
- 95% bootstrap CI: [0.00208, 0.02500]

### ndcg_at_k
- Mean paired difference: 0.01792
- Query wins / ties / losses: 7 / 33 / 0
- 95% bootstrap CI: [0.00480, 0.03392]

### direct_concept_coverage
- Mean paired difference: 0.00000
- Query wins / ties / losses: 0 / 40 / 0
- 95% bootstrap CI: [0.00000, 0.00000]

### prerequisite_coverage
- Mean paired difference: 0.00000
- Query wins / ties / losses: 0 / 40 / 0
- 95% bootstrap CI: [0.00000, 0.00000]

### concept_redundancy_at_k
- Mean paired difference: 0.01417
- Query wins / ties / losses: 3 / 36 / 1
- 95% bootstrap CI: [-0.00083, 0.03417]



## E_adaptive vs D_balanced

Positive differences favour the first strategy.

### precision_at_k
- Mean paired difference: 0.02500
- Query wins / ties / losses: 7 / 31 / 2
- 95% bootstrap CI: [-0.00500, 0.05500]

### recall_at_k
- Mean paired difference: 0.01524
- Query wins / ties / losses: 7 / 31 / 2
- 95% bootstrap CI: [-0.00400, 0.03524]

### ndcg_at_k
- Mean paired difference: -0.00897
- Query wins / ties / losses: 7 / 19 / 14
- 95% bootstrap CI: [-0.03026, 0.01207]

### direct_concept_coverage
- Mean paired difference: 0.01000
- Query wins / ties / losses: 2 / 38 / 0
- 95% bootstrap CI: [0.00000, 0.02500]

### prerequisite_coverage
- Mean paired difference: 0.00000
- Query wins / ties / losses: 0 / 40 / 0
- 95% bootstrap CI: [0.00000, 0.00000]

### concept_redundancy_at_k
- Mean paired difference: 0.01750
- Query wins / ties / losses: 6 / 32 / 2
- 95% bootstrap CI: [-0.00042, 0.03792]



## B_prerequisite_only vs A_direct_only

Positive differences favour the first strategy.

### precision_at_k
- Mean paired difference: -0.59500
- Query wins / ties / losses: 1 / 1 / 38
- 95% bootstrap CI: [-0.70500, -0.47500]

### recall_at_k
- Mean paired difference: -0.49577
- Query wins / ties / losses: 1 / 1 / 38
- 95% bootstrap CI: [-0.59429, -0.40037]

### ndcg_at_k
- Mean paired difference: -0.65845
- Query wins / ties / losses: 1 / 1 / 38
- 95% bootstrap CI: [-0.76562, -0.53314]

### direct_concept_coverage
- Mean paired difference: -0.99375
- Query wins / ties / losses: 0 / 0 / 40
- 95% bootstrap CI: [-1.00000, -0.98125]

### prerequisite_coverage
- Mean paired difference: 0.46667
- Query wins / ties / losses: 21 / 19 / 0
- 95% bootstrap CI: [0.32500, 0.61250]

### concept_redundancy_at_k
- Mean paired difference: -0.16042
- Query wins / ties / losses: 10 / 11 / 19
- 95% bootstrap CI: [-0.32458, 0.00250]

