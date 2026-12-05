"""Load and validate the PRISM curriculum prerequisite DAG."""

from __future__ import annotations

import json
from collections import defaultdict, deque
from dataclasses import dataclass
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
CURRICULUM = ROOT / "data" / "curriculum"


@dataclass(frozen=True)
class Concept:
    concept_id: str
    name: str
    subject: str


@dataclass(frozen=True)
class Edge:
    source: str
    target: str
    strength: float
    evidence_type: str


@dataclass
class PrerequisiteGraph:
    concepts: dict[str, Concept]
    edges: list[Edge]
    incoming: dict[str, list[Edge]]
    outgoing: dict[str, list[Edge]]
    topological_order: list[str]
    depth: dict[str, int]

    def prerequisites(self, concept_id: str) -> list[Edge]:
        return list(self.incoming.get(concept_id, []))

    def ancestors(self, concept_id: str) -> dict[str, tuple[int, float]]:
        """
        Return ancestor_id -> (distance, strongest_path_weight).

        Distance belongs to the same path that produced the strongest
        path weight. This avoids combining the shortest distance from
        one path with the strength of another path.
        """
        result: dict[str, tuple[int, float]] = {}

        def visit(
            current: str,
            distance: int,
            path_strength: float,
        ) -> None:
            for edge in self.incoming.get(current, []):
                candidate_distance = distance + 1
                candidate_strength = path_strength * edge.strength
                previous = result.get(edge.source)

                if (
                    previous is None
                    or candidate_strength > previous[1]
                ):
                    result[edge.source] = (
                        candidate_distance,
                        candidate_strength,
                    )

                visit(
                    edge.source,
                    candidate_distance,
                    candidate_strength,
                )

        visit(concept_id, 0, 1.0)
        return result



def load_graph() -> PrerequisiteGraph:
    concept_files = [
        "math_concepts_poc.json",
        "science_concepts_poc.json",
    ]
    edge_files = [
        "math_prerequisites_poc.json",
        "science_prerequisites_poc.json",
    ]

    concepts: dict[str, Concept] = {}
    edges: list[Edge] = []

    for filename in concept_files:
        data = json.loads((CURRICULUM / filename).read_text(encoding="utf-8"))

        for item in data["concepts"]:
            concept_id = item["concept_id"]

            if concept_id in concepts:
                raise ValueError(f"Duplicate concept ID: {concept_id}")

            concepts[concept_id] = Concept(
                concept_id=concept_id,
                name=item["name"],
                subject=data["subject"],
            )

    for filename in edge_files:
        data = json.loads((CURRICULUM / filename).read_text(encoding="utf-8"))

        for item in data["edges"]:
            if item["relation"] != "PREREQUISITE":
                continue

            edge = Edge(
                source=item["source"],
                target=item["target"],
                strength=float(item["strength"]),
                evidence_type=item["evidence_type"],
            )

            if edge.source not in concepts or edge.target not in concepts:
                raise ValueError(f"Unknown concept in edge: {edge}")

            if not 0.0 <= edge.strength <= 1.0:
                raise ValueError(f"Invalid edge strength: {edge}")

            if concepts[edge.source].subject != concepts[edge.target].subject:
                raise ValueError(f"Cross-subject prerequisite edge: {edge}")

            edges.append(edge)

    incoming: dict[str, list[Edge]] = defaultdict(list)
    outgoing: dict[str, list[Edge]] = defaultdict(list)

    for edge in edges:
        incoming[edge.target].append(edge)
        outgoing[edge.source].append(edge)

    indegree = {
        node: len(incoming[node])
        for node in concepts
    }

    queue = deque(
        node for node in concepts if indegree[node] == 0
    )
    topological_order = []

    while queue:
        node = queue.popleft()
        topological_order.append(node)

        for edge in outgoing[node]:
            indegree[edge.target] -= 1
            if indegree[edge.target] == 0:
                queue.append(edge.target)

    if len(topological_order) != len(concepts):
        raise ValueError("Prerequisite graph contains a cycle")

    depth: dict[str, int] = {}

    for node in topological_order:
        depth[node] = max(
            (
                depth[edge.source] + 1
                for edge in incoming[node]
            ),
            default=0,
        )

    return PrerequisiteGraph(
        concepts=concepts,
        edges=edges,
        incoming=dict(incoming),
        outgoing=dict(outgoing),
        topological_order=topological_order,
        depth=depth,
    )


if __name__ == "__main__":
    graph = load_graph()

    print(f"Concepts: {len(graph.concepts)}")
    print(f"Edges: {len(graph.edges)}")
    print(f"Roots: {sum(not graph.prerequisites(c) for c in graph.concepts)}")
    print(f"Maximum depth: {max(graph.depth.values())}")
    print("DAG validation: passed")

    multiple = [
        (node, graph.prerequisites(node))
        for node in graph.concepts
        if len(graph.prerequisites(node)) > 1
    ]
    print(f"Multiple-prerequisite concepts: {len(multiple)}")
