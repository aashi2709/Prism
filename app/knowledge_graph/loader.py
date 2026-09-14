import json
from pathlib import Path

from app.knowledge_graph.database import driver


PROJECT_ROOT = Path(__file__).resolve().parents[2]

CONCEPT_FILES = [
    PROJECT_ROOT / "data/curriculum/math_concepts_poc.json",
    PROJECT_ROOT / "data/curriculum/science_concepts_poc.json",
]

PREREQUISITE_FILES = [
    PROJECT_ROOT / "data/curriculum/math_prerequisites_poc.json",
    PROJECT_ROOT / "data/curriculum/science_prerequisites_poc.json",
]


def load_json(path: Path) -> dict:
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def load_concepts() -> None:
    query = """
    MERGE (c:Concept {id: $concept_id})
    SET
        c.name = $name,
        c.subject = $subject,
        c.description = $description,
        c.cbse_topic = $cbse_topic,
        c.ncert_chapter = $ncert_chapter,
        c.ncert_sections = $ncert_sections,
        c.academic_year = $academic_year
    """

    with driver.session() as session:
        for path in CONCEPT_FILES:
            data = load_json(path)

            for concept in data["concepts"]:
                session.run(
                    query,
                    concept_id=concept["concept_id"],
                    name=concept["name"],
                    subject=data["subject"],
                    description=concept["description"],
                    cbse_topic=concept["cbse_topic"],
                    ncert_chapter=concept["ncert_chapter"],
                    ncert_sections=concept["ncert_sections"],
                    academic_year=data["academic_year"],
                )


def load_prerequisites() -> None:
    query = """
    MATCH (source:Concept {id: $source})
    MATCH (target:Concept {id: $target})
    MERGE (source)-[r:PREREQUISITE]->(target)
    SET
        r.strength = $strength,
        r.evidence_type = $evidence_type,
        r.evidence = $evidence
    """

    with driver.session() as session:
        for path in PREREQUISITE_FILES:
            data = load_json(path)

            for edge in data["edges"]:
                session.run(
                    query,
                    source=edge["source"],
                    target=edge["target"],
                    strength=edge["strength"],
                    evidence_type=edge["evidence_type"],
                    evidence=edge["evidence"],
                )


def load_curriculum() -> None:
    load_concepts()
    load_prerequisites()


if __name__ == "__main__":
    load_curriculum()
    print("Curriculum loaded into Neo4j.")
