# E1: Prerequisite-Aware Mastery Estimation Benchmark

## Overview

E1 is an independent synthetic benchmark evaluating prerequisite-aware
mastery aggregation methods against direct Bayesian Knowledge Tracing
(BKT) mastery estimates.

The benchmark uses PRISM's existing curriculum prerequisite graph.
It is isolated from the production application.

## Research question

Do prerequisite-aware mastery aggregation methods estimate effective
mastery and predict held-out application responses better than direct
BKT mastery alone under different simulated prerequisite mechanisms?

## Experimental design

- Curriculum concepts: 34
- Prerequisite edges: 27
- Root concepts: 9
- Concepts with prerequisites: 25
- Maximum graph depth: 5
- Multiple-prerequisite concepts: 2
- Ground-truth mechanisms: 3
- Estimators: 5
- Learners per mechanism per seed: 1,000
- Seeds: 42 through 51
- Total simulated learners: 30,000
- Diagnostic attempts per concept: 8

## Ground-truth mechanisms

1. Linear: direct mastery discounted by the arithmetic mean of
   immediate prerequisite mastery.
2. Threshold: direct mastery retained only when the strength-weighted
   mean of immediate prerequisite mastery reaches 0.5.
3. Noisy-AND: direct mastery multiplied by the product of immediate
   prerequisite sufficiency terms.

## Estimators

- `plain_bkt`
- `mean_discount`
- `minimum_discount`
- `strength_weighted_multihop`
- `noisy_and`

## Evaluation metrics

- RMSE against simulated true effective mastery
- ROC AUC for held-out application responses
- Brier score for held-out application responses

## Results

All four graph-aware estimators outperformed plain BKT on all three
metrics under all three simulated ground-truth mechanisms.

- Baseline comparisons: 36/36 significant after Holm correction.
- Direct graph-aware estimator comparisons: 53/54 significant after
  Holm correction.

Best-performing estimators in this benchmark:

- Linear ground truth: `mean_discount`
- Threshold ground truth: `noisy_and`
- Noisy-AND ground truth: `noisy_and`

These findings apply to this synthetic benchmark. They do not establish
improved real-world student learning outcomes.

See [REPORT.md](REPORT.md) for the complete methodology, equations,
results, statistical analysis, and limitations.

## Reproduction

From the repository root, with the project virtual environment active:

```bash
python -m research.e1_mastery_benchmark.graph
python -m research.e1_mastery_benchmark.run_experiment
python -m research.e1_mastery_benchmark.paired_analysis
python -m research.e1_mastery_benchmark.multiple_testing
python -m research.e1_mastery_benchmark.estimator_comparisons
```

The experiment writes its CSV results to `results/`.

The statistical analysis scripts require SciPy. Install dependencies
using:

```bash
pip install -r research/e1_mastery_benchmark/requirements.txt
```

## Directory structure

```text
research/e1_mastery_benchmark/
├── README.md
├── REPORT.md
├── requirements.txt
├── .gitignore
├── __init__.py
├── graph.py
├── aggregators.py
├── simulator.py
├── evaluation.py
├── run_experiment.py
├── paired_analysis.py
├── multiple_testing.py
├── estimator_comparisons.py
└── results/
    ├── seed_results.csv
    ├── summary_results.csv
    ├── paired_comparisons.csv
    ├── multiple_testing_results.csv
    └── estimator_comparisons.csv
```
