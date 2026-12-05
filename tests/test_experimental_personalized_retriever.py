import unittest
from unittest.mock import patch
import uuid

from app.rag.experimental_personalized_retriever import (
    retrieve_experimentally_for_learner,
)


class TestExperimentalPersonalizedRetriever(unittest.TestCase):

    def setUp(self):
        self.user_id = uuid.uuid4()

        self.candidates = [
            {
                "chunk_id": "A",
                "score": 0.90,
                "concept_ids": ["C1"],
                "text": "An explanation of concept one.",
            },
            {
                "chunk_id": "B",
                "score": 0.85,
                "concept_ids": ["C2"],
                "text": "A different explanation of concept two.",
            },
        ]

        self.state = {
            "mastery": {"C1": 0.30, "C2": 0.80},
            "attempt_counts": {"C1": 3, "C2": 5},
            "prerequisite_relevance": {"C1": 0.0, "C2": 0.5},
        }

    @patch(
        "app.rag.experimental_personalized_retriever."
        "get_learner_retrieval_state"
    )
    @patch(
        "app.rag.experimental_personalized_retriever.retrieve"
    )
    def test_runs_complete_retrieval_pipeline(
        self, mock_retrieve, mock_state
    ):
        mock_retrieve.return_value = self.candidates
        mock_state.return_value = self.state

        result = retrieve_experimentally_for_learner(
            query="Explain the concepts.",
            user_id=self.user_id,
            limit=2,
            candidate_limit=10,
        )

        self.assertEqual(len(result), 2)
        self.assertIn("rerank", result[0])
        self.assertIn("selection", result[0])

        mock_retrieve.assert_called_once_with(
            "Explain the concepts.",
            limit=10,
        )

        mock_state.assert_called_once_with(
            user_id=self.user_id,
            concept_ids=["C1", "C2"],
        )

    @patch(
        "app.rag.experimental_personalized_retriever."
        "get_learner_retrieval_state"
    )
    @patch(
        "app.rag.experimental_personalized_retriever.retrieve"
    )
    def test_empty_candidates_skip_learner_state_query(
        self, mock_retrieve, mock_state
    ):
        mock_retrieve.return_value = []

        result = retrieve_experimentally_for_learner(
            "Test query",
            self.user_id,
        )

        self.assertEqual(result, [])
        mock_state.assert_not_called()

    def test_rejects_invalid_limit(self):
        with self.assertRaises(ValueError):
            retrieve_experimentally_for_learner(
                "Test",
                self.user_id,
                limit=0,
            )

    def test_rejects_candidate_pool_smaller_than_limit(self):
        with self.assertRaises(ValueError):
            retrieve_experimentally_for_learner(
                "Test",
                self.user_id,
                limit=5,
                candidate_limit=3,
            )


if __name__ == "__main__":
    unittest.main()
