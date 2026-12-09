#!/usr/bin/env python3
"""Generate the preregistered 22-pair PRISM E2 answer set with Ollama."""

import argparse
import csv
import hashlib
import json
import re
import string
import subprocess
import sys
import time
import unicodedata
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


ROOT = Path(__file__).resolve().parents[2]
E2 = ROOT / "research" / "e2_persona_policy"
PROMPTS = E2 / "dry_run_prompts_v1"
PROMPT_MANIFEST = PROMPTS / "prompt_manifest.csv"
TOKEN_AUDIT = E2 / "rendered_token_audit.csv"
SELECTION = E2 / "archive" / "informative_sample_manifest.csv"
MODEL = "qwen3:8b"
MODEL_DIGEST = "500a1f067a9f782620b40bee6f7b0c89e17ae61f686b92c24933e4ca4b2b8b41"
OLLAMA_VERSION = "0.40.15"
OPTIONS = {
    "temperature": 0,
    "seed": 42,
    "num_ctx": 8192,
    "num_predict": 1024,
    "top_k": 20,
    "top_p": 0.95,
    "repeat_penalty": 1,
}
MAX_ATTEMPTS = 3
INPUT_BUDGET = 7168


def sha256(data):
    if isinstance(data, Path):
        data = data.read_bytes()
    return hashlib.sha256(data).hexdigest()


def read_csv(path):
    with path.open(newline="", encoding="utf-8-sig") as stream:
        return list(csv.DictReader(stream))


def write_csv(path, fields, rows):
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def git_output(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT, text=True).strip()


def verify_freeze_tag(tag):
    try:
        freeze_commit = git_output("rev-parse", "--verify", f"refs/tags/{tag}^{{commit}}")
    except subprocess.CalledProcessError:
        raise SystemExit(f"Freeze tag does not identify a commit: {tag}")
    ancestor = subprocess.run(
        ["git", "merge-base", "--is-ancestor", freeze_commit, "HEAD"], cwd=ROOT
    )
    if ancestor.returncode != 0:
        raise SystemExit("Preflight failed: the freeze tag is not an ancestor of the current commit.")
    post_tag_changes = git_output(
        "diff", "--name-only", f"{freeze_commit}..HEAD", "--", str(E2.relative_to(ROOT))
    ).splitlines()
    # These post-freeze paths are limited to factual approval-history and
    # generation-metadata corrections; the frozen experimental protocol is unchanged.
    allowed_metadata = {
        "research/e2_persona_policy/PREREGISTRATION.md",
        "research/e2_persona_policy/DEVIATIONS.md",
        "research/e2_persona_policy/SELECTION_RECONCILIATION.md",
        "research/e2_persona_policy/generate_e2_answers.py",
    }
    if set(post_tag_changes) - allowed_metadata:
        raise SystemExit(
            "Preflight failed: committed E2 files changed after the freeze tag: "
            + ", ".join(post_tag_changes)
        )
    dirty_e2 = git_output("diff", "--name-only", "HEAD", "--", str(E2.relative_to(ROOT))).splitlines()
    if dirty_e2:
        raise SystemExit(
            "Preflight failed: tracked E2 files have uncommitted changes: "
            + ", ".join(dirty_e2)
        )
    return freeze_commit


def preflight():
    prompt_rows = read_csv(PROMPT_MANIFEST)
    token_rows = read_csv(TOKEN_AUDIT)
    selection_rows = read_csv(SELECTION)
    if len(prompt_rows) != 44 or len(token_rows) != 44:
        raise SystemExit("Preflight failed: expected 44 prompts and 44 rendered-token audit rows.")
    eligible = {row["query_id"] for row in selection_rows if row["informative"].lower() == "true"}
    if len(eligible) != 22:
        raise SystemExit(f"Preflight failed: expected 22 eligible queries; found {len(eligible)}.")
    prompt_by_key = {(r["query_id"], r["condition"]): r for r in prompt_rows}
    tokens_by_key = {(r["query_id"], r["condition"]): r for r in token_rows}
    if set(prompt_by_key) != set(tokens_by_key):
        raise SystemExit("Preflight failed: prompt manifest and token audit contain different pairs.")
    if set(qid for qid, _ in prompt_by_key) != eligible:
        raise SystemExit("Preflight failed: prompt set differs from the frozen 22-query sample.")
    prompts = {}
    for key, row in prompt_by_key.items():
        path = PROMPTS / row["prompt_file"]
        if not path.is_file():
            raise SystemExit(f"Preflight failed: missing prompt {path}.")
        prompt_bytes = path.read_bytes()
        if sha256(prompt_bytes) != row["prompt_sha256"]:
            raise SystemExit(f"Preflight failed: prompt hash mismatch for {key}.")
        audit_row = tokens_by_key[key]
        if sha256(prompt_bytes) != audit_row["prompt_sha256"]:
            raise SystemExit(f"Preflight failed: token-audit prompt hash mismatch for {key}.")
        count = int(audit_row["rendered_input_tokens"])
        if count > INPUT_BUDGET:
            raise SystemExit(f"Preflight failed: rendered input budget exceeded for {key}: {count}.")
        prompts[key] = {
            "path": path,
            "text": prompt_bytes.decode("utf-8"),
            "prompt_sha256": sha256(prompt_bytes),
            "prompt_tokens_preflight": count,
            "ordered_chunk_ids": row["ordered_chunk_ids"],
            "query": row["query"],
        }
    for qid in sorted(eligible):
        if (qid, "A") not in prompts or (qid, "C") not in prompts:
            raise SystemExit(f"Preflight failed: incomplete A/C pair for {qid}.")
    return prompts


def api_json(base_url, endpoint, payload=None, timeout=60):
    body = None if payload is None else json.dumps(payload).encode("utf-8")
    request = Request(
        base_url.rstrip("/") + endpoint,
        data=body,
        headers={"Content-Type": "application/json"} if body else {},
        method="POST" if body else "GET",
    )
    with urlopen(request, timeout=timeout) as response:
        return json.loads(response.read().decode("utf-8"))


def verify_runtime(base_url):
    version = api_json(base_url, "/api/version").get("version")
    if version != OLLAMA_VERSION:
        raise SystemExit(f"Runtime version mismatch: expected {OLLAMA_VERSION}, found {version!r}.")
    tags = api_json(base_url, "/api/tags").get("models", [])
    model = next((m for m in tags if m.get("name") == MODEL or m.get("model") == MODEL), None)
    if model is None:
        raise SystemExit(f"Required local model is not installed: {MODEL}.")
    digest = str(model.get("digest", "")).removeprefix("sha256:")
    if digest != MODEL_DIGEST:
        raise SystemExit(f"Model digest mismatch: expected {MODEL_DIGEST}, found {digest!r}.")
    return version, digest


def normalize_token(token):
    token = token.casefold()
    start, end = 0, len(token)
    while start < end and unicodedata.category(token[start]).startswith("P"):
        start += 1
    while end > start and unicodedata.category(token[end - 1]).startswith("P"):
        end -= 1
    return token[start:end]


def runaway_repetition(answer):
    tokens = [normalize_token(t) for t in re.findall(r"\S+", answer)]
    tokens = [t for t in tokens if t]
    n = len(tokens)
    for start in range(n):
        max_block = (n - start) // 3
        for size in range(8, max_block + 1):
            block = tokens[start:start + size]
            end = start + size
            repeats = 1
            while tokens[end:end + size] == block:
                repeats += 1
                end += size
            if repeats >= 3 and end == n:
                return {"tokens": block, "start_token": start, "end_token": n, "repetitions": repeats}
    return None


def classify_response(result):
    response = (result.get("response") or "").strip()
    thinking = (result.get("thinking") or "").strip()
    done_reason = str(result.get("done_reason") or "").lower()
    if not response and thinking:
        return "thinking_only_response", response
    if not response:
        return "empty_final_answer", response
    if done_reason in {"length", "limit", "max_tokens", "max_length"}:
        return "output_limit_termination", response
    repetition = runaway_repetition(response)
    if repetition:
        return "mechanical_runaway_repetition", response, repetition
    return "success", response


def append_jsonl(path, record):
    with path.open("a", encoding="utf-8") as stream:
        stream.write(json.dumps(record, ensure_ascii=False) + "\n")
        stream.flush()


def generate_one(base_url, qid, condition, prompt, attempts_path):
    failures = []
    for attempt in range(1, MAX_ATTEMPTS + 1):
        timestamp = datetime.now(timezone.utc).isoformat()
        request_payload = {
            "model": MODEL,
            "prompt": prompt["text"],
            "stream": False,
            "think": False,
            "options": OPTIONS,
        }
        try:
            result = api_json(base_url, "/api/generate", request_payload, timeout=900)
            classification = classify_response(result)
            if len(classification) == 3:
                failure, answer, repetition = classification
            else:
                failure, answer = classification
                repetition = None
            record = {
                "query_id": qid, "condition": condition, "attempt": attempt,
                "request_timestamp_utc": timestamp,
                "model": MODEL, "model_digest": MODEL_DIGEST,
                "options": OPTIONS, "prompt_sha256": prompt["prompt_sha256"],
                "prompt_tokens_preflight": prompt["prompt_tokens_preflight"],
                "prompt_eval_count": result.get("prompt_eval_count"),
                "eval_count": result.get("eval_count"),
                "done": result.get("done"), "done_reason": result.get("done_reason"),
                "failure_category": None if failure == "success" else failure,
                "runaway_repetition": repetition,
                "response": result.get("response", ""),
                "thinking": result.get("thinking", ""),
                "raw_result": result,
            }
            append_jsonl(attempts_path, record)
            if failure == "success":
                return answer, {"status": "success", "attempts": attempt}
            failures.append(failure)
        except (HTTPError, URLError, TimeoutError, OSError, json.JSONDecodeError) as exc:
            failure = "api_or_transport_failure"
            failures.append(failure)
            append_jsonl(attempts_path, {
                "query_id": qid, "condition": condition, "attempt": attempt,
                "request_timestamp_utc": timestamp,
                "model": MODEL, "model_digest": MODEL_DIGEST,
                "options": OPTIONS, "prompt_sha256": prompt["prompt_sha256"],
                "prompt_tokens_preflight": prompt["prompt_tokens_preflight"],
                "prompt_eval_count": None, "failure_category": failure,
                "error": str(exc),
            })
        time.sleep(0.5)
    return None, {"status": "failed", "attempts": MAX_ATTEMPTS, "failures": failures}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--freeze-tag", required=True,
                        help="Tag identifying the frozen protocol commit")
    parser.add_argument("--base-url", default="http://localhost:11434")
    parser.add_argument("--output-dir", type=Path)
    parser.add_argument("--preflight-only", action="store_true",
                        help="Validate prompts and settings without contacting Ollama")
    args = parser.parse_args()

    freeze_commit = verify_freeze_tag(args.freeze_tag)
    prompts = preflight()
    if args.preflight_only:
        print(f"Preflight passed for {len(prompts)} prompts and 22 complete A/C pairs; no Ollama request made.")
        return

    version, digest = verify_runtime(args.base_url)
    if digest != MODEL_DIGEST:
        raise SystemExit("Verified runtime model identity changed unexpectedly.")
    run_id = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    output_dir = args.output_dir or E2 / "results" / f"primary_generation_{run_id}"
    if output_dir.exists():
        raise SystemExit(f"Refusing to overwrite an existing generation directory: {output_dir}")
    output_dir.mkdir(parents=True)
    attempts_path = output_dir / "attempts.jsonl"
    run_metadata = {
        "run_id": run_id,
        "started_utc": datetime.now(timezone.utc).isoformat(),
        "freeze_tag": args.freeze_tag,
        "freeze_commit": freeze_commit,
        "working_commit": git_output("rev-parse", "HEAD"),
        "ollama_version": version,
        "model": MODEL,
        "model_digest": digest,
        "options": OPTIONS,
        "thinking": False,
        "prompt_manifest_sha256": sha256(PROMPT_MANIFEST),
        "rendered_token_audit_sha256": sha256(TOKEN_AUDIT),
        "attempt_limit_per_condition": MAX_ATTEMPTS,
        "input_budget": INPUT_BUDGET,
        "answers_file_sha256": None,
        "supervisor_signoff": "actual supervisor approval of the full E2 protocol, including Q18 D-02, before generation; confirmed by project owner on 2026-12-10; approval artifact retained separately and not included in repository",
    }
    (output_dir / "run_metadata.json").write_text(json.dumps(run_metadata, indent=2) + "\n", encoding="utf-8")

    successful = {}
    status_rows = []
    for qid, condition in prompts:
        answer, status = generate_one(args.base_url, qid, condition, prompts[(qid, condition)], attempts_path)
        status_rows.append({"query_id": qid, "condition": condition, **status})
        if answer is not None:
            successful[(qid, condition)] = answer
        print(f"{qid} {condition}: {status['status']} ({status['attempts']} attempt(s))", flush=True)

    complete_queries = sorted({qid for qid, _ in prompts
                               if (qid, "A") in successful and (qid, "C") in successful})
    answer_rows = []
    for qid in complete_queries:
        for condition in ("A", "C"):
            answer_rows.append({"query_id": qid, "condition": condition,
                                "query": prompts[(qid, condition)]["query"],
                                "answer_text": successful[(qid, condition)]})
    answers_path = output_dir / "primary_answers.csv"
    write_csv(answers_path, ["query_id", "condition", "query", "answer_text"], answer_rows)
    write_csv(output_dir / "condition_status.csv",
              ["query_id", "condition", "status", "attempts", "failures"],
              [{**r, "failures": "|".join(r.get("failures", []))} for r in status_rows])
    exclusions = [{"query_id": qid, "reason": "PAIR_INCOMPLETE_AFTER_THREE_ATTEMPTS"}
                  for qid in sorted({qid for qid, _ in prompts} - set(complete_queries))]
    write_csv(output_dir / "pair_exclusions.csv", ["query_id", "reason"], exclusions)
    run_metadata["finished_utc"] = datetime.now(timezone.utc).isoformat()
    run_metadata["retained_query_pairs"] = len(complete_queries)
    run_metadata["excluded_query_pairs"] = len(exclusions)
    run_metadata["answer_count"] = len(answer_rows)
    run_metadata["answers_file_sha256"] = sha256(answers_path)
    (output_dir / "run_metadata.json").write_text(json.dumps(run_metadata, indent=2) + "\n", encoding="utf-8")
    print(f"Completed {len(complete_queries)} paired queries ({len(answer_rows)} answers); excluded {len(exclusions)} pairs.")
    print(f"Run records: {output_dir}")


if __name__ == "__main__":
    main()
