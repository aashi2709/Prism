import csv
import json
from pathlib import Path
from collections import defaultdict

ROOT = Path(".")
E2 = ROOT / "research/e2_persona_policy"
DATA = ROOT / "data/curriculum"
RESULTS = (
    ROOT / "research/retrieval_evaluation/results/"
    "evidence_strategies_corrected_target_mapping/per_query_results.csv"
)

manifest_path = E2 / "archive" / "informative_sample_manifest.csv"
targets_path = (
    ROOT / "research/retrieval_evaluation/config/"
    "resolved_query_target_concepts.json"
)

with manifest_path.open(newline="", encoding="utf-8") as f:
    manifest = list(csv.DictReader(f))

targets = json.loads(targets_path.read_text(encoding="utf-8"))
chunks = json.loads((DATA / "ncert_poc_chunks.json").read_text(encoding="utf-8"))
mappings = json.loads(
    (DATA / "ncert_poc_chunk_concept_map.json").read_text(encoding="utf-8")
)

with RESULTS.open(newline="", encoding="utf-8") as f:
    result_rows = list(csv.DictReader(f))

chunk_by_id = {c["chunk_id"]: c for c in chunks}
concepts_by_chunk = {
    m["chunk_id"]: set(m["concept_ids"]) for m in mappings
}

rows_by_query_strategy = defaultdict(dict)
for row in result_rows:
    qid = f"Q{int(row['query_id']):02d}"
    rows_by_query_strategy[qid][row["strategy"]] = row

included = [r for r in manifest if r["informative"].lower() == "true"]

packet = [
    "# E2 Source Evidence Packet",
    "",
    "Generated from the corrected 40-query retrieval experiment.",
    "",
    "**Purpose:** source material for independently preparing direct and "
    "prerequisite checklists. This packet does not itself define checklist facts.",
    "",
    "**Important:** Full concept-mapped corpus passages are distinguished from "
    "passages actually selected by retrieval conditions A and C.",
    "",
    f"Eligible queries: {len(included)}",
    f"Corpus chunks: {len(chunks)}",
    "",
]

errors = []
total_target_chunks = 0
total_prereq_chunks = 0
total_a_selected = 0
total_c_selected = 0

for item in included:
    qid = item["query_id"]
    query_id_num = str(int(qid[1:]))

    if qid not in targets:
        errors.append(f"{qid}: missing target concept mapping")
        continue

    strategies = rows_by_query_strategy.get(qid, {})
    a = strategies.get("A_direct_only")
    c = strategies.get("C_combined")

    if not a or not c:
        errors.append(f"{qid}: missing A_direct_only or C_combined result")
        continue

    target_ids = set(targets[qid]["target_concept_ids"])
    prereq_ids = set(filter(None, c["prerequisite_concept_ids"].split("|")))

    a_ids = set(filter(None, a["selected_chunk_ids"].split("|")))
    c_ids = set(filter(None, c["selected_chunk_ids"].split("|")))

    relevant_chunks = []
    for chunk in chunks:
        cid = chunk["chunk_id"]
        mapped = concepts_by_chunk.get(cid, set())
        is_target = bool(mapped & target_ids)
        is_prereq = bool(mapped & prereq_ids)

        if is_target or is_prereq:
            relevant_chunks.append({
                "chunk": chunk,
                "mapped": mapped,
                "is_target": is_target,
                "is_prereq": is_prereq,
            })

    target_chunks = [x for x in relevant_chunks if x["is_target"]]
    prereq_chunks = [
        x for x in relevant_chunks
        if x["is_prereq"] and not x["is_target"]
    ]

    total_target_chunks += len(target_chunks)
    total_prereq_chunks += len(prereq_chunks)
    total_a_selected += len(a_ids)
    total_c_selected += len(c_ids)

    relevant_ids = {x["chunk"]["chunk_id"] for x in relevant_chunks}
    for selected_id in a_ids | c_ids:
        if selected_id not in chunk_by_id:
            errors.append(f"{qid}: selected chunk missing from corpus: {selected_id}")
        elif selected_id not in relevant_ids:
            errors.append(
                f"{qid}: selected chunk {selected_id} has neither target "
                "nor prerequisite concept mapping"
            )

    packet.extend([
        "",
        "---",
        "",
        f"# {qid}: {item['query']}",
        "",
        f"- Annotation source: {targets[qid]['annotation_source']}",
        f"- Expected section: {targets[qid]['expected_section']}",
        f"- Target concepts: {', '.join(sorted(target_ids))}",
        f"- Immediate prerequisite concepts: {', '.join(sorted(prereq_ids)) or 'None recorded'}",
        f"- A selected chunks: {len(a_ids)}",
        f"- C selected chunks: {len(c_ids)}",
        f"- C prerequisite passages: {c['prerequisite_passage_count']}",
        "",
        "## Corpus passages mapped to target concepts",
        "",
    ])

    if not target_chunks:
        packet.append("_No corpus chunks mapped to the target concepts._")
    for x in target_chunks:
        ch = x["chunk"]
        cid = ch["chunk_id"]
        selected = []
        if cid in a_ids:
            selected.append("A selected")
        if cid in c_ids:
            selected.append("C selected")
        if x["is_prereq"]:
            selected.append("also maps to prerequisite concept")

        packet.extend([
            f"### {cid}",
            f"- Section: {ch['section']} | {ch['section_title']}",
            f"- Source file: {ch['source_file']}",
            f"- Concept IDs: {', '.join(sorted(x['mapped']))}",
            f"- Retrieval status: {', '.join(selected) if selected else 'not selected by A or C'}",
            "",
            ch["text"],
            "",
        ])

    packet.extend([
        "## Corpus passages mapped only to prerequisite concepts",
        "",
    ])

    if not prereq_chunks:
        packet.append("_No corpus chunks mapped to the prerequisite concepts._")
    for x in prereq_chunks:
        ch = x["chunk"]
        cid = ch["chunk_id"]
        selected = []
        if cid in a_ids:
            selected.append("A selected")
        if cid in c_ids:
            selected.append("C selected")

        packet.extend([
            f"### {cid}",
            f"- Section: {ch['section']} | {ch['section_title']}",
            f"- Source file: {ch['source_file']}",
            f"- Concept IDs: {', '.join(sorted(x['mapped']))}",
            f"- Retrieval status: {', '.join(selected) if selected else 'not selected by A or C'}",
            "",
            ch["text"],
            "",
        ])

    packet.extend([
        "## Exact evidence selected by condition A: direct-only",
        "",
    ])

    if not a_ids:
        packet.append("_No chunks selected._")
    for cid in sorted(a_ids):
        ch = chunk_by_id[cid]
        packet.extend([
            f"### {cid}",
            f"- Section: {ch['section']} | {ch['section_title']}",
            f"- Concept IDs: {', '.join(sorted(concepts_by_chunk.get(cid, set())))}",
            "",
            ch["text"],
            "",
        ])

    packet.extend([
        "## Exact evidence selected by condition C: combined",
        "",
    ])

    if not c_ids:
        packet.append("_No chunks selected._")
    for cid in sorted(c_ids):
        ch = chunk_by_id[cid]
        packet.extend([
            f"### {cid}",
            f"- Section: {ch['section']} | {ch['section_title']}",
            f"- Concept IDs: {', '.join(sorted(concepts_by_chunk.get(cid, set())))}",
            "",
            ch["text"],
            "",
        ])

out = E2 / "archive" / "source_evidence_packet.md"
out.write_text("\n".join(packet), encoding="utf-8")

print("SOURCE PACKET CREATED")
print("Path:", out)
print("Eligible queries:", len(included))
print("Target-mapped passage instances:", total_target_chunks)
print("Prerequisite-only passage instances:", total_prereq_chunks)
print("A selected passage instances:", total_a_selected)
print("C selected passage instances:", total_c_selected)
print("Validation errors:", len(errors))

for error in errors:
    print("ERROR:", error)

if errors:
    raise SystemExit("FAILED: fix validation errors before using the packet.")

print("PASS: all selected chunk IDs and concept mappings validated.")
