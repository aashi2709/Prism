import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

GRAPH_FILES = [
    ROOT / "data/curriculum/math_prerequisites_poc.json",
    ROOT / "data/curriculum/science_prerequisites_poc.json",
]

TARGETS = [
    "MATH-C3-CONSISTENCY",
    "MATH-C3-SITUATIONAL-PROBLEMS",
    "MATH-C4-DISCRIMINANT",
    "MATH-C4-FACTORIZATION",
    "MATH-C4-QUADRATIC-FORMULA",
    "MATH-C4-ROOTS",
    "MATH-C7-DISTANCE-FORMULA",
    "MATH-C7-SECTION-FORMULA",
    "SCI-C10-ACCOMMODATION",
    "SCI-C10-DISPERSION",
    "SCI-C10-HUMAN-EYE",
    "SCI-C10-PRISM",
    "SCI-C10-VISION-DEFECTS",
    "SCI-C9-GLASS-SLAB",
    "SCI-C9-LENS-FORMULA",
    "SCI-C9-LENS-IMAGE-FORMATION",
    "SCI-C9-LENS-POWER",
    "SCI-C9-MIRROR-FORMULA",
    "SCI-C9-MIRROR-IMAGE-FORMATION",
    "SCI-C9-REFRACTIVE-INDEX",
]

edges = []

for path in GRAPH_FILES:
    with path.open(encoding="utf-8") as file:
        graph = json.load(file)

    print(f"Loaded {graph['subject']} graph: {len(graph['edges'])} edges")
    edges.extend(graph["edges"])

incoming = {}

for edge in edges:
    if edge.get("relation") != "PREREQUISITE":
        continue

    incoming.setdefault(edge["target"], []).append(edge)

print("\nEXPERIMENT 3 TARGET VALIDATION")
print("=" * 75)

missing = []

for target in TARGETS:
    prerequisites = incoming.get(target, [])

    if not prerequisites:
        missing.append(target)

    sources = [edge["source"] for edge in prerequisites]

    print(
        f"{target:38} "
        f"prerequisites={len(prerequisites)} "
        f"sources={sources}"
    )

print("\nSUMMARY")
print("=" * 75)
print(f"Target concepts: {len(TARGETS)}")
print(f"Targets with prerequisites: {len(TARGETS) - len(missing)}")
print(f"Targets without prerequisites: {len(missing)}")

if missing:
    print("\nFAILED: These targets have no incoming prerequisite edges:")
    for target in missing:
        print(f" - {target}")
    raise SystemExit(1)

print("\nPASS: All experiment targets have genuine incoming graph edges.")
