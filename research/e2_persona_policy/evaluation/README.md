# E2 rating and analysis support (draft)

These tools prepare rating materials and summarize adjudicated ratings. They
do not call Ollama or generate answers. They are preparatory and do not
authorize freezing the protocol or collecting ratings.

## Prepare blinded packets

`prepare_rating_packets.py` accepts a completed answer CSV with columns
`query_id`, `condition` (`A` or `C`), and `answer_text` (optional `query`).
It requires complete A/C pairs, allows already-excluded complete pairs to be
absent, shuffles answer order, creates opaque answer IDs, and writes separate
answer-level and checklist-fact rating sheets. It writes the condition key
to a separately specified private path; never share that file with raters.
Use anonymous packet codes such as R1/R2, not rater names.

Example after generation is authorized and completed:

```sh
python3 research/e2_persona_policy/evaluation/prepare_rating_packets.py \
  --answers path/to/completed_answers.csv \
  --rater-code R1 \
  --output-dir path/to/private/rater_packets \
  --private-key path/to/restricted/condition_key_R1.csv \
  --seed 20261209 \
  --order-seed 20261210
```

Prepare a packet separately for each rater, using the same `--seed` to keep
answer IDs linkable and a different `--order-seed` to give each rater a
separate order. The condition key must remain with the analyst. The exact evidence passages are
included for groundedness ratings, so condition labels are hidden but a
rater may infer the condition from passage content. The reviewer must decide
whether that operational blinding is acceptable before freeze.

The CSV files in `templates/` are schemas. The preparation script fills the
rating sheets from completed answers and the frozen checklist.

The fact adjudication sheet preserves both original raters' scores and a
separate final score. Keep the two original rating packets unchanged.

## Descriptive analysis

`run_descriptive_analysis.py` takes (1) the private condition key,
(2) a final adjudicated fact score file with columns
`answer_id,fact_id,final_score,q05_d1_strict_score`, and (3) a final
answer-level score file with columns
`answer_id,final_correctness,final_groundedness`. It validates complete
eligible fact sets and computes condition summaries, query-level results,
paired descriptive differences, leave-one-cluster-out summaries, and the
pre-specified Q18/Q39/Q05/optional/RS sensitivities. It reports no p-values,
confidence intervals, or significance tests. Keep the private key and
adjudicated input files access-restricted.

Do not run the analysis until ratings and adjudication are complete and the
analysis script has been reviewed and frozen by the supervisor.

`compute_rater_agreement.py` takes the two raters' separate fact-rating and
answer-rating CSVs. It requires matching item sets, then reports exact
agreement and quadratic weighted Cohen's kappa for the ordinal 0–2 fact,
1–5 correctness, and 1–5 groundedness scores. It does not adjudicate or
combine ratings.
