#!/usr/bin/env python3
"""Prepare sequential, condition-label-blinded E2 rating packets.

This tool never generates answers. The correctness/fact pass is evidence-free.
Groundedness is a separate pass and can only be prepared from a locked first
pass. Its evidence text may still allow a rater to infer condition.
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
DEFAULT_CORPUS = ROOT / "data" / "curriculum" / "ncert_poc_chunks.json"
EXPECTED_CORPUS_SHA256 = "2397bcade7431c955e70054c826c1ce7db0659073d00c310dc1f91d5770f67cf"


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
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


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


def require_corpus(path):
    if not path.is_file():
        raise SystemExit(
            "Groundedness packet not created: the local corpus file is missing. "
            "Obtain the project corpus from the existing authorized project "
            "checkout or approved project data store, copy it to "
            "data/curriculum/ncert_poc_chunks.json, and verify its SHA-256 "
            "against the value in e2_nested_evidence_audit.md. Do not use a stub."
        )
    actual = sha256(path)
    if actual != EXPECTED_CORPUS_SHA256:
        raise SystemExit(
            "Groundedness packet not created: corpus SHA-256 mismatch. "
            f"Expected {EXPECTED_CORPUS_SHA256}; found {actual}."
        )
    return actual


def validate_first_pass_lock(path, key_rows):
    if not path or not path.is_file():
        raise SystemExit("Groundedness packet requires a first-pass lock record.")
    lock = json.loads(path.read_text(encoding="utf-8"))
    if lock.get("lock_type") != "PRISM_E2_FIRST_PASS_LOCK_V1" or lock.get("locked") is not True:
        raise SystemExit("Invalid first-pass lock record; groundedness pass remains unavailable.")
    for record in lock.get("locked_files", []):
        locked_file = Path(record["path"])
        if not locked_file.is_file() or sha256(locked_file) != record["sha256"]:
            raise SystemExit("A first-pass rating file changed or is missing after lock; do not issue groundedness packets.")
    locked_ids = set(lock.get("answer_ids", []))
    key_ids = {r["answer_id"] for r in key_rows}
    if locked_ids != key_ids:
        raise SystemExit("First-pass lock and private key contain different answer IDs.")
    return lock


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pass", dest="pass_name", required=True,
                        choices=("correctness", "groundedness"))
    parser.add_argument("--answers", required=True, type=Path,
                        help="CSV with query_id, condition, and answer_text columns")
    parser.add_argument("--rater-code", required=True,
                        help="Anonymous packet label such as R1 or R2; do not use a name")
    parser.add_argument("--output-dir", required=True, type=Path,
                        help="Directory shared only with the assigned rater")
    parser.add_argument("--private-key", required=True, type=Path,
                        help="Restricted analyst-only key path outside the rater folder")
    parser.add_argument("--first-pass-lock", type=Path,
                        help="Required for --pass groundedness")
    parser.add_argument("--corpus", type=Path, default=DEFAULT_CORPUS,
                        help="Local corpus path; groundedness requires the recorded SHA-256")
    parser.add_argument("--seed", type=int, default=None,
                        help="Stable ID seed; use the same value for both raters on the correctness pass")
    parser.add_argument("--order-seed", type=int, default=None,
                        help="Per-rater order seed; use different values for each rater")
    args = parser.parse_args()

    if not args.rater_code.strip() or any(c in args.rater_code for c in "/\\"):
        parser.error("--rater-code must be a short opaque label, not a person's name or path")
    out = args.output_dir.resolve()
    key_path = args.private_key.resolve()
    if key_path == out or out in key_path.parents:
        parser.error("--private-key must be stored outside the rater-visible output directory")
    rater_dir = out / args.rater_code / args.pass_name
    if rater_dir.exists() and any(rater_dir.iterdir()):
        parser.error(f"rater packet directory is not empty: {rater_dir}")

    if args.pass_name == "correctness":
        if key_path.exists():
            parser.error("private key already exists; use a new restricted path")
        if args.first_pass_lock:
            parser.error("--first-pass-lock is only used for the groundedness pass")
        id_seed = args.seed if args.seed is not None else secrets.randbits(64)
        key_rows = None
        lock = None
        corpus_hash = None
        correctness_audit_path = None
    else:
        if not key_path.is_file():
            parser.error("groundedness pass requires the private key created during the correctness pass")
        correctness_audit_path = key_path.with_name(
            f"{key_path.stem}_correctness_packet_audit.json"
        )
        if not correctness_audit_path.is_file():
            parser.error("groundedness pass requires the correctness packet audit")
        correctness_audit = json.loads(correctness_audit_path.read_text(encoding="utf-8"))
        expected_answers_hash = correctness_audit.get("answers_input_sha256")
        if not expected_answers_hash or sha256(args.answers) != expected_answers_hash:
            parser.error(
                "groundedness --answers SHA-256 must match answers_input_sha256 "
                "from the correctness packet audit"
            )
        key_rows = read_csv(key_path)
        lock = validate_first_pass_lock(args.first_pass_lock, key_rows)
        corpus_hash = require_corpus(args.corpus)
        id_seed = None
    order_seed = args.order_seed if args.order_seed is not None else secrets.randbits(64)
    order_rng = random.Random(order_seed)

    sample = {r["query_id"]: r["query"] for r in read_csv(SAMPLE)}
    evidence_rows = read_csv(MANIFEST)
    checklist_rows = [r for r in read_csv(CHECKLIST) if eligible_fact(r)]
    evidence_record = {(r["query_id"], r["condition"]): r for r in evidence_rows}
    evidence_text = {}
    if args.pass_name == "groundedness":
        chunks = json.loads(args.corpus.read_text(encoding="utf-8"))
        chunk_by_id = {r["chunk_id"]: r["text"] for r in chunks}
        for key, record in evidence_record.items():
            ids = [x for x in record["ordered_chunk_ids"].split("|") if x]
            missing = [x for x in ids if x not in chunk_by_id]
            if missing:
                raise SystemExit(f"Missing corpus passages for {key}: {missing}")
            evidence_text[key] = "\n\n".join(chunk_by_id[x] for x in ids)

    input_rows = read_csv(args.answers)
    required = {"query_id", "condition", "answer_text"}
    if not input_rows or not required.issubset(input_rows[0]):
        raise SystemExit(f"Answers CSV must contain columns: {', '.join(sorted(required))}")
    seen, pairs = set(), {}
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
        if key not in evidence_record:
            raise SystemExit(f"No approved evidence-manifest row for {qid}, {cond}")
        seen.add(key)
        pairs.setdefault(qid, set()).add(cond)
    incomplete = [qid for qid, conditions in pairs.items() if conditions != {"A", "C"}]
    if incomplete or not pairs:
        raise SystemExit(f"Only complete, nonempty query pairs may enter paired rating: {incomplete}")

    if args.pass_name == "correctness":
        id_rng = random.Random(id_seed)
        answer_id_by_key, used_ids = {}, set()
        for row in sorted(input_rows, key=lambda r: (r["query_id"].strip(), r["condition"].strip())):
            key = (row["query_id"].strip(), row["condition"].strip())
            answer_id = "E2-" + f"{id_rng.getrandbits(40):010x}".upper()
            while answer_id in used_ids:
                answer_id = "E2-" + f"{id_rng.getrandbits(40):010x}".upper()
            used_ids.add(answer_id)
            answer_id_by_key[key] = answer_id
        key_rows = [{
            "answer_id": answer_id_by_key[(r["query_id"].strip(), r["condition"].strip())],
            "query_id": r["query_id"].strip(),
            "condition": r["condition"].strip(),
            "ordered_chunk_ids": evidence_record[(r["query_id"].strip(), r["condition"].strip())]["ordered_chunk_ids"],
        } for r in input_rows]
        write_csv(key_path, ["answer_id", "query_id", "condition", "ordered_chunk_ids"], key_rows)
    else:
        answer_id_by_key = {(r["query_id"], r["condition"]): r["answer_id"] for r in key_rows}
        if set(answer_id_by_key) != seen:
            raise SystemExit("Groundedness answers do not match the locked first-pass A/C pairs.")
        if set(lock.get("answer_ids", [])) != {r["answer_id"] for r in key_rows}:
            raise SystemExit("Groundedness packet does not match the locked first-pass answer set.")

    shuffled = list(input_rows)
    order_rng.shuffle(shuffled)
    blinded_rows, fact_rows = [], []
    facts_by_query = {}
    for fact in checklist_rows:
        facts_by_query.setdefault(fact["query_id"], []).append(fact)
    for row in shuffled:
        qid, cond = row["query_id"].strip(), row["condition"].strip()
        answer_id = answer_id_by_key[(qid, cond)]
        question = row.get("query", "").strip() or sample[qid]
        if args.pass_name == "correctness":
            blinded_rows.append({
                "answer_id": answer_id, "query": question,
                "answer_text": row["answer_text"].strip(),
                "word_count": len(row["answer_text"].split()),
                "correctness_1_to_5": "", "correctness_notes": "",
            })
            for fact in facts_by_query.get(qid, []):
                fact_rows.append({
                    "answer_id": answer_id, "query": question,
                    "answer_text": row["answer_text"].strip(),
                    "category": category(fact), "fact_id": fact["fact_id"],
                    "fact_text": fact["fact"], "score_0_to_2": "",
                    "q05_d1_speed_form_only_score_0_to_2": "", "notes": "",
                })
        else:
            blinded_rows.append({
                "answer_id": answer_id, "query": question,
                "answer_text": row["answer_text"].strip(),
                "evidence_passages": evidence_text[(qid, cond)],
                "groundedness_1_to_5": "", "groundedness_notes": "",
            })

    if args.pass_name == "correctness":
        write_csv(rater_dir / "answer_ratings.csv",
                  ["answer_id", "query", "answer_text", "word_count",
                   "correctness_1_to_5", "correctness_notes"], blinded_rows)
        write_csv(rater_dir / "fact_ratings.csv",
                  ["answer_id", "query", "answer_text", "category", "fact_id",
                   "fact_text", "score_0_to_2", "q05_d1_speed_form_only_score_0_to_2", "notes"],
                  fact_rows)
    else:
        write_csv(rater_dir / "groundedness_ratings.csv",
                  ["answer_id", "query", "answer_text", "evidence_passages",
                   "groundedness_1_to_5", "groundedness_notes"], blinded_rows)

    audit_path = key_path.with_name(f"{key_path.stem}_{args.pass_name}_packet_audit.json")
    audit = {
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "pass": args.pass_name,
        "rater_code": args.rater_code,
        "id_seed": id_seed,
        "order_seed": order_seed,
        "answers_input_sha256": sha256(args.answers),
        "selection_manifest_sha256": sha256(SAMPLE),
        "evidence_manifest_sha256": sha256(MANIFEST),
        "checklist_sha256": sha256(CHECKLIST),
        "answer_count": len(input_rows),
        "complete_query_pair_count": len(pairs),
        "condition_key_path": str(key_path),
        "condition_key_sha256": sha256(key_path),
        "first_pass_lock": str(args.first_pass_lock) if args.first_pass_lock else None,
        "first_pass_lock_sha256": sha256(args.first_pass_lock) if args.first_pass_lock else None,
        "correctness_audit": str(correctness_audit_path) if correctness_audit_path else None,
        "correctness_audit_sha256": sha256(correctness_audit_path) if correctness_audit_path else None,
        "corpus_sha256": corpus_hash,
        "note": "Private analyst metadata; do not place in or share with rater packets.",
    }
    if args.pass_name == "correctness":
        audit["answer_packet_sha256"] = sha256(rater_dir / "answer_ratings.csv")
        audit["fact_packet_sha256"] = sha256(rater_dir / "fact_ratings.csv")
    else:
        audit["groundedness_packet_sha256"] = sha256(rater_dir / "groundedness_ratings.csv")
    audit_path.parent.mkdir(parents=True, exist_ok=True)
    audit_path.write_text(json.dumps(audit, indent=2) + "\n", encoding="utf-8")
    print(f"Created {args.pass_name} packet for {args.rater_code}; analyst audit is stored separately.")


if __name__ == "__main__":
    main()
