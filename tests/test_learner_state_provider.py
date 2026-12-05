import unittest

from app.rag.learner_state_provider import (
    build_prerequisite_relevance,
    filter_assessed_mastery,
)


class TestPrerequisiteRelevance(unittest.TestCase):

    def setUp(self):
        self.concepts = ["A", "B", "C"]
        self.mastery = {
            "A": 0.40,
            "B": 0.80,
            "C": 0.50,
        }

        self.graph = {
            "A": [{"code": "B", "strength": 0.90}],
            "B": [],
            "C": [{"code": "B", "strength": 0.50}],
        }

        self.lookup = lambda code: self.graph.get(code, [])

    def test_weak_dependent_increases_prerequisite_relevance(self):
        result = build_prerequisite_relevance(
            self.concepts, self.mastery, self.lookup
        )
        self.assertAlmostEqual(result["B"], 0.54)

    def test_unknown_mastery_is_excluded(self):
        result = build_prerequisite_relevance(
            self.concepts, {"A": 0.40}, self.lookup
        )
        self.assertAlmostEqual(result["B"], 0.54)

    def test_only_candidate_prerequisites_are_scored(self):
        graph = {
            "A": [{"code": "OUTSIDE", "strength": 1.0}],
        }

        result = build_prerequisite_relevance(
            ["A"],
            {"A": 0.20},
            lambda code: graph.get(code, []),
        )
        self.assertEqual(result, {"A": 0.0})

    def test_no_known_mastery_produces_zero_relevance(self):
        result = build_prerequisite_relevance(
            self.concepts, {}, self.lookup
        )
        self.assertEqual(result, {"A": 0.0, "B": 0.0, "C": 0.0})

    def test_invalid_mastery_is_rejected(self):
        with self.assertRaises(ValueError):
            build_prerequisite_relevance(
                ["A"], {"A": 1.5}, self.lookup
            )

    def test_invalid_edge_strength_is_rejected(self):
        with self.assertRaises(ValueError):
            build_prerequisite_relevance(
                ["A", "B"],
                {"A": 0.2},
                lambda code: [{"code": "B", "strength": 1.5}],
            )


class TestVerifiedMastery(unittest.TestCase):

    def test_excludes_unassessed_initialized_zeroes(self):
        result = filter_assessed_mastery(
            {"A": 0.0, "B": 0.9, "C": 0.5},
            {"A": 0, "B": 3, "C": 1},
        )
        self.assertEqual(result, {"B": 0.9, "C": 0.5})

    def test_retains_assessed_zero_mastery(self):
        result = filter_assessed_mastery(
            {"A": 0.0},
            {"A": 2},
        )
        self.assertEqual(result, {"A": 0.0})

    def test_missing_attempt_count_is_unverified(self):
        result = filter_assessed_mastery(
            {"A": 0.7},
            {},
        )
        self.assertEqual(result, {})


if __name__ == "__main__":
    unittest.main()
