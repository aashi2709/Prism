# PRISM Research Results

This directory contains curated outputs from the PRISM retrieval proof of concept.

## Experiments

- Main evaluation: 40-query retrieval comparison.
- Ablation: 40-query comparison of filtering and scoring variants.
- Evidence strategies: 40-query comparison of direct and prerequisite evidence selection.
- Prerequisite profiles: supporting experiment using 8 queries.
- Synthetic profiles: supporting experiment using 8 queries.

## Files

Each experiment includes its aggregate report and summary CSV. The main evaluation, ablation, and evidence-strategy experiments also include per-query CSVs. Paired bootstrap analyses are included for the ablation and evidence-strategy experiments.

## Important interpretation notes

- The main evaluation, ablation, and evidence-strategy experiments use 40 queries.
- The prerequisite-profile and synthetic-profile experiments use the earlier 8-query benchmark.
- Relevance labels are section-based structural proxies, not independent expert judgments.
- Synthetic learner profiles are not observed student data.
- Prerequisite coverage measures concept presence, not instructional quality.
- These experiments evaluate retrieval behaviour and do not establish learning gains or real-world generalization.

See the experiment reports for detailed methodology and limitations.
