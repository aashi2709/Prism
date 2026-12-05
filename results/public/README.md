# Experiment 3: Aggregate Results

This directory contains aggregate, publication-oriented outputs from
Experiment 3. Raw answers, individual evaluator scores, evaluation IDs,
and evaluator identity records are deliberately excluded.

## Files

- `experiment3_condition_summary.csv`: Mean scores and sample standard
  deviations for each of the four experimental conditions.
- `experiment3_paired_comparisons.csv`: All 24 pairwise comparisons,
  including paired mean differences, bootstrap confidence intervals,
  Wilcoxon statistics, raw p-values, and Holm-adjusted p-values.
- `STATISTICAL_METHODS.md`: Statistical procedures, analysis unit,
  resampling settings, and interpretation cautions.

- `evaluator_agreement.csv`: Exact agreement, mean absolute
  difference, evaluator means, and quadratic-weighted Cohen's kappa
  for the two AI evaluators across the four scoring dimensions.

## Experimental conditions

- `generic_rag`
- `direct_mastery_rag`
- `prism_strong_prerequisites`
- `prism_weak_prerequisites`

Each condition contains 20 answers to the same 20 benchmark questions.
The two AI evaluators' scores are averaged for each question-condition
pair before paired statistical testing.

## Main finding

The results indicate a trade-off across answer-quality dimensions.
Generic RAG has the highest mean correctness and groundedness.
Weak-prerequisite PRISM has the highest mean explanation completeness
and prerequisite coverage.

Four of the 24 pairwise comparisons pass the Holm-adjusted 0.05
significance threshold. See the paired-comparisons CSV for their
directions and effect estimates.

## Limitations

- Only 20 benchmark questions were evaluated.
- Evaluation used Claude and ChatGPT, not human subject-matter experts.
- The rubric scores are ordinal; averaging evaluator scores is an
  analytical choice.
- The experiment uses controlled/synthetic learner mastery profiles.
- Retrieval evidence was held constant across conditions for each
  question. This is not a test of prerequisite-aware document retrieval.
- The study does not measure student learning gains, retention, or
  educational effectiveness.

These are exploratory proof-of-concept results, not evidence of
educational efficacy.
