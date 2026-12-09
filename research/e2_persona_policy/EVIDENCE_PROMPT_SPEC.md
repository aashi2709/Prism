# PRISM E2 Evidence-Prompt Specification

Status: FROZEN WHEN INCLUDED IN THE E2 FREEZE TAG
Generation: the tagged protocol and its release conditions were in place, and the actual supervisor approved the full E2 protocol, including Q18 D-02, before primary answer generation. The project owner confirmed approval on 2026-12-10; the approval artifact is retained separately and is not included in this repository.

## 1. Experimental conditions

Each of the 22 retained queries has two paired conditions:

- A: direct evidence only.
- C: the complete A evidence set, followed by approved immediate-prerequisite additions.

The design tests evidence addition. It is not a fixed-token-budget comparison.

## 2. Evidence source of truth

Use only:

research/e2_persona_policy/e2_nested_evidence_manifest.csv

The manifest must be validated against its builder and audit before prompt construction.

For every query:

- Preserve ordered_chunk_ids exactly.
- Do not sort chunk IDs alphabetically.
- Do not reconstruct passage order from retrieval scores.
- A must be the direct evidence sequence.
- C must begin with the exact A sequence, unchanged.
- Append C-only prerequisite passages in their manifest order.
- Preserve the Q18 manual override exactly as documented.
- Do not add Q39 chunk 00172. Q39 P2 remains exploratory and incompletely represented.

The archived `archive/build_source_packet.py`, `archive/source_evidence_packet.md`, and `archive/informative_sample_manifest.csv` are not authorized as prompt inputs. The archived builder sorts selected IDs. Only the validated `e2_nested_evidence_manifest.csv` and the exact corpus chunks it names may be used to construct prompts.

## 3. Passage formatting

Use the same formatting in both conditions.

Each passage is presented as:

[EVIDENCE 1]
<exact corpus chunk text>

[EVIDENCE 2]
<exact corpus chunk text>

Continue sequentially.

Do not include condition names, direct/prerequisite labels, concept mappings, checklist facts, expected answers, ratings, or retrieval scores in the model prompt.

Keep chunk IDs and passage order in the separate generation metadata log.

Do not rewrite, summarise, clean, or selectively truncate source passage text. Preserve source text exactly.

## 4. Prompt wording

Use identical instruction wording for A and C. Only the evidence passage sequence may differ.

Frozen instruction wording:

"You are answering a school-level academic question using the supplied evidence passages.

Answer the question using only information supported by the supplied passages. Do not use outside knowledge to fill gaps. If the passages do not contain enough information to answer a part of the question, state that the supplied material does not provide enough information.

Give a clear, concise answer. Do not mention evidence IDs, passage numbers, retrieval conditions, or the experimental setup."

The final prompt wording must be frozen before generation.

## 5. Evidence ordering and nesting

For each query, validate:

- A has no duplicate chunk IDs.
- C has no duplicate chunk IDs.
- Every A chunk appears in C.
- A is an exact prefix of C.
- C-only passages are the approved additions.
- Passage text is loaded from the exact corpus chunk IDs in the manifest.

Any failed validation stops prompt construction.

## 6. Context length and truncation

The installed model advertises a 40960-token context window. The
frozen E2 configuration is `num_ctx=8192` and `num_predict=1024`.

The frozen generation configuration is:

- Model: `qwen3:8b`, digest
  `500a1f067a9f782620b40bee6f7b0c89e17ae61f686b92c24933e4ca4b2b8b41`
- Temperature: `0`
- Seed: `42`
- Thinking: disabled, explicitly set using `think: false`
- `num_ctx`: `8192`
- `num_predict`: `1024`
- `top_k`: `20`
- `top_p`: `0.95`
- `repeat_penalty`: `1`

The sampling parameters are explicitly specified to match the installed
model's recorded defaults. They must be passed explicitly in the generation
request. Do not rely on implicit runtime defaults.

Use concise, standard school-level academic language. Do not apply
learner-persona-specific simplification, adaptation, or personalization.

Do not silently truncate prompts or drop passages.

Before generation, measure every complete prompt using the pinned Qwen3
tokenizer. Record tokenizer repository, revision, tokenizer-file hashes,
rendering method, and token count.

The current dry-run token audit measured all 44 prompts using the pinned
fast tokenizer and a reconstruction of the installed Ollama template with
thinking disabled. The measured range was 556 to 2245 tokens. This is a
template-based preflight estimate, not a live Ollama request measurement.
For every primary request, retain the actual Ollama `prompt_eval_count`
alongside the preflight estimate and investigate discrepancies; the runtime
count is request metadata, not a replacement for the pre-generation audit.

With `num_ctx=8192` and `num_predict=1024`, use a conservative maximum
input budget of 7168 tokens. The complete rendered prompt must fit within
that input budget.

If any prompt exceeds the approved budget:

- Do not truncate or remove passages.
- Do not generate only one side of a pair.
- Stop the entire generation preflight.
- Report the affected query IDs and token counts.
- Seek a protocol decision on context size or sample revision.

The 7168-token threshold is the frozen preflight rule.

## 7. Generation metadata

For each query-condition prompt, record:

- query ID
- condition
- ordered chunk IDs
- passage count
- prompt SHA-256
- prompt token count
- model name and exact model digest
- Ollama version
- all explicit generation options
- generation timestamp
- success/failure status
- Ollama response `prompt_eval_count` for each request, where returned by
  the runtime. If the request fails before this count is returned, record
  `null` and the failure stage/reason; do not substitute the dry-run estimate.

Do not place condition labels or chunk IDs in the answer text.

## 8. Pair-level failure handling

A and C form one experimental pair.

If either condition permanently fails under the approved objective failure rules, mark the pair incomplete. Do not retain only the successful condition as a complete pair.

Retry limits, retry seed policy, failure categories, and pair exclusion rules must be approved and frozen before generation.

## 9. Known evidence qualifications

- Q05: C-only chunk 00113 contains Snell's law, which overlaps with direct fact D1. Preserve the overlap warning and include the planned sensitivity analysis.
- Q18: D-02 changes both arms. Before: A = 00035, 00034, 00029, 00036, 00037; C = 00035, 00034, 00029, 00036, 00037, 00027. After: A = 00035, 00034, 00036, 00037; C = 00035, 00034, 00036, 00037, 00029. The original decision's author and date are not recorded. The actual supervisor approved D-02 before generation, as confirmed by the project owner on 2026-12-10; the approval artifact is retained separately and is not included in this repository. Retain the Q18-omitted sensitivity and disclose the undocumented authorship/date in the paper's limitations.
- Q39: P1 is represented in C. P2 remains exploratory and incomplete because chunk 00172 is absent.
- Q39 chunk 00168 contains disclosed unrelated eye-bank text. Do not silently edit the chunk.

## 10. Authorization gate

Primary generation was conducted after this specification and its release
conditions were included in the tagged protocol and the actual supervisor
approved the full E2 protocol, including Q18 D-02. The project owner confirmed
approval on 2026-12-10; the approval artifact is retained separately and is
not included in this repository.

## Generation failure and retry policy

Apply `GENERATION_FAILURE_POLICY.md` as the controlling failure and retry
rule. Each condition has at most three total attempts, including the first.
Retries retain seed 42 and all other prompt, evidence, model, and generation
settings. Retry only for the objective failures defined in that document.
If either condition permanently fails, exclude the complete A/C query pair
from primary paired analysis. Do not average repeated generations. This
specification is frozen when included in the E2 freeze tag.
