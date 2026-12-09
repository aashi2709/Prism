# PRISM E2 reconciliation bundle

This bundle contains the current E2 draft artifacts and v3.4 checklist decisions for a proposed 22-query conditional descriptive pilot. The supervisor has approved the descriptive scope in principle but has **not approved protocol freeze or generation**. The public retrieval results and the current E2 selection manifest do not yet reconcile; see `SELECTION_RECONCILIATION.md`.

## Files
- `PREREGISTRATION.md`: revised protocol. It removes the obsolete confirmatory hypotheses, p-values, confidence intervals, Holm correction, and non-inferiority claims.
- `prism_e2_checklists_revised.md` and `.csv`: canonical v3.4 checklist files copied from the audited v3.4 bundle. Markdown is the source of truth.
- `informative_sample_manifest.csv`: original 40-query manifest, retaining 22 eligible and 18 ineligible queries.
- `SELECTION_RECONCILIATION.md`: text-matched comparison with public combined-retrieval results; an open freeze blocker.
- `DEVIATIONS.md`: pre-generation record of the E2-only Q18 evidence override.
- `source_evidence_packet.md` and `checklist_source_extract.md`: preserved source materials, unchanged.
- `prerequisite_relevance_audit_draft_SUPERSEDED.csv`: retained for audit history only. It is an earlier draft and must not be used to assign current AS/RS/BG/OV classes; use v3.4 checklist/decision log instead.

## Validation performed
- Manifest: 40 rows, 22 `informative=True`, 18 `informative=False`.
- The manifest's informative labels are not yet reconciled with the public retrieval CSV; do not treat the row-count check as validation of the selection rule.
- v3.4 checklist CSV: 127 records = 126 checklist fact rows + 1 unscored EXT1 external-reference row.
- Active direct facts: 65 core and 27 optional (active plus active_override; excluded rows omitted).
- Q18 E2-only override retained; shared retrieval mapping is not changed.
- Q27: 7 core + 1 optional direct fact. Q33: 6 core + 1 optional direct fact.
- Q34 P3 remains excluded pending exact chunk mapping.
- Q27 P3 and Q35/Q36 prerequisite classifications remain pending two independent raters.
- Chapter 9 PDF local hash is not available in this workspace; supervisor source verification remains required.
- No E2 answers have been generated. This bundle is not frozen or supervisor-ratified.
- Scoring remains deferred until raters are named; required source and chunk-provenance checks remain open.

## Important
Do not begin answer generation until all freeze requirements in `PREREGISTRATION.md` are met. Do not use the superseded prerequisite audit CSV as the current classification source.


## Rating workload and scoring reconciliation

The preregistration and revised checklist currently define 112 eligible
facts across 22 queries:

| Category | Eligible facts | Share |
|---|---:|---:|
| Direct core | 65 | 58.0% |
| Direct optional | 27 | 24.1% |
| AS prerequisites | 16 | 14.3% |
| RS prerequisites | 4 | 3.6% |
| **Total** | **112** | **100%** |

The planned evaluation has two conditions (A and C), producing 44
answers in total. The verified 112 eligible facts comprise 92 direct
facts (65 core and 27 optional) and 20 prerequisite facts (16 AS and
4 RS).

The planned base rating workload is:

- 112 eligible facts per condition.
- 224 unique fact-answer instances across both conditions.
- Two independent ratings per fact-answer instance: 448 fact-level entries.
- Correctness ratings for 44 answers by two raters: 88 entries.
- Groundedness ratings for 44 answers by two raters: 88 entries.
- Total: 624 independent rating entries.

The 624 total excludes adjudication, additional probes, and separately
recorded categorical flags. These are planned workload counts, not
completed ratings or results.

The CSV cross-tab confirms that Q27 P3 remains pending classification
and Q34 P3 remains excluded pending chunk mapping. Neither is included
in the 112 eligible facts. The 13 other excluded checklist rows and
the unscored EXT1 external reference are also excluded from this count.

### Outcome reporting

The two primary outcomes are reported separately for each condition:

1. Direct core coverage (%).
2. AS prerequisite coverage (%).

Direct optional coverage is reported separately. RS coverage is
exploratory and reported separately from AS. The graded mean is also
reported separately by category.

An all-eligible pooled score, if presented, is sensitivity-only and
does not replace the category-specific outcomes. Checklist composition
percentages describe the share of eligible facts in each category;
they are not experimental coverage results.

The revised checklist remains the source of truth for fact wording,
eligibility, classification, and scoring rules. This reconciliation
section records the workload and reporting structure; it does not
change checklist eligibility or resolve pending classifications.

## Generation failure and retry policy

The generation failure, retry, logging, and paired-exclusion rules are
documented in `GENERATION_FAILURE_POLICY.md`. The supervisor approved this
policy in principle, including a mechanical repetition definition. It remains
part of the draft until the full protocol is reconciled, raters are named,
and the supervisor confirms freeze and generation authorization.
