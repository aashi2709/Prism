import unittest

from app.rag.learner_aware_reranker_v2 import (
    filter_query_aligned_candidates,
)


class TestQueryAlignmentFilter(unittest.TestCase):

    def setUp(self):
        self.candidates = [
            {
                "chunk_id": "quadratic",
                "concept_ids": ["QUADRATIC", "ROOTS"],
                "text": "Quadratic equations and roots.",
            },
            {
                "chunk_id": "linear",
                "concept_ids": ["LINEAR", "ELIMINATION"],
                "text": "Linear equation elimination.",
            },
            {
                "chunk_id": "mixed",
                "concept_ids": ["LINEAR", "FACTORIZATION"],
                "text": "A passage covering multiple concepts.",
            },
        ]

    def test_retains_relevant_passages(self):
        result = filter_query_aligned_candidates(
            self.candidates,
            {"QUADRATIC", "ROOTS"},
        )
        self.assertEqual(
            [item["chunk_id"] for item in result],
            ["quadratic"],
        )

    def test_excludes_unrelated_passages(self):
        result = filter_query_aligned_candidates(
            self.candidates,
            {"QUADRATIC"},
        )
        ids = [item["chunk_id"] for item in result]
        self.assertNotIn("linear", ids)

    def test_retains_multi_concept_passage_with_one_match(self):
        result = filter_query_aligned_candidates(
            self.candidates,
            {"FACTORIZATION"},
        )
        self.assertEqual(
            [item["chunk_id"] for item in result],
            ["mixed"],
        )

    def test_empty_relevant_set_preserves_candidates(self):
        result = filter_query_aligned_candidates(
            self.candidates,
            set(),
        )
        self.assertEqual(result, self.candidates)


if __name__ == "__main__":
    unittest.main()
