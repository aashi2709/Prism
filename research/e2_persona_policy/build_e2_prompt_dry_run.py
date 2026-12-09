import csv
import hashlib
import json
from collections import defaultdict
from pathlib import Path

ROOT = Path(".")
E2 = ROOT / "research/e2_persona_policy"
MANIFEST = E2 / "e2_nested_evidence_manifest.csv"
CORPUS = ROOT / "data/curriculum/ncert_poc_chunks.json"
OUT = E2 / "dry_run_prompts_v1"

INSTRUCTION = """You are answering a school-level academic question using the supplied evidence passages.

Answer the question using only information supported by the supplied passages. Do not use outside knowledge to fill gaps. If the passages do not contain enough information to answer a part of the question, state that the supplied material does not provide enough information.

Give a clear, concise answer. Do not mention evidence IDs, passage numbers, retrieval conditions, or the experimental setup."""

def sha256_bytes(data):
    return hashlib.sha256(data).hexdigest()

def split_ids(value):
    return [x.strip() for x in (value or "").split("|") if x.strip()]

if not MANIFEST.exists() or not CORPUS.exists():
    raise SystemExit("FAIL: manifest or corpus file is missing.")

if OUT.exists():
    raise SystemExit(
        f"FAIL: output directory already exists: {OUT}\n"
        "Rename/archive it before running again. Nothing was overwritten."
    )

with MANIFEST.open(newline="", encoding="utf-8") as f:
    rows = list(csv.DictReader(f))

with CORPUS.open(encoding="utf-8") as f:
    chunks = json.load(f)

chunk_by_id = {x["chunk_id"]: x for x in chunks}

if len(chunk_by_id) != len(chunks):
    raise SystemExit("FAIL: duplicate chunk IDs in corpus.")

by_query = defaultdict(dict)

for row in rows:
    qid = row["query_id"].strip()
    condition = row["condition"].strip()

    if condition not in {"A", "C"}:
        raise SystemExit(f"FAIL: unexpected condition {condition} for {qid}")

    if condition in by_query[qid]:
        raise SystemExit(f"FAIL: duplicate {condition} row for {qid}")

    by_query[qid][condition] = row

if len(by_query) != 22:
    raise SystemExit(f"FAIL: expected 22 queries, found {len(by_query)}")

if len(rows) != 44:
    raise SystemExit(f"FAIL: expected 44 manifest rows, found {len(rows)}")

OUT.mkdir(parents=True)

metadata = []
total_passages = {"A": 0, "C": 0}

for qid in sorted(by_query):
    pair = by_query[qid]

    if set(pair) != {"A", "C"}:
        raise SystemExit(f"FAIL: incomplete A/C pair for {qid}")

    a = pair["A"]
    c = pair["C"]

    if a["query"].strip() != c["query"].strip():
        raise SystemExit(f"FAIL: query text differs between A and C: {qid}")

    a_ids = split_ids(a["ordered_chunk_ids"])
    c_ids = split_ids(c["ordered_chunk_ids"])
    a_direct = split_ids(a["direct_chunk_ids"])
    c_direct = split_ids(c["direct_chunk_ids"])
    a_prereq = split_ids(a["prerequisite_chunk_ids"])
    c_prereq = split_ids(c["prerequisite_chunk_ids"])

    if not a_ids or not c_ids:
        raise SystemExit(f"FAIL: empty evidence set for {qid}")

    if len(a_ids) != len(set(a_ids)):
        raise SystemExit(f"FAIL: duplicate A chunk IDs for {qid}")

    if len(c_ids) != len(set(c_ids)):
        raise SystemExit(f"FAIL: duplicate C chunk IDs for {qid}")

    if a_ids != a_direct:
        raise SystemExit(f"FAIL: A evidence differs from direct IDs for {qid}")

    if c_direct != a_ids:
        raise SystemExit(f"FAIL: C direct IDs differ from A for {qid}")

    if a_prereq:
        raise SystemExit(f"FAIL: A contains prerequisite IDs for {qid}")

    if c_ids[:len(a_ids)] != a_ids:
        raise SystemExit(f"FAIL: A is not an exact ordered prefix of C for {qid}")

    additions = c_ids[len(a_ids):]

    if additions != c_prereq:
        raise SystemExit(
            f"FAIL: C-only additions differ from prerequisite IDs for {qid}"
        )

    if int(a["selected_chunk_count"]) != len(a_ids):
        raise SystemExit(f"FAIL: A passage count mismatch for {qid}")

    if int(c["selected_chunk_count"]) != len(c_ids):
        raise SystemExit(f"FAIL: C passage count mismatch for {qid}")

    if int(a["prerequisite_addition_count"]) != 0:
        raise SystemExit(f"FAIL: A has nonzero prerequisite addition count: {qid}")

    if int(c["prerequisite_addition_count"]) != len(additions):
        raise SystemExit(f"FAIL: C prerequisite addition count mismatch: {qid}")

    if qid == "Q18":
        required = "NCERT-CHUNK-00029"
        if required not in additions or required in a_ids:
            raise SystemExit("FAIL: Q18 manual prerequisite override is incorrect.")

    if qid == "Q39" and "NCERT-CHUNK-00172" in c_ids:
        raise SystemExit("FAIL: Q39 exploratory chunk 00172 must remain absent.")

    for cid in c_ids:
        if cid not in chunk_by_id:
            raise SystemExit(f"FAIL: missing corpus chunk {cid} for {qid}")

    query = a["query"].strip()

    for condition, ids in (("A", a_ids), ("C", c_ids)):
        passage_blocks = []

        for index, cid in enumerate(ids, start=1):
            text = chunk_by_id[cid]["text"]
            passage_blocks.append(
                f"[EVIDENCE {index}]\n{text}"
            )

        prompt = (
            f"{INSTRUCTION}\n\n"
            f"Question:\n{query}\n\n"
            f"Evidence passages:\n\n"
            + "\n\n".join(passage_blocks)
        )

        prompt_bytes = prompt.encode("utf-8")
        filename = f"{qid}_{condition}.txt"
        (OUT / filename).write_bytes(prompt_bytes)

        metadata.append({
            "query_id": qid,
            "condition": condition,
            "query": query,
            "ordered_chunk_ids": "|".join(ids),
            "passage_count": len(ids),
            "prompt_file": filename,
            "prompt_sha256": sha256_bytes(prompt_bytes),
            "prompt_char_count": len(prompt),
            "prompt_token_count": "NOT_MEASURED",
        })

        total_passages[condition] += len(ids)

metadata_path = OUT / "prompt_manifest.csv"

with metadata_path.open("w", newline="", encoding="utf-8") as f:
    fields = list(metadata[0].keys())
    writer = csv.DictWriter(f, fieldnames=fields)
    writer.writeheader()
    writer.writerows(metadata)

readme = f"""# E2 Prompt Dry Run

Status: DRY RUN ONLY. NOT AUTHORIZED FOR GENERATION.

Prompts created: {len(metadata)}
Queries: {len(by_query)}
A passage instances: {total_passages['A']}
C passage instances: {total_passages['C']}

Manifest SHA-256: {sha256_bytes(MANIFEST.read_bytes())}
Corpus SHA-256: {sha256_bytes(CORPUS.read_bytes())}

Prompt instruction: provisional draft, pending supervisor approval.

Token counts: NOT MEASURED. Character counts are not token counts.
No Ollama endpoint was called. No model generation was performed.

The prompts preserve source chunk text and manifest order.
Condition labels and chunk IDs are stored in metadata, not inserted
into the prompt text.

Known qualifications:
- Q05: C-only chunk 00113 overlaps with direct fact D1.
- Q18: chunk 00029 is the manual C-only prerequisite override.
- Q39: P2 remains exploratory; chunk 00172 is absent.
- Q39 chunk 00168 is preserved without silent text alteration.
"""

(OUT / "README_DRY_RUN.md").write_text(readme, encoding="utf-8")

print("E2 PROMPT DRY RUN: PASS")
print("Prompt files:", len(metadata))
print("Queries:", len(by_query))
print("A passage instances:", total_passages["A"])
print("C passage instances:", total_passages["C"])
print("Output:", OUT)
print("Token counts: NOT MEASURED")
print("Ollama calls: NONE")
print("Generation: NOT PERFORMED")
