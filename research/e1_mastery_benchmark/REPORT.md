# E1: A Synthetic Benchmark for Prerequisite-Aware Mastery Estimation

## Abstract

This study evaluates whether prerequisite-aware mastery aggregation
methods improve mastery estimation and held-out response prediction
compared with direct Bayesian Knowledge Tracing (BKT) estimates.

An independent synthetic benchmark was constructed using the
34-concept, 27-edge PRISM curriculum prerequisite graph. Three
ground-truth prerequisite mechanisms were simulated: linear,
threshold-based, and noisy-AND. Five estimators were evaluated across
30,000 simulated learners, 10 random seeds, and three evaluation
metrics: root mean squared error (RMSE), receiver operating
characteristic area under the curve (ROC AUC), and Brier score.

All four graph-aware estimators outperformed plain BKT across all
three metrics and all three simulated mechanisms. In paired
seed-level comparisons, all 36 graph-aware versus baseline comparisons
remained statistically significant after Holm correction. In direct
comparisons among graph-aware estimators, 53 of 54 comparisons were
significant after Holm correction.

The best-performing estimator depended on the simulated ground-truth
mechanism. Mean discount performed best under linear ground truth,
whereas noisy-AND performed best under threshold and noisy-AND ground
truth. These results provide controlled synthetic evidence, not
validation on real student data or evidence of improved real-world
learning outcomes.

---

## 1. Introduction

Direct mastery estimates describe a learner's estimated knowledge of
an individual concept. In a prerequisite-based curriculum, however,
performance on a concept may also depend on mastery of concepts that
must be understood beforehand.

A prerequisite-aware estimator attempts to account for this
relationship by adjusting direct mastery using prerequisite mastery.

The E1 benchmark investigates whether such adjustments improve
estimation and prediction under controlled simulated conditions.

### 1.1 Research question

Do prerequisite-aware mastery aggregation methods estimate effective
mastery and predict held-out application responses better than direct
BKT mastery alone under different simulated prerequisite mechanisms?

### 1.2 Scope

E1 is a standalone research benchmark. It uses the existing PRISM
curriculum graph but does not modify or evaluate the production
application's retrieval pipeline.

The study evaluates simulated mastery estimation. It does not test
whether prerequisite-aware retrieval improves generated explanations,
student engagement, examination performance, or long-term learning.

---

## 2. Curriculum graph

The benchmark loads the existing PRISM curriculum files:

- `math_concepts_poc.json`
- `science_concepts_poc.json`
- `math_prerequisites_poc.json`
- `science_prerequisites_poc.json`

The graph contains:

| Property | Value |
|---|---:|
| Concepts | 34 |
| Prerequisite edges | 27 |
| Root concepts | 9 |
| Concepts with prerequisites | 25 |
| Maximum depth | 5 |
| Multiple-prerequisite concepts | 2 |

Graph validation checks concept identifiers, edge references, edge
strength values, subject consistency, and acyclicity.

The prerequisite graph is a directed acyclic graph (DAG). An edge
points from a prerequisite concept to the concept that depends on it.

Only two concepts have more than one immediate prerequisite. This
limits the diversity of prerequisite combinations represented in
the current curriculum.

---

## 3. Experimental design

### 3.1 Simulation scale

The experiment uses:

| Parameter | Setting |
|---|---:|
| Learners per mechanism per seed | 1,000 |
| Random seeds | 10 |
| Seed values | 42-51 |
| Ground-truth mechanisms | 3 |
| Total simulated learners | 30,000 |
| Concepts per learner | 34 |
| Diagnostic attempts per concept | 8 |

The 30,000 learners are distributed across three mechanisms and ten
seeds. Statistical comparisons use the ten seed-level results as the
units of inference, rather than treating all learner records as
independent statistical replicates.

### 3.2 Diagnostic response generation

The simulator uses the following BKT parameters:

| Parameter | Value |
|---|---:|
| Initial mastery probability (L0) | 0.30 |
| Learning transition probability | 0.15 |
| Slip probability | 0.10 |
| Guess probability | 0.20 |
| Diagnostic attempts | 8 |

For each concept, a learner begins with a binary hidden mastery
state sampled using the initial mastery probability.

Diagnostic responses are generated according to the hidden state:

- If mastered, the probability of a correct response is 1 - slip.
- If not mastered, the probability of a correct response is guess.

After each response, an unmastered learner may acquire mastery
according to the learning transition probability.

The BKT estimator updates its posterior mastery probability after
each diagnostic response and applies the learning transition.

The final hidden mastery state is retained as the simulated direct
mastery reference value.

### 3.3 Paired diagnostic histories

For a given seed and learner index, the diagnostic random seed is
identical across all three ground-truth mechanisms.

This creates matched diagnostic histories across mechanisms.
Application-response randomness is generated separately for each
mechanism.

This design reduces variation in diagnostic evidence when comparing
different ground-truth mechanisms.

### 3.4 Held-out application responses

After diagnostic estimation, the simulator calculates effective
mastery under the selected ground-truth mechanism.

A separate application response is sampled for each concept using:

P(correct) = M_effective * (1 - slip)
             + (1 - M_effective) * guess

These application responses are held out from the diagnostic BKT
updates and are used for predictive evaluation.

---

## 4. Ground-truth prerequisite mechanisms

Let:

- M_c be the hidden direct mastery of target concept c.
- P(c) be the set of immediate prerequisites of c.
- M_p be the hidden direct mastery of prerequisite p.
- s_p be the strength of the edge from prerequisite p to c.
- d be the discount parameter, set to 0.5.
- tau be the threshold, set to 0.5.

Concepts without prerequisites retain their direct mastery.

### 4.1 Linear mechanism

The linear mechanism uses the arithmetic mean of immediate
prerequisite mastery:

M_effective(c) =
M_c * [(1 - d) + d * mean(M_p for p in P(c))]

This mechanism deliberately matches the arithmetic-mean
discount structure used by PRISM's current single-hop estimator.

### 4.2 Threshold mechanism

The threshold mechanism first calculates the strength-weighted mean
of immediate prerequisite mastery:

W(c) = sum(s_p * M_p) / sum(s_p)

If the total edge strength is zero, the simulator falls back to the
unweighted arithmetic mean.

Effective mastery is:

M_effective(c) = M_c, if W(c) >= tau
M_effective(c) = 0, otherwise

The threshold is 0.5.

### 4.3 Noisy-AND mechanism

The noisy-AND mechanism uses the following prerequisite sufficiency
term for each immediate prerequisite:

S_p = 1 - s_p * (1 - M_p)

Effective mastery is:

M_effective(c) = M_c * product(S_p for p in P(c))

This is the benchmark's specified noisy-AND-style ground-truth
mechanism.

---

## 5. Estimators under evaluation

Five estimators are evaluated.

### 5.1 Plain BKT

Plain BKT returns the direct mastery estimate without prerequisite
adjustment:

M_estimated(c) = M_direct(c)

### 5.2 Mean discount

The mean-discount estimator uses the arithmetic mean of immediate
prerequisite mastery estimates:

M_estimated(c) =
M_direct(c) * [(1 - d) + d * mean(M_direct(p))]

The discount parameter is 0.5.

### 5.3 Minimum discount

The minimum-discount estimator uses the weakest immediate
prerequisite:

M_estimated(c) =
M_direct(c) * [(1 - d) + d * min(M_direct(p))]

The discount parameter is 0.5.

### 5.4 Strength-weighted multi-hop

This proposed research heuristic uses all ancestors of a target
concept.

Each ancestor receives a weight based on its strongest prerequisite
path strength and a distance decay:

w_a = path_strength_a * hop_decay^(distance_a - 1)

The weighted ancestor mastery is:

A(c) = sum(w_a * M_direct(a)) / sum(w_a)

The final estimate is:

M_estimated(c) =
M_direct(c) * [(1 - d) + d * A(c)]

The discount is 0.5 and hop decay is 0.8.

The implementation selects the strongest path to each ancestor and
uses the distance associated with that path.

### 5.5 Noisy-AND estimator

For each immediate prerequisite, the estimator calculates:

S_p = 1 - s_p * (1 - M_direct(p))

The final estimate is:

M_estimated(c) =
M_direct(c) * product(S_p for p in P(c))

This is a heuristic aggregation rule defined for this benchmark. It
should not be interpreted as a universally validated probabilistic
model of prerequisite mastery.

---

## 6. Evaluation metrics

### 6.1 Root mean squared error

RMSE measures the difference between estimated effective mastery
and simulated true effective mastery.

RMSE = sqrt(mean((estimate - truth)^2))

Lower values indicate better mastery estimation.

### 6.2 ROC AUC

ROC AUC evaluates the ranking ability of predicted response
probabilities for held-out application responses.

The estimated effective mastery is converted to a response
probability using the same slip and guess parameters as the
application-response generator.

Higher values indicate better discrimination.

### 6.3 Brier score

The Brier score measures squared error between predicted response
probabilities and binary held-out responses.

Brier = mean((predicted_probability - observed_response)^2)

Lower values indicate better probabilistic prediction.

---

## 7. Results

### 7.1 Overall estimator performance

The following table reports mean performance across the ten seeds.
Confidence intervals are 95% t-based intervals across seed-level
results.

Lower RMSE and Brier scores are better. Higher AUC is better.

| Ground truth | Estimator | RMSE | AUC | Brier |
|---|---|---:|---:|---:|
| Linear | Plain BKT | 0.2800 | 0.7336 | 0.1608 |
| Linear | Mean discount | 0.2463 | 0.7827 | 0.1520 |
| Linear | Minimum discount | 0.2473 | 0.7821 | 0.1523 |
| Linear | Strength-weighted multi-hop | 0.2534 | 0.7782 | 0.1539 |
| Linear | Noisy-AND | 0.2662 | 0.7789 | 0.1570 |
| Threshold | Plain BKT | 0.3872 | 0.7034 | 0.1843 |
| Threshold | Mean discount | 0.3155 | 0.7978 | 0.1595 |
| Threshold | Minimum discount | 0.3179 | 0.7954 | 0.1603 |
| Threshold | Strength-weighted multi-hop | 0.3340 | 0.7889 | 0.1655 |
| Threshold | Noisy-AND | 0.2965 | 0.8023 | 0.1537 |
| Noisy-AND | Plain BKT | 0.3579 | 0.7067 | 0.1811 |
| Noisy-AND | Mean discount | 0.2908 | 0.7934 | 0.1598 |
| Noisy-AND | Minimum discount | 0.2886 | 0.7936 | 0.1592 |
| Noisy-AND | Strength-weighted multi-hop | 0.3066 | 0.7860 | 0.1644 |
| Noisy-AND | Noisy-AND | 0.2723 | 0.7984 | 0.1547 |

### 7.2 Best estimator by ground-truth mechanism

Under linear ground truth, mean discount achieved the best RMSE,
AUC, and Brier score.

Under threshold ground truth, noisy-AND achieved the best RMSE,
AUC, and Brier score.

Under noisy-AND ground truth, noisy-AND achieved the best RMSE
and Brier score. It also achieved the highest AUC.

These findings show that estimator performance depends on the
assumed relationship between prerequisite mastery and effective
mastery.

### 7.3 Paired comparisons against plain BKT

For each seed, the performance of each graph-aware estimator was
compared with plain BKT under the same ground-truth mechanism.

Improvement directions were defined so that positive values always
indicate better performance:

- RMSE: baseline RMSE minus candidate RMSE.
- AUC: candidate AUC minus baseline AUC.
- Brier: baseline Brier minus candidate Brier.

The analysis included:

3 ground-truth mechanisms * 4 graph-aware estimators * 3 metrics
= 36 paired comparisons.

All 36 comparisons were significant after Holm-Bonferroni
correction at the 0.05 level.

The p-values were calculated directly from the ten seed-level
paired differences using two-sided paired t-tests.

### 7.4 Direct comparisons among graph-aware estimators

All pairwise comparisons among the four graph-aware estimators
were evaluated for each mechanism and metric.

The analysis included:

3 mechanisms * 6 estimator pairs * 3 metrics = 54 comparisons.

A total of 53 out of 54 comparisons were significant after
Holm correction.

The only non-significant comparison was:

- Mechanism: Linear
- Metric: AUC
- Estimators: Strength-weighted multi-hop versus noisy-AND
- Difference: -0.000710
- Holm-adjusted p-value: 0.0663394

This comparison does not support a statistically significant
difference between those two estimators on AUC under linear
ground truth.

### 7.5 Effect sizes and statistical interpretation

Paired Cohen's dz values were calculated for baseline comparisons.

The observed values are very large because the seed-level
differences are highly consistent relative to their variation
across the ten seeds.

These effect sizes describe this particular simulation setup.
They should not be interpreted as expected real-world effect sizes.

The ten seeds, rather than the 30,000 individual learner records,
are the units used for the paired statistical inference.

---

## 8. Discussion

The benchmark provides evidence that incorporating prerequisite
information can improve mastery estimation and held-out response
prediction when the simulated data-generating process contains
prerequisite effects.

The linear mechanism favors mean discount, which is structurally
aligned with that ground-truth formula.

The threshold and noisy-AND mechanisms favor the noisy-AND
estimator. This suggests that the aggregation rule should be
considered in relation to the assumed prerequisite mechanism.

The multi-hop estimator did not outperform the simpler alternatives
in these experiments. However, all three ground-truth mechanisms
use immediate prerequisites only. The benchmark therefore does
not provide a matched multi-hop ground-truth mechanism and cannot
establish that multi-hop aggregation is generally inferior.

The results also suggest that direct BKT mastery alone may be
insufficient when prerequisite relationships materially affect
the simulated application response process.

---

## 9. Limitations

### 9.1 Synthetic learners

All learner records are simulated. The results do not establish
performance on real student interaction data.

### 9.2 Small curriculum graph

The graph contains 34 concepts and 27 prerequisite edges.
Only two concepts have multiple immediate prerequisites.

This limits the diversity of prerequisite structures available
for evaluating aggregation behavior.

### 9.3 Single-hop ground truth

All three simulated ground-truth mechanisms use immediate
prerequisites. The multi-hop estimator uses all ancestors.

A future benchmark should include a recursive or explicitly
multi-hop ground-truth mechanism before making broader claims
about multi-hop estimation.

### 9.4 Simplified learning process

The simulator uses a fixed BKT parameterization and binary hidden
mastery states. Real learning may involve partial knowledge,
forgetting, context effects, item difficulty, and heterogeneous
learning rates.

### 9.5 Shared BKT assumptions

The same BKT parameter values are used for diagnostic generation
and inference. Real-world parameters may be unknown or
misspecified.

### 9.6 Limited edge-strength variation

The current curriculum has only two multiple-prerequisite
concepts, and their incoming prerequisite strengths are equal
within each target. This limits the ability to distinguish
strength-weighted aggregation from unweighted aggregation.

### 9.7 Statistical replication

The paired statistical tests use ten random seeds. The 30,000
learner records improve the stability of each seed-level
simulation result, but they do not create 30,000 independent
replications for the reported seed-level tests.

### 9.8 No real-world outcome evaluation

The benchmark does not measure actual student learning gains,
retention, engagement, or educational effectiveness.

---

## 10. Conclusion

E1 evaluated five mastery estimators under three synthetic
prerequisite mechanisms using the PRISM curriculum graph.

All four graph-aware estimators outperformed plain BKT across
the three evaluated metrics and all three simulated mechanisms.
The preferred estimator varied with the ground-truth mechanism:
mean discount performed best under linear ground truth, while
noisy-AND performed best under threshold and noisy-AND ground
truth.

The results support further investigation of prerequisite-aware
mastery estimation. They do not establish real-world educational
effectiveness.

A subsequent study should evaluate the estimators on real learner
data, expand the curriculum graph, and include a matched multi-hop
ground-truth mechanism.

---

## 11. Reproducibility and artifacts

The benchmark implementation is contained in this directory.

The result files are:

- `results/seed_results.csv`
- `results/summary_results.csv`
- `results/paired_comparisons.csv`
- `results/multiple_testing_results.csv`
- `results/estimator_comparisons.csv`

To reproduce the experiment and analyses from the repository
root, activate the project environment, install the requirements,
and run:

```bash
pip install -r research/e1_mastery_benchmark/requirements.txt

python -m research.e1_mastery_benchmark.graph
python -m research.e1_mastery_benchmark.run_experiment
python -m research.e1_mastery_benchmark.paired_analysis
python -m research.e1_mastery_benchmark.multiple_testing
python -m research.e1_mastery_benchmark.estimator_comparisons
```

The experiment uses seeds 42 through 51 and 1,000 learners per
mechanism per seed.

The CSV files preserve seed-level and aggregate outputs for
inspection and further analysis.
