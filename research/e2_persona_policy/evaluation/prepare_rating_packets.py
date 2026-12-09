#!/usr/bin/env python3
"""Prepare condition-label-blinded rating packets from completed E2 answers.

This utility does not generate answers. Keep the private condition key away
from raters. The supplied evidence text is included for groundedness ratings
and can allow a rater to infer condition despite hidden labels.
"""

import argparse
import csv
import hashlib
import json
import random
import secrets
from datetime import datetime, timezone
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
E2 = ROOT / "research" / "e2_persona_policy"
SAMPLE = E2 / "archive" / "informative_sample_manifest.csv"
MANIFEST = E2 / "e2_nested_evidence_manifest.csv"
CHECKLIST = E2 / "prism_e2_checklists_revised.csv"
CORPUS = ROOT / "data" / "curriculum" / "ncert_poc_chunks.json"


def read_csv(path):
    with path.open(newline="", encoding="utf-8-sig") as stream:
        return list(csv.DictReader(stream))


def write_csv(path, fieldnames, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=fieldnames, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def eligible_fact(row):
    status = row["scoring_status"]
    if row["checklist_type"] == "direct":
        return row["tier"] in {"core", "optional"} and status in {"active", "active_override"}
    return (
        row["checklist_type"] == "prerequisite"
        and row["prereq_class"] in {"AS", "RS"}
        and status in {"active", "active_override", "active_exploratory"}
    )


def category(row):
    if row["checklist_type"] == "direct":
        return "direct_core" if row["tier"] == "core" else "direct_optional"
    return row["prereq_class"]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--answers", required=True, type=Path,
                        help="CSV with query_id, condition, and answer_text columns")
    parser.add_argument("--rater-code", required=True,
                        help="Anonymous packet label such as R1 or R2; do not use a name")
    parser.add_argument("--output-dir", required=True, type=Path,
                        help="Directory shared with this rater only")
    parser.add_argument("--private-key", required=True, type=Path,
                        help="Separate private file path for condition mapping; never share it")
    parser.add_argument("--seed", type=int, default=None,
                        help="Stable ID seed; use the same seed for both raters")
    parser.add_argument("--order-seed", type=int, default=None,
                        help="Per-rater order seed; use different values for R1 and R2")
    args = parser.parse_args()

    if not args.rater_code.strip() or any(c in args.rater_code for c in "/\\"):
        parser.error("--rater-code must be a short opaque label, not a person's name or path")
    out = args.output_dir.resolve()
    key_path = args.private_key.resolve()
    if key_path == out or out in key_path.parents:
        parser.error("--private-key must be stored outside the rater-visible output directory")
    if out.exists() and any(out.iterdir()):
        parser.error(f"output directory is not empty: {out}")
    if key_path.exists():
        parser.error(f"private key already exists: {key_path}")

    seed = args.seed if args.seed is not None else secrets.randbits(64)
    order_seed = args.order_seed if args.order_seed is not None else seed
    id_rng = random.Random(seed)
    order_rng = random.Random(order_seed)
    sample = {r["query_id"]: r["query"] for r in read_csv(SAMPLE)}
    evidence_rows = read_csv(MANIFEST)
    checklist_rows = [r for r in read_csv(CHECKLIST) if eligible_fact(r)]
    chunks = json.loads(CORPUS.read_text(encoding="utf-8"))
    chunk_by_id = {r["chunk_id"]: r["text"] for r in chunks}
    evidence = {}
    for row in evidence_rows:
        ids = [x for x in row["ordered_chunk_ids"].split("|") if x]
        missing = [x for x in ids if x not in chunk_by_id]
        if missing:
            raise SystemExit(f"Missing corpus passages for {row['query_id']} {row['condition']}: {missing}")
        evidence[(row["query_id"], row["condition"])] = "\n\n".join(
            chunk_by_id[x] for x in ids
        )

    input_rows = read_csv(args.answers)
    required = {"query_id", "condition", "answer_text"}
    if not input_rows or not required.issubset(input_rows[0]):
        raise SystemExit(f"Answers CSV must contain columns: {', '.join(sorted(required))}")
    seen = set()
    pairs = {}
    for row in input_rows:
        qid, cond = row["query_id"].strip(), row["condition"].strip()
        if qid not in sample or cond not in {"A", "C"}:
            raise SystemExit(f"Unexpected query or condition: {qid}, {cond}")
        if row.get("query", "").strip() and row["query"].strip() != sample[qid]:
            raise SystemExit(f"Question text does not match archived selection record: {qid}")
        key = (qid, cond)
        if key in seen:
            raise SystemExit(f"Duplicate answer row: {qid}, {cond}")
        if not row["answer_text"].strip():
            raise SystemExit(f"Empty answer row cannot be rated: {qid}, {cond}")
        seen.add(key)
        pairs.setdefault(qid, set()).add(cond)
    incomplete = [qid for qid, conditions in pairs.items() if conditions != {"A", "C"}]
    if incomplete:
        raise SystemExit(f"Only complete query pairs may enter paired rating: {incomplete}")
    if not pairs:
        raise SystemExit("No complete query pairs found")

    answer_id_by_key = {}
    used_ids = set()
    for row in sorted(input_rows, key=lambda r: (r["query_id"].strip(), r["condition"].strip())):
        key = (row["query_id"].strip(), row["condition"].strip())
        answer_id = "E2-" + f"{id_rng.getrandbits(40):010x}".upper()
        while answer_id in used_ids:
            answer_id = "E2-" + f"{id_rng.getrandbits(40):010x}".upper()
        used_ids.add(answer_id)
        answer_id_by_key[key] = answer_id
    shuffled = list(input_rows)
    order_rng.shuffle(shuffled)
    blinded_rows, key_rows, fact_rows = [], [], []
    facts_by_query = {}
    for fact in checklist_rows:
        facts_by_query.setdefault(fact["query_id"], []).append(fact)

    for row in shuffled:
        qid, cond = row["query_id"].strip(), row["condition"].strip()
        answer_id = answer_id_by_key[(qid, cond)]
        question = row.get("query", "").strip() or sample[qid]
        blinded_rows.append({
            "answer_id": answer_id,
            "query": question,
            "answer_text": row["answer_text"].strip(),
            "evidence_passages": evidence[(qid, cond)],
            "word_count": len(row["answer_text"].split()),
            "correctness_1_to_5": "",
            "groundedness_1_to_5": "",
            "correctness_notes": "",
            "groundedness_notes": "",
        })
        key_rows.append({
            "answer_id": answer_id,
            "query_id": qid,
            "condition": cond,
            "ordered_chunk_ids": next(
                r["ordered_chunk_ids"] for r in evidence_rows
                if r["query_id"] == qid and r["condition"] == cond
            ),
        })
        for fact in facts_by_query.get(qid, []):
            fact_rows.append({
                "answer_id": answer_id,
                "query": question,
                "answer_text": row["answer_text"].strip(),
                "category": category(fact),
                "fact_id": fact["fact_id"],
                "fact_text": fact["fact"],
                "score_0_to_2": "",
                "q05_d1_speed_form_only_score_0_to_2": "" if not (qid == "Q05" and fact["fact_id"] == "D1") else "",
                "notes": "",
            })

    rater_dir = out / args.rater_code
    write_csv(rater_dir / "answer_ratings.csv",
              ["answer_id", "query", "answer_text", "evidence_passages", "word_count",
               "correctness_1_to_5", "groundedness_1_to_5", "correctness_notes", "groundedness_notes"],
              blinded_rows)
    write_csv(rater_dir / "fact_ratings.csv",
              ["answer_id", "query", "answer_text", "category", "fact_id", "fact_text", "score_0_to_2",
               "q05_d1_speed_form_only_score_0_to_2", "notes"], fact_rows)
    write_csv(key_path,
              ["answer_id", "query_id", "condition", "ordered_chunk_ids"], key_rows)
    audit = {
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "rater_code": args.rater_code,
        "randomization_seed": seed,
        "order_seed": order_seed,
        "answers_input_sha256": sha256(args.answers),
        "selection_manifest_sha256": sha256(SAMPLE),
        "evidence_manifest_sha256": sha256(MANIFEST),
        "checklist_sha256": sha256(CHECKLIST),
        "answer_count": len(blinded_rows),
        "complete_query_pair_count": len(pairs),
        "condition_key_path": str(key_path),
        "condition_key_sha256": sha256(key_path),
        "note": "Keep the condition key private. Evidence passages are included for groundedness and may permit condition inference.",
    }
    audit["answer_packet_sha256"] = sha256(rater_dir / "answer_ratings.csv")
    audit["fact_packet_sha256"] = sha256(rater_dir / "fact_ratings.csv")
    (rater_dir / "packet_audit.json").write_text(json.dumps(audit, indent=2) + "\n", encoding="utf-8")
    print(f"Created {len(blinded_rows)} blinded answer ratings and {len(fact_rows)} fact ratings for {args.rater_code}.")
    print(f"Private condition key: {key_path}")


if __name__ == "__main__":
    main()
