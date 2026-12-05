import unittest

from app.rag.learner_aware_reranker_v2 import (
    identify_query_relevant_concepts,
    rerank_candidates_v2,
)


class TestRerankerV2(unittest.TestCase):

    def setUp(self):
        self.candidates = [
            {
                "chunk_id": "relevant",
                "score": 0.90,
                "concept_ids": ["QUADRATIC"],
                "text": "Quadratic equations and roots.",
            },
            {
                "chunk_id": "unrelated",
                "score": 0.75,
                "concept_ids": ["LINEAR"],
                "text": "Linear equation elimination.",
            },
        ]

    def test_identifies_semantically_relevant_concepts(self):
        result = identify_query_relevant_concepts(
            self.candidates,
            semantic_floor_ratio=0.94,
        )
        self.assertEqual(result, {"QUADRATIC"})

    def test_unrelated_weak_concept_cannot_boost_score(self):
        result = rerank_candidates_v2(
            self.candidates,
            learner_mastery={
                "QUADRATIC": 0.9,
                "LINEAR": 0.0,
            },
            prerequisite_relevance={
                "LINEAR": 1.0,
            },
            query_relevant_concepts={"QUADRATIC"},
            limit=2,
        )

        by_id = {x["chunk_id"]: x for x in result}

        self.assertEqual(
            by_id["unrelated"]["rerank_v2"]["mastery_gap_score"],
            0.0,
        )
        self.assertEqual(
            by_id["unrelated"]["rerank_v2"]["prerequisite_score"],
            0.0,
        )

    def test_weak_relevant_concept_gets_personalization(self):
        result = rerank_candidates_v2(
            self.candidates,
            learner_mastery={"QUADRATIC": 0.2},
            query_relevant_concepts={"QUADRATIC"},
            limit=2,
        )

        self.assertGreater(
            result[0]["rerank_v2"]["mastery_gap_score"],
            0.0,
        )

    def test_unknown_mastery_remains_unknown(self):
        result = rerank_candidates_v2(
            self.candidates,
            learner_mastery={},
            query_relevant_concepts={"QUADRATIC"},
            limit=2,
        )

        relevant = next(
            x for x in result if x["chunk_id"] == "relevant"
        )

        self.assertEqual(
            relevant["rerank_v2"]["known_mastery_concepts"],
            0,
        )

    def test_scores_stay_between_zero_and_one(self):
        result = rerank_candidates_v2(
            self.candidates,
            learner_mastery={"QUADRATIC": 0.0},
            prerequisite_relevance={"QUADRATIC": 1.0},
            query_relevant_concepts={"QUADRATIC"},
            limit=2,
        )

        for item in result:
            score = item["rerank_v2"]["final_score"]
            self.assertGreaterEqual(score, 0.0)
            self.assertLessEqual(score, 1.0)

    def test_rejects_invalid_semantic_threshold(self):
        with self.assertRaises(ValueError):
            identify_query_relevant_concepts(
                self.candidates,
                semantic_floor_ratio=0,
            )


if __name__ == "__main__":
    unittest.main()
