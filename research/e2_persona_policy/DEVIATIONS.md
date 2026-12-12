# E2 deviations and overrides

This file records the pre-generation evidence-mapping decisions and overrides
relative to shared retrieval outputs. Primary answer generation has since
been completed under the frozen protocol. The approval status of each
decision is stated explicitly below.

## D-02 — Q18 E2-only evidence override

- **Status:** implemented in the v3.4 E2 mapping and approved by the actual
  supervisor before primary answer generation. The project owner confirmed
  the supervisor's approval on 2026-12-10. The original decision's author
  and decision date are not recorded; the approval artifact is retained
  separately and is not included in this repository.
- **Scope:** E2 evidence mapping only. Do not change the shared retrieval
  mapping.
- **Reason recorded in the checklist:** Q18 would otherwise have no direct
  evidence facts under the shared mapping. For E2, chunk 00035 supplies the
  direct facts; chunk 00029 replaces retrieval-supplied C-only chunk 00027
  as prerequisite evidence for P1.
- **Before D-02:** A = 00035, 00034, 00029, 00036, 00037; C = 00035,
  00034, 00029, 00036, 00037, 00027.
- **After D-02:** A = 00035, 00034, 00036, 00037; C = 00035, 00034,
  00036, 00037, 00029.
- **Manifest effect:** this manual decision changes both arms: 00029 is
  removed from A, and C removes 00027 and includes 00029. It is a
  substitution in C plus an exclusion from A, not simply an addition.
- **Analysis handling:** report the pre-specified sensitivity summary with
  Q18 omitted.
- **Timing:** the decision was implemented before generation; its date is
  unknown.
- **Authorization:** actual supervisor approval before generation is
  confirmed by the project owner. The approval artifact is retained
  separately and is not included in this repository. Do not retrospectively
  assign an author or decision date to the original D-02 change.
- **Implementation status:** reflected in the E2 checklist, evidence
  manifest v2, and audit; implementation does not establish authorization.
- **Reporting:** retain the Q18-omitted sensitivity analysis and disclose
  the unattributed decision and its effect on both arms in the paper's
  limitations.

## Selection provenance against the public CSV

The 22-query E2 manifest matches the 22 C-positive query texts in the
corrected-target-mapping source run. The public CSV is a different run and
has 24 C-positive queries. The query-by-query reconciliation and exact source
file hash are in `SELECTION_RECONCILIATION.md`. The E2 selection is unchanged.


## Scoring and aggregation clarification

The supervisor-approved one-point answer-rating averaging procedure and
the distinction between the preregistration's primary-outcome wording
and the frozen checklist's R5 aggregation rule are documented in
`evaluation/E2_METHODS_CLARIFICATION.md`. These clarifications are
disclosed as clarifications; they are not represented as text that was
explicitly specified in the original preregistration. The retrospective
input-to-output reproduction and its remaining historical-provenance
limitation are documented in
`evaluation/ANALYSIS_PROVENANCE_RETROSPECTIVE_20261211.md`.
