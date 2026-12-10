# PRISM E2 reconciliation bundle

This bundle contains the frozen E2 protocol and v3.4 checklist decisions for a 22-query conditional descriptive pilot. It is frozen under tag `e2-protocol-freeze-2026-12-10`; the full commit hash is recorded in `PREREGISTRATION.md`. The actual supervisor approved the full E2 protocol, including the Q18 D-02 override, before primary answer generation. The project owner confirmed this approval on 2026-12-10; the approval artifact is retained separately and is not included in this repository. Primary answer generation has since been completed. The 22-query manifest is reconciled to the corrected-target-mapping run; its difference from the public CSV is documented in `SELECTION_RECONCILIATION.md`.

## Files
- `PREREGISTRATION.md`: revised protocol. It removes the obsolete confirmatory hypotheses, p-values, confidence intervals, Holm correction, and non-inferiority claims.
- `prism_e2_checklists_revised.md` and `.csv`: canonical v3.4 checklist files copied from the audited v3.4 bundle. Markdown is the source of truth.
- `archive/informative_sample_manifest.csv`: archived selection record, retaining 22 eligible and 18 ineligible queries. It is not a prompt input.
- `SELECTION_RECONCILIATION.md`: exact source run, file hash, and question-level reconciliation with public combined-retrieval results.
- `DEVIATIONS.md`: record of the E2-only Q18 substitution (chunk 00029 replaces retrieval-supplied chunk 00027); the actual supervisor approved D-02 before generation, while the original decision's author and decision date are not recorded.
- `archive/source_evidence_packet.md`: legacy source packet; not a prompt input. `checklist_source_extract.md` is retained as source-audit material.
- `evaluation/`: answer-ID randomization, rating packet preparation, rater-agreement and descriptive-analysis scripts, rating templates, and optional judge prompts.
- `evaluation/classification_exclusions.csv`: pre-registered query/fact exclusions under `PENDING_CLASSIFICATION`; `RATER_RECORD_TEMPLATE.md` specifies the private rater record, which is maintained outside this public repository. Two independent raters completed first-pass ratings.
- `prerequisite_relevance_audit_draft_SUPERSEDED.csv`: retained for audit history only. It is an earlier draft and must not be used to assign current AS/RS/BG/OV classes; use v3.4 checklist/decision log instead.

## Validation performed
- Manifest: 40 rows, 22 `informative=True`, 18 `informative=False`.
- The 22-query sample matches the corrected-target-mapping retrieval run by exact query text; its path and hash are recorded in the preregistration and `SELECTION_RECONCILIATION.md`, and a byte-identical run snapshot is included under `source_runs/`.
- v3.4 checklist CSV: 127 records = 126 checklist fact rows + 1 unscored EXT1 external-reference row.
- Active direct facts: 65 core and 27 optional (active plus active_override; excluded rows omitted).
- Q18 E2-only substitution retained; shared retrieval mapping is not changed. The original decision's author/date are not recorded; supervisor approval before generation is confirmed by the project owner.
- Q27: 7 core + 1 optional direct fact. Q33: 6 core + 1 optional direct fact.
- Q34 P3 is confirmed excluded from scoring and evidence selection for this E2 run; no supporting chunk is mapped.
- Q27 P3 and Q35/Q36 prerequisite-classification candidates are excluded from this pilot as unscored under `PENDING_CLASSIFICATION`; they are outside the final 112 facts and 624 rating entries. Reactivation requires a recorded deviation.
- Two independent raters completed first-pass correctness and groundedness ratings. Their identities and private records are excluded from this public repository. Raw agreement summaries are available locally; disagreements remain subject to human adjudication.
- At protocol freeze, no E2 answers had yet been generated. The actual supervisor had approved the protocol before generation; primary generation has since been completed.
- Human adjudication of the first-pass ratings remains pending. Individual rating submissions and the private rater identity record are excluded from this public repository.
- Q18 D-02 implementation is recorded and was approved by the actual supervisor before generation, as confirmed by the project owner on 2026-12-10. The original decision's author and date are not recorded; the approval artifact is retained separately.
- Chapter 9 checklist mappings were checked against the source PDFs. See `evaluation/SOURCE_VERIFICATION_AUDIT.md` for the source-verification record.
- Rating tools separate evidence-free correctness/fact scoring from groundedness after a hash lock. Groundedness still carries residual condition-inference risk. The groundedness tool verifies the answer-file hash against the correctness audit and records the first-pass lock hash.
- The synthetic end-to-end test covers the tooling pipeline, not the rating design. It tests packet preparation, first-pass locking, hash guards, agreement calculations, and toy descriptive analysis.

## Important
Primary answer generation was conducted under the tagged protocol after the four release conditions in `PREREGISTRATION.md` were addressed and actual supervisor approval was obtained. Any later protocol change must be documented and reviewed under the deviation policy. Do not use the superseded prerequisite audit CSV as the current classification source.


## Rating workload and scoring reconciliation

The preregistration and revised checklist define a final 112 eligible
facts across 22 queries:

| Category | Eligible facts | Share |
|---|---:|---:|
| Direct core | 65 | 58.0% |
| Direct optional | 27 | 24.1% |
| AS prerequisites | 16 | 14.3% |
| RS prerequisites | 4 | 3.6% |
| **Total** | **112** | **100%** |

The final evaluation design has two conditions (A and C), producing 44
answers in total. The verified 112 eligible facts comprise 92 direct
facts (65 core and 27 optional) and 20 prerequisite facts (16 AS and
4 RS).

The final base rating workload is:

- 112 eligible facts per condition.
- 224 unique fact-answer instances across both conditions.
- Two independent ratings per fact-answer instance: 448 fact-level entries.
- Correctness ratings for 44 answers by two raters: 88 entries.
- Groundedness ratings for 44 answers by two raters: 88 entries.
- Total: 624 independent rating entries.

The 624 total excludes adjudication, additional probes, and separately
recorded categorical flags. This is the final workload count, not a claim
that ratings have been collected.

The CSV cross-tab confirms that Q27 P3 is excluded under
`PENDING_CLASSIFICATION` and Q34 P3 is excluded because exact chunk mapping
is incomplete. Q35/Q36 candidate classifications are also unscored under
`PENDING_CLASSIFICATION`. These exclusions are outside the 112 eligible
facts. The 14 excluded checklist rows and unscored EXT1 reference are not
included in this count.

### Outcome reporting

The two primary outcomes are reported separately for each condition:

1. Direct core coverage (%).
2. AS prerequisite coverage (%).

The final AS denominator is 16 eligible facts across 13 applicable queries
per condition. Q05 contributes zero AS facts because its sole prerequisite
row is excluded as overlap. Q27 P3 and the Q35/Q36 prerequisite-classification
candidates are excluded under `PENDING_CLASSIFICATION`. Report `n=16`
with each condition's pooled AS coverage; do not treat 22 queries as the AS
fact denominator.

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
documented in `GENERATION_FAILURE_POLICY.md`. The actual supervisor approved
the E2 protocol before generation. Raters need not be selected before freeze
or generation; complete and date the private rater record before any rating
packets are issued.
