# Paired Ablation Statistical Analysis

- Queries: 40
- Methods: 5
- Observations: 200
- Bootstrap iterations: 10000
- Random seed: 42
- Unit of analysis: paired query
- Confidence intervals: 95% percentile bootstrap

## Mean performance by method

| Method | Precision@5 | Recall@5 | nDCG@5 |
|---|---:|---:|---:|
| A_V1_verified_no_filter | 0.21000 | 0.18459 | 0.34777 |
| B_V1_verified_with_filter | 0.60500 | 0.49970 | 0.67922 |
| C_V2_all_concepts_no_filter | 0.21000 | 0.18459 | 0.34417 |
| D_V2_query_conditioned_with_filter | 0.61000 | 0.50470 | 0.67927 |
| E_dense_query_filtered_no_personalization | 0.61000 | 0.50470 | 0.67482 |

## D_V2_query_conditioned_with_filter vs E_dense_query_filtered_no_personalization

Positive differences favour the first method.

### precision_at_k
- Mean paired difference: 0.00000
- Query wins / ties / losses: 0 / 40 / 0
- 95% bootstrap CI: [0.00000, 0.00000]

### recall_at_k
- Mean paired difference: 0.00000
- Query wins / ties / losses: 0 / 40 / 0
- 95% bootstrap CI: [0.00000, 0.00000]

### ndcg_at_k
- Mean paired difference: 0.00446
- Query wins / ties / losses: 1 / 38 / 1
- 95% bootstrap CI: [-0.00111, 0.01448]



## B_V1_verified_with_filter vs E_dense_query_filtered_no_personalization

Positive differences favour the first method.

### precision_at_k
- Mean paired difference: -0.00500
- Query wins / ties / losses: 1 / 37 / 2
- 95% bootstrap CI: [-0.02000, 0.01000]

### recall_at_k
- Mean paired difference: -0.00500
- Query wins / ties / losses: 1 / 37 / 2
- 95% bootstrap CI: [-0.02083, 0.00833]

### ndcg_at_k
- Mean paired difference: 0.00441
- Query wins / ties / losses: 2 / 36 / 2
- 95% bootstrap CI: [-0.01461, 0.02513]



## D_V2_query_conditioned_with_filter vs B_V1_verified_with_filter

Positive differences favour the first method.

### precision_at_k
- Mean paired difference: 0.00500
- Query wins / ties / losses: 2 / 37 / 1
- 95% bootstrap CI: [-0.01000, 0.02000]

### recall_at_k
- Mean paired difference: 0.00500
- Query wins / ties / losses: 2 / 37 / 1
- 95% bootstrap CI: [-0.00833, 0.02000]

### ndcg_at_k
- Mean paired difference: 0.00005
- Query wins / ties / losses: 2 / 36 / 2
- 95% bootstrap CI: [-0.01376, 0.01386]



## B_V1_verified_with_filter vs A_V1_verified_no_filter

Positive differences favour the first method.

### precision_at_k
- Mean paired difference: 0.39500
- Query wins / ties / losses: 30 / 9 / 1
- 95% bootstrap CI: [0.30000, 0.48500]

### recall_at_k
- Mean paired difference: 0.31511
- Query wins / ties / losses: 30 / 9 / 1
- 95% bootstrap CI: [0.23558, 0.39567]

### ndcg_at_k
- Mean paired difference: 0.33145
- Query wins / ties / losses: 30 / 9 / 1
- 95% bootstrap CI: [0.25020, 0.41150]



## C_V2_all_concepts_no_filter vs A_V1_verified_no_filter

Positive differences favour the first method.

### precision_at_k
- Mean paired difference: 0.00000
- Query wins / ties / losses: 0 / 40 / 0
- 95% bootstrap CI: [0.00000, 0.00000]

### recall_at_k
- Mean paired difference: 0.00000
- Query wins / ties / losses: 0 / 40 / 0
- 95% bootstrap CI: [0.00000, 0.00000]

### ndcg_at_k
- Mean paired difference: -0.00360
- Query wins / ties / losses: 0 / 39 / 1
- 95% bootstrap CI: [-0.01081, 0.00000]

