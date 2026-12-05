# PRISM Retrieval Evaluation

## Experimental setup

- Queries: 40
- Corpus chunks: 192
- Candidate pool per query: 20
- Evaluation cutoff: 5
- Learner profile: fixed test profile (identifier omitted)
- V2 semantic floor ratio: 0.94
- Relevance labels: exact subject, chapter and expected-section match.
- Labels are weak section-based proxies, not expert judgments.
- V1 uses all stored mastery; V1_verified and V2 use assessment-verified mastery.
- V1 and V2 share the current concept-aware evidence selector.
- Dense retrieval is performed once per query and shared by all methods.
- Processing latency excludes the shared dense retrieval call.

## Mean results

| Method | Precision@K | Recall@K | nDCG@K | Concept coverage | Concept redundancy | Processing ms |
|---|---:|---:|---:|---:|---:|---:|
| V0_dense | 0.5600 | 0.4549 | 0.6379 | 0.9875 | 0.4542 | 0.00 |
| V1_learner_aware | 0.1800 | 0.1601 | 0.2412 | 0.8625 | 0.0375 | 11.31 |
| V1_verified | 0.2100 | 0.1846 | 0.3478 | 1.0000 | 0.0208 | 8.75 |
| V2_query_conditioned | 0.6100 | 0.5047 | 0.6793 | 0.9750 | 0.6158 | 4.16 |

## Limitations

- The main benchmark includes 40 queries; the supporting prerequisite-profile and synthetic-profile experiments use eight queries.
- Expected-section labels may not capture all relevant passages.
- Results use one learner profile and are not population-level evidence.
- Section membership is not a substitute for human relevance judgments.
- Concept mappings and the semantic threshold may affect the results.
- Aggregate metrics should be interpreted descriptively.

## Files

- `main_per_query.csv`: individual query and method results.
- `main_summary.csv`: mean metrics by method.
