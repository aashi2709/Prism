from neo4j import GraphDatabase

from app.core.config import settings


driver = GraphDatabase.driver(
    "bolt://localhost:7687",
    auth=("neo4j", settings.neo4j_password),
)
