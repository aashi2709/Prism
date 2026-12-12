# PRISM E2: Methods and Analysis Clarification

Date: 11 December 2026

## 1. Answer-level scoring

The primary answer-level scores retain half-point values.

- Exact R1/R2 agreement: retain the agreed score.
- One-point disagreement: use the arithmetic mean of R1 and R2.
- Disagreement of two or more points: use the applicable third-rater and supervisor adjudication procedure.
- Apply these rules separately to correctness and groundedness.

The one-point averaging rule is a supervisor-approved procedural clarification to the original broad adjudication wording. It is disclosed here rather than presented as an originally specified preregistered rule.

Sensitivity analyses report R1-only, R2-only, and integer-rounded means. The integer-rounded sensitivity uses round-half-up only for one-point averaged scores. Agreed and adjudicated scores remain unchanged.

## 2. Q27 groundedness adjudication

For Q27, the supervisor-final groundedness score was 2 for both conditions A and C. The final score is retained in the primary answer-level dataset. The underlying private rater records and adjudication evidence are maintained separately and are not reproduced in this public document.

## 3. Primary outcomes and fact-level aggregation

The primary outcomes remain those specified in the preregistration:

1. Direct-core full-credit coverage.
2. AS prerequisite full-credit coverage.

The frozen preregistration states these primary outcomes in terms of
full-credit coverage and eligible-fact denominators, but does not
explicitly specify macro-versus-pooled aggregation. The frozen checklist's
R5 rule explicitly specifies macro-averaging over queries as primary and
pooled aggregation as secondary. This analysis follows R5 for aggregation
while retaining the preregistered full-credit coverage outcomes.
Direct-optional coverage is reported separately as a sensitivity measure.
RS coverage is exploratory and remains separate from AS.

In accordance with checklist rule R5, aggregation is performed per query.
For each query and applicable fact category:

- Full-credit coverage (%) = number of facts scoring 2 / number of active
  eligible facts × 100.
- Graded mean (%) = sum of fact scores / (2 × number of active eligible
  facts) × 100.

The primary category-level summaries use the macro-average across queries
with applicable facts. Queries with no applicable facts in a category are
excluded from that category's macro-average, with the number of contributing
queries reported.

Graded mean is a secondary measure and is also macro-averaged across
applicable queries under R5. Pooled summaries are secondary descriptive
summaries and must not replace the macro-averaged primary outcomes.

The preregistered fact denominators remain 65 direct-core facts, 16 AS facts,
27 direct-optional facts, and 4 RS facts per condition. Report both the
fact denominator and the number of applicable queries for each result.

## 4. Analysis scope and interpretation

E2 is a selected 22-query descriptive pilot drawn from the 40-query benchmark. Selection was based on condition C returning prerequisite evidence.

The results are conditional on this selection and must not be generalised to all 40 benchmark queries.

No inferential significance tests or confidence intervals are reported. Numerical differences are descriptive and do not establish causal effects, learning gains, or non-inferiority.

The experiment evaluates generated answer coverage and quality ratings, not whether prerequisite evidence improves learner understanding.

## 5. Reproducibility

The analysis outputs are accompanied by a SHA-256 manifest. Private ratings, condition keys, and adjudication records are retained separately. This public clarification does not replace those underlying records or independently establish their correctness.

## 6. Inter-rater agreement

Inter-rater agreement was calculated from 224 paired R1/R2 fact-level ratings using the original 0-2 scores.

Overall exact agreement was 53.6% (120/224). All paired ratings were within one point, and no disagreement of two or more points occurred.

Quadratic-weighted Cohen's kappa was 0.630 overall. Category-level results were:

| Category | Paired ratings | Exact agreement | Quadratic-weighted kappa |
|---|---:|---:|---:|
| Direct core | 130 | 78.5% | 0.719 |
| Direct optional | 54 | 31.5% | 0.479 |
| AS prerequisites | 32 | 3.1% | 0.057 |
| RS prerequisites | 8 | 0.0% | 0.000 |

Agreement was substantially lower for prerequisite categories than for direct-core facts. AS and RS results should therefore be interpreted cautiously, particularly given the small number of prerequisite ratings. The RS estimate is based on only eight paired ratings.

These agreement statistics describe the initial R1/R2 ratings, not the final adjudicated scores.

## 7. Q27 fact-level and answer-level adjudication distinction

The fact-level adjudication records for Q27 identify the blind R3 third-rater scores as primary under the supervisor-approved procedure. The original R1/R2 ratings are preserved.

Separately, the answer-level groundedness record uses a supervisor-final score of 2 for both conditions A and C. This answer-level decision is distinct from the fact-level R3 procedure. Its supporting supervisor decision record should be retained with the private study documentation. The fact-level adjudication CSV alone does not document the rationale or provenance of this separate answer-level decision.
