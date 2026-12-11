# PRISM E2 Descriptive Analysis: Retrospective Provenance Record

**Record date:** 2026-12-11  
**Study:** PRISM E2, 22-query descriptive pilot  
**Analysis script:** `evaluation/run_descriptive_analysis.py`

## 1. Purpose

This record documents the available provenance evidence for the
descriptive analysis outputs. It was prepared retrospectively because
the original shell invocation and a contemporaneous execution log
could not be recovered.

It distinguishes verified file-integrity and analysis evidence from
the unresolved linkage between the original execution and its exact
input files.

## 2. Analysis implementation

The analysis was implemented in:

`research/e2_persona_policy/evaluation/run_descriptive_analysis.py`

Recorded script SHA-256:

`25c6308cd51deb6ec44941ca00d6e03052370e169014e0ff17b0e4c69bcc0913`

The script's command-line interface requires:
- a private answer-to-query/condition key;
- a final adjudicated fact-score CSV;
- a final answer-score CSV;
- an output directory.

The fact-score input is expected to contain `answer_id`, `fact_id`,
`final_score`, and `q05_d1_strict_score`. The script validates score
completeness, eligibility, answer mappings, and answer-level ratings.

The script was committed in commit `da30767` on 2026-12-11.
The later methods and reporting clarifications were committed in
`c16d6c9` and `ad6bcf9`.

## 3. Frozen checklist

The frozen E2 checklist CSV has recorded SHA-256:

`1505216c8935253f5d76d6ec00bbc2e146f744a9ef4d9632422de41b5b6008fa`

The analysis script defaults to this checklist unless an alternative
path is explicitly supplied.

## 4. Available timestamp evidence

The following filesystem modification times were observed:

| Artifact | Recorded modification time |
|---|---|
| Analysis script | 2026-12-11 14:33:20 |
| Final answer-score file | 2026-12-11 13:56:13 |
| Initial eight descriptive output CSVs | 2026-12-11 14:35:13 |
| R5 macro summary CSV | 2026-12-11 15:44:06 |

The private fact-rating materials include earlier files modified on
2026-12-10 and a later consolidated adjudication file modified at
14:46:22 on 2026-12-10.

The earlier candidate files do not establish the exact fact-score
input used by the analysis:
- One earlier adjudication file has a `final_score` column, but its
  inspected first row had that field blank.
- The completed third-rater file contains `score_0_to_2`, rather than
  the `final_score` field required by the analysis script.
- The later consolidated adjudication file contains populated
  `final_score` values and the expected schema, but its recorded
  modification time is later than the initial output files' creation
  time.

Filesystem timestamps are supporting evidence only. They do not prove
which file was passed to a process or whether a file was subsequently
copied, replaced, or restored.

## 5. Unresolved execution provenance

The original command used to execute the analysis was not recovered
from the available shell history.

No contemporaneous execution log was identified that records all
input paths, input hashes, command-line arguments, and output paths.

Consequently, the exact fact-score input used to generate the original
descriptive outputs cannot be independently established from the
available evidence. The exact original input-to-output linkage remains
unverified.

This record does not infer or invent the missing command or claim that
a particular candidate fact-score file was used.

## 6. Output integrity and subsequent verification

The descriptive output directory contains nine CSV files:

- `answer_level_summary.csv`
- `answer_rating_sensitivity.csv`
- `cluster_summary.csv`
- `condition_summary.csv`
- `leave_one_cluster_out.csv`
- `paired_query_differences.csv`
- `query_summary.csv`
- `sensitivity_summary.csv`
- `r5_macro_summary.csv`

The output checksum manifest was updated to include all nine files.
The user ran checksum verification and all nine files passed.

The derived summaries were also independently recomputed and checked
against the reported tables. These checks support the integrity and
internal consistency of the available outputs; they do not resolve
the missing original input-to-output linkage.

The R5 macro summary was added after the initial eight outputs and is
identified separately by its later recorded modification time.

## 7. Privacy and reproducibility

Private condition mappings, raw rater data, and adjudication materials
remain restricted and are not reproduced in this record.

For a fully reproducible future execution, retain a run manifest
containing:
- the exact command and arguments;
- SHA-256 hashes of every input file;
- the analysis script commit and SHA-256;
- the checklist hash;
- the output file list and SHA-256 hashes;
- the execution timestamp and software environment.

Do not overwrite the existing results when creating a future
reproducibility run. Use a new output directory and preserve the
original outputs.

## 8. Interpretation

The analysis outputs are checksum-verified and their derived summaries
have been checked. However, because the original fact-score input and
execution command cannot be established conclusively, the original
run's complete computational provenance is not fully reproducible
from the surviving records.

This limitation should be disclosed in research documentation and
should not be silently resolved by assuming which candidate file was
used.
