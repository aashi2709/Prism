from app.knowledge_graph.database import driver


def get_prerequisites(concept_id: str) -> list[dict]:
    query = """
    MATCH (prerequisite:Concept)-[:PREREQUISITE]->(concept:Concept {id: $concept_id})
    RETURN
        prerequisite.id AS id,
        prerequisite.id AS code,
        prerequisite.name AS name
    """

    with driver.session() as session:
        result = session.run(query, concept_id=concept_id)

        return [dict(record) for record in result]
