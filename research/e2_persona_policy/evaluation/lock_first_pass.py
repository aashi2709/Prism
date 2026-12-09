#!/usr/bin/env python3
"""Validate and lock both raters' correctness/fact pass before groundedness."""

import argparse
import csv
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path


def read_csv(path):
    with path.open(newline="", encoding="utf-8-sig") as stream:
        return list(csv.DictReader(stream))


def sha256(path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def validate_answer_ratings(path):
    rows = read_csv(path)
    if not rows:
        raise SystemExit(f"No answer ratings in {path}")
    ids, by_id = set(), {}
    for row in rows:
        if "condition" in row or "evidence_passages" in row:
            raise SystemExit(f"Correctness pass must not reveal condition or evidence: {path}")
        answer_id = row["answer_id"]
        if answer_id in ids:
            raise SystemExit(f"Duplicate answer ID in {path}: {answer_id}")
        ids.add(answer_id)
        try:
            score = int(row["correctness_1_to_5"])
        except (KeyError, ValueError):
            raise SystemExit(f"Missing correctness score for {answer_id} in {path}")
        if score not in {1, 2, 3, 4, 5}:
            raise SystemExit(f"Out-of-range correctness score for {answer_id} in {path}")
        by_id[answer_id] = row.get("query", "")
    return ids, by_id


def validate_fact_ratings(path):
    rows = read_csv(path)
    if not rows:
        raise SystemExit(f"No fact ratings in {path}")
    scores, answer_ids = {}, set()
    for row in rows:
        if "condition" in row or "evidence_passages" in row:
            raise SystemExit(f"Fact pass must not reveal condition or evidence: {path}")
        key = (row["answer_id"], row["fact_id"])
        if key in scores:
            raise SystemExit(f"Duplicate fact rating {key} in {path}")
        try:
            score = int(row["score_0_to_2"])
        except (KeyError, ValueError):
            raise SystemExit(f"Missing fact score for {key} in {path}")
        if score not in {0, 1, 2}:
            raise SystemExit(f"Out-of-range fact score for {key} in {path}")
        strict = row.get("q05_d1_speed_form_only_score_0_to_2", "").strip()
        if row.get("query") == "What is the refractive index?" and row.get("fact_id") == "D1":
            if strict not in {"0", "1", "2"}:
                raise SystemExit(f"Missing strict Q05 D1 score for {key} in {path}")
        elif strict:
            raise SystemExit(f"Strict Q05 D1 score is filled on a different fact: {key} in {path}")
        scores[key] = score
        answer_ids.add(row["answer_id"])
    return scores, answer_ids


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--r1-answer", required=True, type=Path)
    parser.add_argument("--r1-fact", required=True, type=Path)
    parser.add_argument("--r2-answer", required=True, type=Path)
    parser.add_argument("--r2-fact", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path,
                        help="Restricted analyst-only lock JSON path")
    args = parser.parse_args()
    if args.output.exists():
        parser.error(f"lock file already exists: {args.output}")

    r1_answers, r1_questions = validate_answer_ratings(args.r1_answer)
    r2_answers, r2_questions = validate_answer_ratings(args.r2_answer)
    if r1_answers != r2_answers or r1_questions != r2_questions:
        raise SystemExit("The two correctness passes do not contain the same answer IDs and questions.")
    r1_facts, r1_fact_answers = validate_fact_ratings(args.r1_fact)
    r2_facts, r2_fact_answers = validate_fact_ratings(args.r2_fact)
    if r1_fact_answers != r1_answers or r2_fact_answers != r2_answers:
        raise SystemExit("The fact and answer sheets do not contain matching answer IDs.")
    if set(r1_facts) != set(r2_facts):
        raise SystemExit("The two raters' fact sheets do not contain identical answer/fact items.")

    answer_ids = sorted(r1_answers)
    lock = {
        "lock_type": "PRISM_E2_FIRST_PASS_LOCK_V1",
        "locked": True,
        "locked_utc": datetime.now(timezone.utc).isoformat(),
        "answer_ids": answer_ids,
        "answer_count": len(answer_ids),
        "fact_rating_item_count_per_rater": len(r1_facts),
        "locked_files": [
            {"rater_code": "R1", "kind": "answer", "path": str(args.r1_answer.resolve()), "sha256": sha256(args.r1_answer)},
            {"rater_code": "R1", "kind": "fact", "path": str(args.r1_fact.resolve()), "sha256": sha256(args.r1_fact)},
            {"rater_code": "R2", "kind": "answer", "path": str(args.r2_answer.resolve()), "sha256": sha256(args.r2_answer)},
            {"rater_code": "R2", "kind": "fact", "path": str(args.r2_fact.resolve()), "sha256": sha256(args.r2_fact)},
        ],
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(lock, indent=2) + "\n", encoding="utf-8")
    print(f"Locked the evidence-free first pass for {len(answer_ids)} answers; groundedness may now be prepared.")


if __name__ == "__main__":
    main()
