# PRISM Prerequisite-Aware Synthetic Profile Evaluation

- Queries: 8
- Corpus chunks: 192
- Curriculum concept universe: 34
- Candidate pool: 20
- Selection cutoff: 5
- Semantic floor ratio: 0.94
- Synthetic profiles: high 0.90, low 0.15, mixed 0.15/0.90, unknown
- Profiles are consistent across the curriculum, not query-specific
- Retrieval scope includes direct concepts and their immediate prerequisites
- Query-only dense baseline does not use prerequisite expansion
- Relevance labels are exact subject, chapter, and expected-section matches
- Prerequisite coverage measures selected evidence containing target prerequisites
- No learner database records are read or modified

## Aggregate results

| Profile | Precision | Recall | nDCG | Prerequisite coverage | Prerequisite passages |
|---|---:|---:|---:|---:|---:|
| query_only_dense_baseline | 0.67500 | 0.48390 | 0.70307 | 0.37500 | 1.50000 |
| high_mastery | 0.57500 | 0.42879 | 0.60052 | 0.87500 | 2.12500 |
| low_mastery | 0.55000 | 0.42046 | 0.59642 | 0.87500 | 2.25000 |
| mixed_mastery | 0.55000 | 0.43295 | 0.58901 | 0.87500 | 2.37500 |
| unknown_mastery | 0.57500 | 0.42879 | 0.60052 | 0.87500 | 2.12500 |

## Interpretation limits

The direct query concepts are identified by a semantic-score threshold heuristic.
Prerequisite relationships are immediate graph edges, not transitive closure.
Profiles are synthetic counterfactuals, not observed learners.
The query-only baseline and expanded-scope profiles use different candidate scopes.
Section labels are weak relevance labels, not expert judgements.
Prerequisite coverage measures concept presence, not explanation quality.
The experiment does not establish improved learning outcomes.
