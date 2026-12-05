import unittest

from app.rag.evidence_selector import select_diverse_candidates


class TestEvidenceSelector(unittest.TestCase):

    def setUp(self):
        self.candidates = [
            {
                "chunk_id": "definition",
                "score": 0.90,
                "text": (
                    "A consistent pair of linear equations has "
                    "at least one common solution."
                ),
            },
            {
                "chunk_id": "near-duplicate",
                "score": 0.89,
                "text": (
                    "A consistent pair of linear equations has "
                    "one or more common solutions."
                ),
            },
            {
                "chunk_id": "worked-example",
                "score": 0.80,
                "text": (
                    "Plot two points for each equation and draw "
                    "the corresponding straight lines on graph paper."
                ),
            },
        ]

    def test_returns_requested_limit(self):
        result = select_diverse_candidates(self.candidates, limit=2)
        self.assertEqual(len(result), 2)

    def test_selects_relevant_first_passage(self):
        result = select_diverse_candidates(self.candidates, limit=1)
        self.assertEqual(result[0]["chunk_id"], "definition")

    def test_penalizes_near_duplicate_passage(self):
        result = select_diverse_candidates(
            self.candidates,
            limit=2,
            relevance_weight=0.75,
        )
        selected_ids = [item["chunk_id"] for item in result]

        self.assertIn("definition", selected_ids)
        self.assertIn("worked-example", selected_ids)
        self.assertNotIn("near-duplicate", selected_ids)

    def test_empty_input(self):
        self.assertEqual(select_diverse_candidates([]), [])

    def test_invalid_limit(self):
        with self.assertRaises(ValueError):
            select_diverse_candidates(self.candidates, limit=0)

    def test_invalid_weight(self):
        with self.assertRaises(ValueError):
            select_diverse_candidates(
                self.candidates,
                relevance_weight=1.5,
            )


if __name__ == "__main__":
    unittest.main()


class TestConceptAwareDiversity(unittest.TestCase):

    def test_penalizes_passages_with_identical_concepts(self):
        candidates = [
            {
                "chunk_id": "intro-1",
                "score": 0.80,
                "rerank": {"final_score": 0.80},
                "concept_ids": ["QUADRATIC", "SITUATIONAL"],
                "text": "An introductory passage about equations.",
            },
            {
                "chunk_id": "intro-2",
                "score": 0.79,
                "rerank": {"final_score": 0.79},
                "concept_ids": ["QUADRATIC", "SITUATIONAL"],
                "text": "A historical passage about ancient mathematics.",
            },
            {
                "chunk_id": "factorization",
                "score": 0.75,
                "rerank": {"final_score": 0.75},
                "concept_ids": ["FACTORIZATION", "ROOTS"],
                "text": "Solving equations through factorisation.",
            },
        ]

        result = select_diverse_candidates(
            candidates,
            limit=2,
            relevance_weight=0.75,
        )

        selected_ids = [item["chunk_id"] for item in result]

        self.assertEqual(selected_ids[0], "intro-1")
        self.assertIn("factorization", selected_ids)
        self.assertNotIn("intro-2", selected_ids)
