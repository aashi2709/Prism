# Experiment 3 statistical analysis

## Input and analysis unit

- Input: private `experiment3_unblinded_scores.csv`
- Records: 80
- Unique benchmark questions: 20
- Conditions: 4
- Evaluators: Claude and ChatGPT
- Analysis unit: one question-condition pair
- Each question-condition score is the mean of the two evaluator scores.

## Comparisons

All six pairwise condition comparisons were performed for each of four
dimensions, giving 24 hypothesis tests:

- Correctness
- Groundedness
- Explanation completeness
- Prerequisite coverage

The paired difference is condition A minus condition B. Positive values
therefore favour condition A.

## Statistical procedures

- Two-sided Wilcoxon signed-rank test.
- Zero differences excluded using `zero_method="wilcox"`.
- SciPy `method="auto"` selects the test calculation method.
- Paired bootstrap confidence intervals for the mean difference.
- 10,000 resamples with replacement.
- Percentile 95% confidence intervals.
- Fixed Python random seed: 20261205.
- Holm step-down correction across all 24 tests.
- Adjusted significance threshold: 0.05.

## Interpretation cautions

The benchmark contains only 20 questions. The two evaluators are AI
systems, not independent human subject-matter experts. The scores are
ordinal rubric ratings, and averaging evaluator scores is an analytical
choice. Statistical results should be interpreted as exploratory.

The experiment evaluates generated-answer characteristics. It does not
measure student learning gains, retention, or educational effectiveness.

The retrieval evidence was held constant across conditions for each
question. The experiment therefore evaluates differences in answer
generation under the tested learner-context conditions, not
prerequisite-aware document retrieval.

This analysis script and its outputs should be reviewed independently
before use in a research paper.
