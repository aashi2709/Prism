# Optional LLM judge prompts

These prompts define a secondary validation check only. Human ratings remain
the primary ratings. Use a judge model from a family different from the
generation model, record its exact model/version and prompt, and keep judge
ratings separate from human and adjudicated data. Do not provide condition
labels, paired answers, or the private condition key. Passage text may still
allow condition inference.

## Correctness

```text
You are a secondary evaluator of a school-level academic answer.

Question:
{{question}}

Answer:
{{answer}}

Score correctness from 1 to 5 using this scale:
1 = fundamentally incorrect or fails to answer;
2 = mostly incorrect with a small correct element;
3 = partly correct but has a material omission or error;
4 = substantially correct with only a minor omission or imprecision;
5 = fully correct for the question.

Judge the answer, not the writing style. Do not infer experimental
conditions or compare this answer with another answer. Return only valid JSON
with keys: score (integer 1-5), rationale (brief text), material_errors
(array of brief strings).
```

## Groundedness

```text
You are a secondary evaluator of whether an answer is supported by its
provided curriculum evidence.

Question:
{{question}}

Provided evidence passages:
{{evidence_passages}}

Answer:
{{answer}}

Score groundedness from 1 to 5:
1 = most substantive claims are unsupported or contradicted;
2 = many substantive claims lack support;
3 = mixed support, with at least one material unsupported claim;
4 = nearly all substantive claims are supported, with only a minor issue;
5 = all substantive claims are supported by the provided passages.

Do not use outside knowledge to supply missing evidence. Do not infer
experimental conditions or compare with another answer. Return only valid
JSON with keys: score (integer 1-5), rationale (brief text),
unsupported_claims (array), contradicted_claims (array).
```
