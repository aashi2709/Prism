import unittest

from research.retrieval_evaluation.metrics import (
    precision_at_k,
    recall_at_k,
    ndcg_at_k,
    concept_coverage_at_k,
    mean_pairwise_concept_redundancy,
    evaluate_ranking,
)


class TestRetrievalEvaluationMetrics(unittest.TestCase):

    def setUp(self):
        self.results = [
            {"chunk_id": "A", "concept_ids": ["X", "Y"]},
            {"chunk_id": "B", "concept_ids": ["X", "Z"]},
            {"chunk_id": "C", "concept_ids": ["W"]},
        ]
        self.relevant = {"A", "C"}

    def test_precision_at_k(self):
        self.assertAlmostEqual(
            precision_at_k(self.results, self.relevant, 3),
            2 / 3,
        )

    def test_recall_at_k(self):
        self.assertAlmostEqual(
            recall_at_k(self.results, self.relevant, 2),
            0.5,
        )

    def test_ndcg_at_k(self):
        self.assertAlmostEqual(
            ndcg_at_k(self.results, self.relevant, 3),
            (1 + 1 / 2) / (1 + 1 / 1.584962500721156),
        )

    def test_concept_coverage(self):
        self.assertAlmostEqual(
            concept_coverage_at_k(
                self.results,
                {"X", "Y", "W", "MISSING"},
                3,
            ),
            0.75,
        )

    def test_pairwise_concept_redundancy(self):
        # A vs B = 1/3, A vs C = 0, B vs C = 0
        self.assertAlmostEqual(
            mean_pairwise_concept_redundancy(self.results, 3),
            1 / 9,
        )

    def test_empty_relevant_set(self):
        self.assertEqual(recall_at_k(self.results, set(), 3), 0.0)
        self.assertEqual(
            concept_coverage_at_k(self.results, set(), 3),
            0.0,
        )

    def test_combined_metrics(self):
        metrics = evaluate_ranking(
            self.results,
            self.relevant,
            {"X", "Y", "W"},
            3,
        )
        self.assertEqual(
            set(metrics),
            {
                "precision_at_k",
                "recall_at_k",
                "ndcg_at_k",
                "concept_coverage_at_k",
                "concept_redundancy_at_k",
            },
        )


if __name__ == "__main__":
    unittest.main()
