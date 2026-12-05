import unittest

from app.rag.learner_aware_reranker import rerank_candidates


class TestLearnerAwareReranker(unittest.TestCase):

    def setUp(self):
        self.candidates = [
            {
                "id": "chunk-1",
                "score": 0.90,
                "payload": {
                    "concept_ids": ["A"],
                    "text": "Passage about concept A",
                },
            },
            {
                "id": "chunk-2",
                "score": 0.80,
                "payload": {
                    "concept_ids": ["B"],
                    "text": "Passage about concept B",
                },
            },
        ]

    def test_returns_requested_number_of_candidates(self):
        result = rerank_candidates(
            self.candidates,
            {"A": 0.5, "B": 0.5},
            limit=1,
        )
        self.assertEqual(len(result), 1)

    def test_preserves_original_semantic_score(self):
        result = rerank_candidates(
            self.candidates,
            {"A": 0.5, "B": 0.5},
        )
        original_scores = {
            item["id"]: item["score"] for item in self.candidates
        }
        for item in result:
            self.assertEqual(item["score"], original_scores[item["id"]])

    def test_weak_concept_receives_higher_gap_score(self):
        result = rerank_candidates(
            self.candidates,
            {"A": 0.2, "B": 0.9},
        )
        by_id = {item["id"]: item for item in result}
        self.assertGreater(
            by_id["chunk-1"]["rerank"]["mastery_gap_score"],
            by_id["chunk-2"]["rerank"]["mastery_gap_score"],
        )

    def test_unknown_mastery_is_not_treated_as_zero(self):
        result = rerank_candidates(
            self.candidates,
            {"A": 0.2},
        )
        by_id = {item["id"]: item for item in result}
        self.assertEqual(
            by_id["chunk-2"]["rerank"]["known_mastery_concepts"],
            0,
        )
        self.assertEqual(
            by_id["chunk-2"]["rerank"]["mastery_gap_score"],
            0.0,
        )

    def test_prerequisite_relevance_affects_ranking(self):
        result = rerank_candidates(
            self.candidates,
            {"A": 0.5, "B": 0.5},
            prerequisite_relevance={"B": 1.0, "A": 0.0},
        )
        self.assertEqual(result[0]["id"], "chunk-2")

    def test_multi_concept_score_uses_average_not_sum(self):
        candidates = [
            {
                "id": "single",
                "score": 0.5,
                "payload": {"concept_ids": ["A"]},
            },
            {
                "id": "multiple",
                "score": 0.5,
                "payload": {"concept_ids": ["A", "B"]},
            },
        ]

        result = rerank_candidates(
            candidates,
            {"A": 0.2, "B": 0.8},
        )
        by_id = {item["id"]: item for item in result}

        self.assertAlmostEqual(
            by_id["single"]["rerank"]["mastery_gap_score"],
            0.8,
        )
        self.assertAlmostEqual(
            by_id["multiple"]["rerank"]["mastery_gap_score"],
            0.5,
        )

    def test_rejects_invalid_mastery(self):
        with self.assertRaises(ValueError):
            rerank_candidates(self.candidates, {"A": 1.5})

    def test_rejects_invalid_limit(self):
        with self.assertRaises(ValueError):
            rerank_candidates(self.candidates, {"A": 0.5}, limit=0)


if __name__ == "__main__":
    unittest.main()
