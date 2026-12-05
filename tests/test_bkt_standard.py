import unittest

from app.mastery.bkt import update_mastery as legacy_update
from app.mastery.bkt_standard import update_mastery as standard_update


class TestStandardBKT(unittest.TestCase):

    def test_correct_answer_matches_legacy(self):
        legacy = legacy_update(0.4, True)
        standard = standard_update(0.4, True)

        self.assertAlmostEqual(legacy, standard, places=10)

    def test_incorrect_answer_applies_learning_transition(self):
        mastery = 0.4

        legacy = legacy_update(mastery, False)
        standard = standard_update(mastery, False)

        self.assertGreater(standard, legacy)

    def test_incorrect_answer_matches_standard_equation(self):
        mastery = 0.4
        slip = 0.1
        guess = 0.2
        learn_rate = 0.2

        p_incorrect = (
            mastery * slip
            + (1 - mastery) * (1 - guess)
        )

        posterior = mastery * slip / p_incorrect

        expected = (
            posterior + (1 - posterior) * learn_rate
        )

        actual = standard_update(
            mastery=mastery,
            correct=False,
            learn_rate=learn_rate,
            slip=slip,
            guess=guess,
        )

        self.assertAlmostEqual(actual, expected, places=10)

    def test_mastery_stays_within_bounds(self):
        for mastery in (0.0, 0.1, 0.5, 0.9, 1.0):
            for correct in (True, False):
                result = standard_update(mastery, correct)

                self.assertGreaterEqual(result, 0.0)
                self.assertLessEqual(result, 1.0)

    def test_invalid_mastery_is_rejected(self):
        with self.assertRaises(ValueError):
            standard_update(1.5, True)

    def test_invalid_learning_rate_is_rejected(self):
        with self.assertRaises(ValueError):
            standard_update(
                mastery=0.5,
                correct=True,
                learn_rate=-0.1,
            )


if __name__ == "__main__":
    unittest.main()
