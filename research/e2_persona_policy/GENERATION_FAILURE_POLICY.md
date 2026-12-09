# E2 Generation Failure, Retry, and Pair-Exclusion Policy

**Status: FROZEN WHEN INCLUDED IN THE E2 FREEZE TAG. The actual supervisor approved the full E2 protocol before primary generation, including Q18 D-02; the project owner confirmed this approval on 2026-12-10.**

## 1. Primary generation rule

The primary study retains one successful generation for each query-condition.
There are 22 planned query pairs and two conditions per query: A and C.
The planned primary dataset therefore contains up to 44 answers.

A successful answer is retained on its first successful attempt. No further
primary generation is performed for that query-condition. Multiple successful
outputs are never averaged, ranked, or selectively substituted.

## 2. Attempt limit

Each condition receives a maximum of **three total attempts**, including
the first attempt. This is not three retries after the first attempt.

Condition A and condition C have separate attempt counters. A condition that
succeeds is not generated again merely because its paired condition fails.

Every retry must use the same:
- Query and exact rendered prompt.
- Evidence passages, order, and prompt hash.
- Model identity and model digest.
- Seed: **42**.
- Sampling and generation options.
- Context and output-token limits.
- Runtime configuration.

No prompt, evidence, model, seed, or generation-setting changes are permitted
between attempts. Any necessary configuration change requires a documented
protocol deviation and supervisor review before primary generation continues.

## 3. Objective retry-eligible failures

A retry is permitted only when the attempt has an objectively identifiable
generation or delivery failure:

1. **API or transport failure:** the request fails or the response cannot be
   received or completed.
2. **Empty final answer:** the completed response contains no user-facing
   answer text.
3. **Thinking-only response:** the response contains internal thinking content
   but no user-facing final answer.
4. **Output-limit termination:** recorded response metadata indicates that
   generation stopped at the configured output-token limit before a completed
   answer was produced.
5. **Mechanical runaway repetition:** the output contains the same sequence of
   at least eight consecutive whitespace-delimited tokens repeated at least
   three times in succession, and no completed answer follows that repetition.
   For this rule, normalize each token by Unicode case-folding and removing
   leading/trailing punctuation; preserve internal punctuation. Search the
   final user-facing answer for a contiguous repeated token block of length
   eight or more appearing at least three times consecutively. Record the
   repeated block and its character/token offsets. If tokenization or the
   repetition boundary is ambiguous, do not classify it as runaway repetition
   without supervisor adjudication; retain the completed response for scoring.

The failure category and supporting response metadata or raw output must be
recorded for every failed attempt. Do not infer output-limit termination from
answer length alone.

## 4. Non-failures

The following are not grounds for retry or exclusion:

- Incorrect or partially incorrect answers.
- Unsupported claims or poor evidence use.
- Irrelevant, incomplete in substance, or low-quality answers that nevertheless
  have a completed response.
- Verbose, repetitive, or poorly written answers that do not meet the
  mechanical runaway-repetition criterion above.
- Answers that raters judge unfavourably.

These are study outcomes. Retain them for scoring.

## 5. Paired query exclusion

If either A or C has no successful output after its three total attempts,
the entire A/C query pair is excluded from the primary paired analysis.

Do not retain the successful condition as an unpaired primary observation.
Do not generate additional attempts beyond the limit. Do not replace a failed
answer with an answer from another run.

Record the query ID, condition, all attempt outcomes, failure categories,
and the reason the pair was excluded. Report the number of retained and
excluded query pairs and the resulting primary-analysis denominator.

## 6. Diagnostic reruns and probes

Same-seed reproducibility reruns and different-seed probes, if approved,
are diagnostic only. They must have separate run IDs and records and must
not enter the primary scoring dataset, replace primary answers, or be
averaged into primary results.

## 7. Required attempt log

For every attempt, retain at least:
- Query ID and condition (A or C).
- Attempt number (1, 2, or 3).
- Prompt hash and evidence-manifest identifier.
- Model name and digest.
- Seed and all generation options.
- Request timestamp and completion status.
- Failure category, if applicable.
- Raw response or error details.
- Whether the condition ultimately succeeded.
- Whether the paired query was retained or excluded.

## 8. Authorization

Primary generation was conducted only after the completed protocol was
tagged, the release conditions in `PREREGISTRATION.md` were addressed, and
the actual supervisor approved the full E2 protocol, including Q18 D-02.
Any subsequent protocol change requires a documented deviation and supervisor
review before primary generation continues.
