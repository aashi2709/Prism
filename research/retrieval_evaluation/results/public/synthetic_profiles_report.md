# PRISM Synthetic Learner-Profile Evaluation

- Queries: 8
- Corpus chunks: 192
- Candidate pool: 20
- Evaluation cutoff: 5
- Semantic floor ratio: 0.94
- Profiles: high (0.90), low (0.15), mixed (0.15/0.90), unknown
- Query alignment: heuristic based on candidate semantic scores
- Relevance labels: exact subject, chapter, and expected-section match
- Evidence selector: shared across all profiles
- Learner data: synthetic dictionaries only; no database writes

## Retrieval quality

| Profile | Precision | Recall | nDCG | Coverage | Redundancy |
|---|---:|---:|---:|---:|---:|
| high_mastery | 0.70000 | 0.52557 | 0.72576 | 1.00000 | 0.65833 |
| low_mastery | 0.67500 | 0.50057 | 0.73173 | 1.00000 | 0.65833 |
| mixed_mastery | 0.65000 | 0.48807 | 0.69488 | 1.00000 | 0.66667 |
| unknown_mastery | 0.67500 | 0.48390 | 0.70307 | 1.00000 | 0.67083 |

## Change relative to unknown mastery

| Profile | Mean rank shift | Top-k overlap | Queries with rank change | Queries with evidence change |
|---|---:|---:|---:|---:|
| high_mastery | 0.13194 | 0.97500 | 3 | 1 |
| low_mastery | 0.61806 | 0.95000 | 4 | 3 |
| mixed_mastery | 1.09722 | 0.87500 | 4 | 3 |
| unknown_mastery | 0.00000 | 1.00000 | 0 | 0 |

## Interpretation limits

These are controlled counterfactual profiles, not observed learners.
The profiles assign synthetic mastery only to query-aligned concepts.
The unknown profile is the non-personalized reference under the same V2 score scale.
Section-membership labels are weak relevance labels, not expert judgements.
Query-aligned concepts are inferred heuristically, not supplied as ground truth.
Results test whether retrieval responds to learner-state changes; they do not establish real-world learning gains or generalization.
