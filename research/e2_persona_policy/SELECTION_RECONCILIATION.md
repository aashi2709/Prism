# E2 selection reconciliation — open freeze blocker

**Status:** unresolved. This file compares the current E2 manifest with the
public retrieval result CSV by exact query text. It does not establish that
the public CSV is the source run used to build the E2 manifest.

## Observed counts

- The E2 manifest contains 40 query rows: 22 marked informative and 18 not
  informative.
- `research/retrieval_evaluation/results/public/evidence_strategy_per_query.csv`
  contains 24 query texts with `prerequisite_passage_count > 0` under
  `C_combined`.
- Exact text comparison finds 19 query texts common to the E2 informative
  subset and those 24 public C-positive queries.
- Five public C-positive questions are absent from the E2 informative
  subset: public query IDs 4, 13, 14, 26, and 32.
- Three E2 informative questions have no positive C prerequisite count in
  the public CSV: E2 Q15, Q18, and Q22. Q18 has a documented E2-only manual
  evidence override, but that alone does not explain the Q15 and Q22
  discrepancy or validate the overall sample selection.

## Interpretation and required resolution

The arithmetic difference of two (24 public positives versus 22 E2 rows)
does not explain the selection: the exact-text comparison shows five public
positive questions omitted and three E2 questions outside that public
positive set. The current artifacts do not provide a documented rationale
that reconciles these differences. The 22-query sample must not be frozen
until the team identifies the exact retrieval run and query mapping used to
construct the manifest, then records a defensible inclusion/exclusion reason
for each discrepant question. Do not change eligibility labels or silently
replace the sample to force agreement with this public CSV.

## Audit procedure

The comparison used the `query` text as the join key, not numeric IDs, since
the E2 manifest uses `Q01`-style labels while the public CSV uses numeric
strings. The public positive set was defined as rows where `strategy` is
`C_combined` and `prerequisite_passage_count` is greater than zero. Re-run
this comparison against the source retrieval artifact identified by the
researcher/supervisor before freeze, and retain the artifact hash and
mapping used.
