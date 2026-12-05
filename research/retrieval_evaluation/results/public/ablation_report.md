# PRISM Retrieval Ablation

- Queries: 40
- Corpus chunks: 192
- Candidate pool: 20
- Evaluation cutoff: 5
- Semantic floor ratio: 0.94
- Learner state: assessment-verified mastery
- Relevance labels: exact subject, chapter, and expected-section match
- Evidence selector: shared across all five variants

## Aggregate results

| Method | Precision | Recall | nDCG | Concept coverage | Concept redundancy |
|---|---:|---:|---:|---:|---:|
| A_V1_verified_no_filter | 0.21000 | 0.18459 | 0.34777 | 1.00000 | 0.02083 |
| B_V1_verified_with_filter | 0.60500 | 0.49970 | 0.67922 | 0.97500 | 0.62000 |
| C_V2_all_concepts_no_filter | 0.21000 | 0.18459 | 0.34417 | 1.00000 | 0.02083 |
| D_V2_query_conditioned_with_filter | 0.61000 | 0.50470 | 0.67927 | 0.97500 | 0.61583 |
| E_dense_query_filtered_no_personalization | 0.61000 | 0.50470 | 0.67482 | 0.97500 | 0.61583 |

## Experimental interpretation

A versus B isolates query-alignment filtering under additive V1 scoring.
C versus D isolates query-alignment filtering under multiplicative V2 scoring.
A versus C compares scoring formulas without query filtering.
B versus D compares scoring formulas with query filtering.
E is the non-personalized baseline: query filtering followed by dense-score ranking and the shared evidence selector.
B versus E and D versus E estimate the additional contribution of learner-state scoring under the same query filter.

These are preliminary results on a small benchmark with section-membership weak labels.
They do not establish expert-judged relevance or generalization.
