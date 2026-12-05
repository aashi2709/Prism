from neo4j import GraphDatabase

from app.core.config import settings


driver = GraphDatabase.driver(
    settings.neo4j_uri,
    auth=("neo4j", settings.neo4j_password),
)
