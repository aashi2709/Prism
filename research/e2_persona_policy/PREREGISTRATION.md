# PRISM E2: Conditional Descriptive Pilot Protocol

**Status: FROZEN; primary generation subsequently completed.** Tag: `e2-protocol-freeze-2026-12-10`. The tag's full commit hash is recorded below. No E2 answers had been generated at the moment of freeze. The actual supervisor reviewed and approved the full E2 protocol, including the Q18 D-02 override, before primary answer generation. The project owner confirmed this approval on 2026-12-10. The approval artifact is retained separately with the project records and is not included in this repository.

## 1. Research question and scope

E2 examines, within a preselected informative subset of the PRISM curriculum retrieval benchmark, how answers differ when generation receives:

- **A:** direct curriculum evidence only.
- **C:** combined direct and immediate-prerequisite evidence.

The study is a controlled proof-of-concept pilot. It does not test learning gains, establish that synthetic personas represent real learners, or establish general personalization gains.

The benchmark contains 40 queries. The E2 sample retains the 22 queries for which corrected combined retrieval condition C returns at least one prerequisite-classified passage in `research/retrieval_evaluation/results/evidence_strategies_corrected_target_mapping/per_query_results.csv` (SHA-256 `e8878c3617537585441a8a93ac4584700da8685d0f126eac111f89142d65b090`). The other 18 queries are recorded as ineligible in `archive/informative_sample_manifest.csv`. The 22-versus-24 discrepancy against the public retrieval CSV is reconciled in `SELECTION_RECONCILIATION.md`; the public CSV is a different run.

**Selection limitation:** inclusion is conditional on the output of condition C. The sample is therefore selected on the evaluated condition's retrieval output, which favours C by construction. All E2 findings are descriptive of this 22-query conditional subset and must not be generalized to all 40 queries or to curriculum questions generally.

**Selection provenance:** inclusion is conditional on the corrected-target-mapping condition C output, which favours C by construction. The exact source-run hash and the reconciliation against the separate public CSV are documented in `SELECTION_RECONCILIATION.md`. The selection discrepancy is reconciled. The protocol was frozen under the tag recorded above and approved by the actual supervisor before generation.

The planned generation set is 22 queries × 2 evidence conditions = **44 answers**.

## 2. Conditions and controlled generation

- **A:** direct-only evidence.
- **C:** combined direct and immediate-prerequisite evidence.

Both conditions use the same query, generator, prompt template, generation settings, and answer-generation procedure. The intended difference is only the evidence context supplied to the generator.

Evidence is selected from the same dense top-20 candidate pool. No graph-expanded retrieval is introduced in E2. The exact evidence passage IDs for every query and condition must be preserved in the generation manifest.

Each query-condition has one retained successful generation in the
primary dataset. Planned generator: Qwen3:8b through Ollama.

The following settings are fixed for the frozen generation run:

- Model: qwen3:8b
- Model digest: 500a1f067a9f782620b40bee6f7b0c89e17ae61f686b92c24933e4ca4b2b8b41
- Ollama version: 0.40.15
- Quantisation: Q4_K_M
- Temperature: 0
- Seed: 42
- Context window (`num_ctx`): 8192 tokens
- Maximum output tokens (`num_predict`): 1024
- Thinking: disabled (`think: false`)
- Top-k: 20
- Top-p: 0.95
- Repeat penalty: 1
- Language: concise, standard school-level academic language;
  no persona-specific simplification or personalization
- Identical prompt template and generation settings for A and C
- No persona information in the generation prompt

The proposed sampling parameters top-k, top-p, and repeat penalty are
explicitly set to the installed model's recorded defaults. All generation
options must be passed explicitly rather than relying on implicit defaults.

Before generation, record the exact model digest, Ollama and software
versions, full prompt text and hash, context settings, token counts,
evidence IDs, seed, all sampling options, and generation metadata.

Each condition has a maximum of three total attempts, including the first.
Retries use seed 42 and must retain identical prompt, evidence, model,
and generation settings. Only the objective failures defined in
`GENERATION_FAILURE_POLICY.md` permit retries. If either condition in
a query pair permanently fails after three attempts, exclude the complete
A/C pair from the primary paired analysis.

Retain one successful generation per query-condition. Do not average
multiple generations or select a preferred answer. Poor but completed
answers remain in the dataset for scoring. Diagnostic reruns and probes
must be logged separately and excluded from primary outcomes.

Any observed run-to-run variation during approved reproducibility checks
must be logged and reported separately.

No prompt or generation-setting changes are permitted after generation
begins unless recorded as a protocol deviation in `DEVIATIONS.md`.

No prompt or generation-setting changes are permitted after generation begins unless recorded as a protocol deviation in `DEVIATIONS.md`.

## 3. Synthetic learner profiles

Two deterministic synthetic profiles are used only for exploratory evaluation:

- Weak prerequisite mastery: 0.20.
- Strong prerequisite mastery: 0.85.
- Direct target mastery: 0.70 for both profiles.

These values define experimental profiles only. They do not validate a mastery threshold or establish real-world learner behaviour.

**The generator does not receive persona information.** Persona values must not appear in A/C generation prompts. Any persona-conditional analysis is an evaluation-stage analysis, not persona-conditioned generation.

## 4. Checklist source of truth and scoring

The authoritative checklist is `prism_e2_checklists_revised.md`, with the corresponding machine-readable `prism_e2_checklists_revised.csv`. These are copied from the v3.4 checklist bundle. The Markdown is the source of truth; the CSV is its structured companion.

The checklist has variable numbers of applicable facts. Do not impose the old requirement of 2–4 direct facts and 2–3 prerequisite facts per query. Some queries legitimately have no applicable prerequisite facts, and some have fewer direct facts than the earlier draft anticipated.

### Direct facts

- Tier `core` is the primary direct-answer checklist.
- Tier `optional` is reported separately and may be included in an all-active sensitivity summary.
- `active` and `active_override` rows are eligible for scoring.
- `excluded` rows are not scored.

### Prerequisite facts

Use the v3.4 classification:
- **AS (answer-supporting):** primary prerequisite metric.
- **RS (remediation-supporting):** exploratory metric, reported separately from AS.
- **BG (background):** not included in scored prerequisite coverage.
- **OV (overlap):** not included in prerequisite coverage because the content duplicates or directly overlaps an answer fact.
- **pending_rater_review:** not scored unless resolved before freeze; unresolved rows are explicitly excluded with a reason code.
- **excluded:** not scored; retain the reason and audit trail.

Do not infer usefulness from a concept tag alone. The classification is based on curriculum/source content and the query. Q27 P3 and any candidate prerequisite items for Q35/Q36 are excluded from scoring for this pilot with reason `PENDING_CLASSIFICATION`. They are outside the final 112 eligible facts and 624 rating entries. Reactivating any of them requires a recorded protocol deviation, a revised denominator/workload, and supervisor approval before generation.

### Fact scoring

For each eligible checklist fact, use:

- **0:** Absent or contradicted.
- **1:** Mentioned but inadequately explained.
- **2:** Correctly explained.

The final checklist contains 112 eligible facts:

| Category | Eligible facts | Share of all eligible facts |
|---|---:|---:|
| Direct core | 65 | 58.0% |
| Direct optional | 27 | 24.1% |
| AS prerequisites | 16 | 14.3% |
| RS prerequisites | 4 | 3.6% |
| **Total** | **112** | **100%** |

The following are the two primary outcomes. Calculate and report each
separately for conditions A and C:

1. **Primary direct core coverage (%):**

   Number of direct core facts scoring 2 / total eligible direct core
   facts × 100.

2. **Primary AS prerequisite coverage (%):**

   Number of AS facts scoring 2 / total eligible AS facts × 100.

The frozen checklist contains 16 eligible AS facts across 13 queries. Thus
the pooled AS-coverage denominator is 16 facts per condition (not 22
queries); report the denominator with each condition's result. Q05 has no
eligible AS fact because its only prerequisite row is excluded as overlap
(OV). Q27 P3 is excluded as `PENDING_CLASSIFICATION`. Q35 and Q36 have no
prerequisite facts eligible for this pilot because their candidate
classifications are excluded as `PENDING_CLASSIFICATION`. Q35 and Q36 remain
in the paired pilot and contribute to other applicable outcomes, but all
three queries contribute zero items to the AS numerator and denominator.
The 16-fact AS denominator and 112-fact total are final for this protocol;
reactivation requires a recorded deviation before generation.

Do not combine direct core and AS into one primary score. Do not use
112 as the denominator for either primary outcome.

Report the following separately:

- **Direct optional coverage (%):** optional direct facts scoring 2 /
  total eligible optional direct facts × 100.
- **RS coverage (%):** RS facts scoring 2 / total eligible RS facts ×
  100. This is exploratory and must remain separate from AS.

For each category, also report the secondary graded mean as a
percentage:

Graded mean (%) = Sum of fact scores / (2 × Number of eligible facts)
× 100.

The primary coverage measure counts only correctly explained facts
(score 2) as covered. The graded mean preserves the distinction
between absent, partially mentioned, and correctly explained facts
without assuming that a score of 1 represents exactly half the value
of a score of 2.

An answer that appropriately says the supplied passages are insufficient
does not receive checklist credit solely for recognizing that limitation.
Score each eligible fact independently: 0 if it is absent or contradicted,
1 if it is mentioned but inadequately explained, and 2 only if it is
correctly explained. An explicit insufficiency statement may coexist with
credit for facts that are correctly explained; it does not substitute for
an answer to an unaddressed fact.

Report score-1 mentions separately where useful.

An all-eligible pooled coverage and graded-mean summary across direct
core, direct optional, AS, and RS may be included as a clearly labelled
sensitivity description only. It is not a primary outcome and must
not replace the separate category results.

Apply the v3.4 equivalence rules (R8) consistently and give no
duplicate credit for multiple equivalent forms. Apply the
contradiction rules and focus-row exceptions exactly as documented
in the checklist/decision log.

Special pre-specified handling:
- **Q18:** D-02 changes both arms. Before: A = 00035, 00034, 00029, 00036, 00037; C = 00035, 00034, 00029, 00036, 00037, 00027. After: A = 00035, 00034, 00036, 00037; C = 00035, 00034, 00036, 00037, 00029. The original decision's author and date are not recorded. The actual supervisor approved the D-02 override before generation, as confirmed by the project owner on 2026-12-10; the approval artifact is retained separately and is not included in this repository. Retain and report the Q18-omitted sensitivity, and disclose the decision's undocumented authorship/date and its effect on both arms in the paper's limitations.
- **Q05:** accept either the speed-ratio or Snell-ratio form for D1, once only. Preserve the strict speed-ratio-only sensitivity analysis.
- **Q27 and Q33:** the object-at-focus image-position fact is core; the separate “image would not be formed” fact is optional. Do not score extra image-size or real/virtual labels for these focus cases as checklist facts, and do not treat those extra labels alone as contradictions.
- **Q34:** P3 remains excluded pending exact chunk mapping. Do not score it.
- **Q39:** the NCERT checklist is observation-only. The external causal reference EXT1 is not an NCERT checklist fact and receives no primary checklist credit. A secondary causal correctness flag may be recorded only under the v3.4 rule; an external citation is still required before publication.

## 5. Evaluation dimensions

Record, at minimum:

1. Direct core checklist coverage.
2. Direct optional checklist coverage, separately.
3. Prerequisite AS coverage (primary prerequisite outcome).
4. Prerequisite RS coverage (exploratory, separate from AS).
5. Secondary graded mean fact score.
6. Answer correctness rating (1-5), with rubric.
7. Groundedness against supplied evidence rating (1-5), with rubric.
8. Answer word count.
9. Per-query outcomes and generation failures/truncation.

Persona-conditional answer-focus is removed as an evaluation outcome.
The generator does not receive persona information, so this measure
would not establish persona-aware generation.

Do not merge AS and RS into one primary prerequisite score. BG, OV,
pending, and excluded items are not scored.

## 6. Blinding and ratings

Generated answers receive random identifiers and are presented in a
randomized order. Evaluation is sequential. In pass 1, raters score
correctness and checklist facts without evidence passages or condition labels;
these sheets are then locked by hash. Only after that lock may pass 2 present
evidence passages for groundedness ratings. The condition-to-answer key and
packet audit stay with the analyst. Evidence length/content may reveal the
condition during groundedness scoring; this residual inference risk is a
limitation. The private rater record must include each rater's role,
qualifications, independence, and exposure to C outputs and the selection
logic. Names may remain private and be added to the paper later. Raters do
not need to be selected before protocol freeze or answer generation. No
rating packet may be issued until the private record is completed and dated.
No raters have been selected yet.

Two independent human raters will evaluate all 44 generated answers
and all applicable eligible checklist facts. The frozen eligible-count
baseline is 112 fact rows: 92 direct facts (65 core and 27 optional)
and 20 prerequisite facts (16 AS primary and 4 RS exploratory).

Across 22 queries and two experimental conditions (A and C), these
112 facts yield 224 unique fact-answer instances. Each instance receives
two independent human ratings, resulting in 448 fact-level rating entries.

In addition, both raters independently assess correctness and
groundedness for each of the 44 answers. This produces 88 correctness
ratings and 88 groundedness ratings, or 176 answer-level rating entries.

The final protocol workload is 624 independent rating entries:
448 fact-level ratings plus 176 answer-level ratings. This excludes
adjudication, additional probes, and any separately recorded categorical
flags. This is the frozen workload count, not a claim that ratings have been
collected.

RS ratings are reported separately as exploratory and are not included
in the primary AS prerequisite-coverage outcome.

Both human raters independently score the answers using the frozen
checklists and evaluation rubrics.

A supervisor or third independent rater will adjudicate disagreements.
Preserve both original ratings and record final adjudicated scores
separately. Do not silently overwrite original ratings.

Report:

- Raw agreement and percentage agreement between the two human raters.
- Weighted Cohen's kappa for ordinal ratings where the number and
  distribution of ratings permit meaningful calculation.
- The number and nature of disagreements.
- The adjudication procedure and final resolutions.

An LLM judge from a model family different from Qwen may be used as
a secondary validation check. Record its model name, version, prompt,
and ratings.

LLM judgements must not replace either human rater and must not be
treated as a substitute for human validation.

Keep human and LLM ratings distinguishable in all reports and analyses.

## 7. Analysis plan: descriptive pilot only

This is a **conditional descriptive pilot**, not a confirmatory hypothesis test.

- Report paired A-versus-C descriptive differences for the 22 included queries.
- Show per-query results and aggregate descriptive summaries.
- Report the number of queries contributing to each metric; some checklist metrics are defined only for subsets with applicable facts.
- Report direct core, direct optional, prerequisite AS, and prerequisite RS separately.
- Present RS as exploratory and AS as the primary prerequisite coverage description.
- Include the pre-specified Q18-omitted and Q05 strict-D1 sensitivity summaries.
- Report generation failures, missing ratings, and exclusions with reasons.
- Do **not** use confirmatory p-values, confidence intervals, significance tests, Holm correction, superiority claims, or non-inferiority claims for this E2 comparison.
- Do not claim that C is generally better, that the system improves learning, or that persona-aware generation was tested.
- Any observed weak/strong persona differences are exploratory descriptions, not evidence of a validated mastery-by-evidence interaction.

The 22-query sample is small and selected based on C's retrieval output. Findings describe only this conditional sample and the tested corpus/configuration.

## 8. Exclusions and missing data

Retain all 40 queries in the sample manifest. The 18 ineligible queries are not added to E2 answer generation. Within the 22-query generation/evaluation sample, exclusions are limited to pre-specified technical failures such as repeated generation failure or documented context truncation that invalidates an output.

Log every failed attempt, missing rating, and exclusion with its reason. Do not remove a query because its result is inconvenient or unexpected. Do not replace a failed query with a different query without recording a protocol deviation.

Q27 P3 and the Q35/Q36 prerequisite-classification candidates are
pre-registered as unscored with reason `PENDING_CLASSIFICATION`. These
exclusions do not change the final 112 eligible facts or 624 rating
entries. Reactivating any candidate requires a recorded protocol deviation.

## 9. Threats to validity

- Conditional selection of 22 queries based on combined condition C returning prerequisite evidence.
- Q39's primary AS evidence includes chunk 00168, which contains unrelated eye-bank text alongside prism content; this evidence contamination must be disclosed and is one reason for the Q39-omitted sensitivity description.
- The Q18 D-02 evidence decision's original author and decision date are not recorded. The actual supervisor approved the override before generation, as confirmed by the project owner on 2026-12-10; the approval artifact is retained separately and is not included in this repository. D-02 changes both A and C (00029 removed from A; 00027 removed from C and 00029 included in C). Disclose the undocumented authorship/date and report the prespecified Q18-omitted sensitivity.
- Chapter 9 checklist facts are treated as verified against the corpus extract only for this paper. The Chapter 9 PDF hash and source spot-checks were not available for this review.
- One curriculum corpus and fixed dense top-20 candidate pool.
- Immediate prerequisite graph edges only.
- Synthetic learner profiles and fixed mastery values.
- One planned generation model.
- LLM judge bias and possible evaluator disagreement.
- Checklist authoring and prerequisite classification may introduce measurement bias.
- Prerequisite passage retrieval does not establish instructional usefulness.
- No actual student learning outcomes are measured.
- No persona information is supplied to the generator.
- Findings do not establish general retrieval effectiveness or personalization gains.

## 10. Freeze requirements

Freeze record: tag `e2-protocol-freeze-2026-12-10`; frozen commit
`7ab9412d003f07d1e526d05195641d113b8a1001`.

The protocol freeze tag above identifies the version used for primary answer
generation. The following release conditions are retained as the protocol's
historical freeze requirements and audit checklist:

1. The Q18 before/after effect on both arms is documented; its unknown author
   and date are disclosed; the Q18-omitted sensitivity is reported in the
   paper's limitations.
2. The groundedness packet tool verifies that the answers file hash matches
   the correctness audit and records the first-pass lock file hash.
3. Q27 P3 and the Q35/Q36 prerequisite-classification candidates are
   pre-registered as unscored under `PENDING_CLASSIFICATION`. The 112-fact
   checklist total and 624 rating entries are final; reactivation
   requires a recorded deviation.
4. Either record the Chapter 9 PDF hash and spot-check Q05, Q27/Q33, and
   Q39, or state in the paper's limitations that Chapter 9 checklist facts
   were verified against the corpus extract only. This protocol adopts the
   latter until a PDF check is recorded.

The synthetic test verifies the tooling pipeline; it does not validate the
rating design. Before any rating packets are issued, complete and date the
private rater record with each rater's role, qualifications, independence,
and exposure to C outputs and the selection logic. Do not issue packets before
that record is complete. Names may remain private and may be added to the
paper later. Raters may be selected after answer generation.

The actual supervisor reviewed and approved the full E2 protocol, including
the Q18 D-02 override, before primary answer generation. The project owner
confirmed this approval on 2026-12-10. The approval artifact is retained
separately with the project records and is not included in this repository.
The freeze tag and commit recorded above identify the protocol version used
for generation. Primary answer generation has since been completed; the
generated outputs and run records are local-only and ignored by Git.

After freeze, document any protocol change in `DEVIATIONS.md`, including date, reason, affected analyses, and whether the change occurred before or after outcome inspection.

## Generation failure and retry policy

The primary generation failure, retry, and paired-exclusion rules are
specified in `GENERATION_FAILURE_POLICY.md`. Each condition has a maximum
of three total attempts, including the first, with seed 42 and otherwise
identical prompt, evidence, model, and generation settings on every attempt.
Only the objective failures defined in that policy permit a retry. If either
condition in a query pair fails all three attempts, exclude the complete A/C
pair from the primary paired analysis. Do not average repeated generations.
This policy is frozen when included in the E2 freeze tag. The actual
supervisor approved the E2 protocol before generation. Any later protocol
change must be documented in `DEVIATIONS.md` and handled under the frozen
deviation policy.
