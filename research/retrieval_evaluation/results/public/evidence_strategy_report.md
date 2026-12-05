# Direct vs Prerequisite Evidence Selection

- Queries: 40
- Candidate pool: 20
- Selection budget: 5
- Semantic concept threshold: 0.94
- Same dense candidate pool and selector across strategies.
- Direct relevance uses exact expected-section labels.
- Prerequisite coverage uses graph-linked prerequisite concepts.
- Prerequisite coverage is not an expert judgement of usefulness.

## Results

| Strategy | Precision@5 | Recall@5 | nDCG@5 | Direct coverage | Prerequisite coverage |
|---|---:|---:|---:|---:|---:|
| A_direct_only | 0.615 | 0.508 | 0.680 | 0.994 | 0.075 |
| B_prerequisite_only | 0.020 | 0.013 | 0.022 | 0.000 | 0.542 |
| C_combined | 0.525 | 0.441 | 0.594 | 0.989 | 0.542 |
| D_balanced | 0.480 | 0.413 | 0.585 | 0.979 | 0.542 |
| E_adaptive | 0.505 | 0.429 | 0.576 | 0.989 | 0.542 |

## Interpretation limits

The direct-only and prerequisite-only strategies may return fewer than five passages when their candidate subsets are small. Precision@5 retains a denominator of five, so short lists are penalized rather than silently treated as full lists.

The balanced strategy uses a fixed target of up to three direct and two prerequisite passages, then fills vacancies from the remaining combined pool.

Exact-section labels do not establish whether prerequisite passages are instructionally useful. Expert evaluation is still needed for that claim.
