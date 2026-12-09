# E2 rating and analysis support (draft)

These tools prepare rating materials and summarize adjudicated ratings. They
do not call Ollama or generate answers. They are preparatory and do not
authorize freezing the protocol or collecting ratings.

## Prepare blinded packets

`prepare_rating_packets.py` accepts a completed answer CSV with columns
`query_id`, `condition` (`A` or `C`), and `answer_text` (optional `query`).
It requires complete A/C pairs, allows already-excluded complete pairs to be
absent, shuffles answer order, creates opaque answer IDs, and writes
evidence-free correctness and checklist-fact sheets. It writes the condition
key and packet audit to analyst-only paths; never share those files with
raters. Use anonymous packet codes such as R1/R2, not rater names.

Example after generation is authorized and completed:

```sh
python3 research/e2_persona_policy/evaluation/prepare_rating_packets.py \
  --pass correctness \
  --answers path/to/completed_answers.csv \
  --rater-code R1 \
  --output-dir path/to/private/rater_packets \
  --private-key path/to/restricted/condition_key_R1.csv \
  --seed 20261209 \
  --order-seed 20261210
```

Prepare the correctness pass separately for each rater, using the same
`--seed` to keep answer IDs linkable and a different `--order-seed` for each
rater. After both raters complete correctness and fact scoring, run
`lock_first_pass.py` on their sheets. The script checks completeness and
stores file hashes in a restricted lock record. Only then prepare the
groundedness pass with `--pass groundedness --first-pass-lock PATH --corpus PATH`;
it creates a separate sheet with the evidence passages. The corpus must match
the exact SHA-256 recorded in `e2_nested_evidence_audit.md`:
`2397bcade7431c955e70054c826c1ce7db0659073d00c310dc1f91d5770f67cf`.

The corpus file `data/curriculum/ncert_poc_chunks.json` is intentionally
ignored by Git and may not be present in a fresh clone. Obtain it from the
existing authorized project checkout or approved project data store, copy it
to that exact path, and verify its SHA-256 before groundedness packet
preparation. Do not use a stub. Do not commit the corpus or a passage extract
unless its license has been checked and permits redistribution. The packet
script refuses to create groundedness sheets when the file is missing or its
hash differs. The correctness/fact pass does not need the corpus.

The groundedness pass uses the same analyst-only condition key created for
that rater's correctness packet. Keep each rater's private key, audit, and
lock record outside the shared packet directory; only the groundedness CSV
is delivered to that rater.

Before preparing groundedness sheets, the tool also requires the supplied
`--answers` file to have the same SHA-256 as `answers_input_sha256` in that
rater's correctness packet audit. The groundedness packet audit records both
the correctness-audit hash and the first-pass lock file hash.

Groundedness evidence may still reveal condition through passage content or
length. Record this residual inference risk as a limitation. The packet audit,
condition key, seeds, and lock record must stay outside every rater folder.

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

`compute_rater_agreement.py` takes separate fact, correctness, and
groundedness files for both raters. It requires matching item sets, then
reports exact agreement and quadratic weighted Cohen's kappa for the ordinal
0–2 fact, 1–5 correctness, and 1–5 groundedness scores. It does not
adjudicate or combine ratings.

The synthetic end-to-end test in `tests/` checks the tooling pipeline: packet
creation, first-pass locking, hash guards, agreement calculations, and
descriptive summaries on toy data. It does not validate the rating design.
Run it with `python3 -m unittest discover -s research/e2_persona_policy/evaluation/tests -v`.

Use `RATER_RECORD_TEMPLATE.md` to prepare the restricted rater record. The
template records role, qualifications, independence, and exposure to C
outputs and selection logic. Raters need not be selected for protocol freeze
or answer generation. Complete and date the private record before issuing
any rating packets. Keep names and the completed record private.

`../generate_e2_answers.py` executes the frozen 44-prompt set with the
recorded Ollama model and settings. It validates prompt hashes and the
rendered-token budget before calling the local endpoint, verifies runtime
version/model digest, records every attempt and `prompt_eval_count`, enforces
the retry policy, and excludes incomplete A/C pairs from the primary CSV.
Generated outputs and run logs are local-only and ignored by Git.
