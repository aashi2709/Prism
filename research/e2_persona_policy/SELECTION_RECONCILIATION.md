# E2 selection reconciliation — resolved to source run

**Status:** source run identified; the discrepancy with the public CSV is
reconciled. The frozen 22-query sample is recorded in tag
`e2-protocol-freeze-2026-12-10`; the tag's full commit hash is recorded in
`PREREGISTRATION.md`. The actual supervisor approved the full E2 protocol,
including the Q18 D-02 override, before generation. The project owner
confirmed this approval on 2026-12-10; the approval artifact is retained
separately and is not included in this repository.

## Observed counts

- The E2 selection manifest contains 40 query rows: 22 marked informative
  and 18 not informative.
- The exact source retrieval run is
  `research/retrieval_evaluation/results/evidence_strategies_corrected_target_mapping/per_query_results.csv`.
  SHA-256:
  `e8878c3617537585441a8a93ac4584700da8685d0f126eac111f89142d65b090`.
  This matches the retrieval-results hash recorded in
  `e2_nested_evidence_audit.md`.
- A byte-identical copy is included at
  `source_runs/corrected_target_mapping_per_query_results.csv` so reviewers
  can independently verify the selection from a fresh clone.
- In that source run, exactly 22 question texts have a positive
  `C_combined` `prerequisite_passage_count`, and all 22 match the E2
  informative set by exact query text.
- `research/retrieval_evaluation/results/public/evidence_strategy_per_query.csv`
  contains 24 query texts with `prerequisite_passage_count > 0` under
  `C_combined`.
- Exact text comparison with the public CSV finds 19 shared positive
  questions, five public positives absent from the E2 subset, and three E2
  inclusions absent from the public positive set. The public CSV is a
  different retrieval run and is not the source used to construct the E2
  evidence manifest.

## Interpretation and required resolution

The 22-versus-24 difference is explained by the public CSV being a different
run. The corrected-target-mapping source run yields exactly the 22 manifest
members. The E2 sample remains unchanged. For auditability, each of the eight
question discrepancies against the public CSV is explained below:

| Question | Reason relative to public CSV |
|---|---|
| Q04 — nature of quadratic roots | Excluded because the exact source run has zero C prerequisite passages for this query. |
| Q13 — elimination method | Excluded because the exact source run has zero C prerequisite passages for this query. |
| Q14 — false statement from elimination | Excluded because the exact source run has zero C prerequisite passages for this query. |
| Q26 — concave vs convex mirrors | Excluded because the exact source run has zero C prerequisite passages for this query. |
| Q32 — convex vs concave lenses | Excluded because the exact source run has zero C prerequisite passages for this query. |
| Q15 — area problem to quadratic | Included because the exact source run has four C prerequisite passages; the public CSV's zero is from a different run. |
| Q18 — root of a quadratic | Included because the exact source run has a positive C prerequisite count; the E2 mapping also applies D-02 to both arms: remove 00029 from A, and replace C-only 00027 with 00029. The author and date are unknown. The public CSV's zero is from a different run. |
| Q22 — distance from origin | Included because the exact source run has one C prerequisite passage; the public CSV's zero is from a different run. |

Do not alter eligibility labels or replace the 22-query sample to force
agreement with the public CSV.

## Audit procedure

The comparison used exact `query` text, not numeric IDs, because the public
CSV uses numeric strings and the E2 documents use `Q01`-style labels. A
positive set is defined as rows where `strategy` is `C_combined` and
`prerequisite_passage_count` is greater than zero. The source run's path and
hash above are the authoritative selection provenance for this audit.
