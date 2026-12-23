"""Unit tests for RPMS candidate percentage validation.

Run from the Placement System folder with:
    python -m unittest discover -s tests -v
"""
import unittest

from app import validate_candidate_percentage


class CandidatePercentageValidationTests(unittest.TestCase):
    def test_rejects_percentage_above_100(self):
        self.assertEqual(
            validate_candidate_percentage({"percentage": "120"}),
            "Percentage must be between 0 and 100.",
        )

    def test_accepts_75_percent(self):
        self.assertIsNone(validate_candidate_percentage({"percentage": "75"}))

    def test_accepts_zero_and_100(self):
        self.assertIsNone(validate_candidate_percentage({"percentage": "0"}))
        self.assertIsNone(validate_candidate_percentage({"percentage": "100"}))

    def test_rejects_non_numeric_value(self):
        self.assertEqual(
            validate_candidate_percentage({"percentage": "seventy-five"}),
            "Percentage must be a number between 0 and 100.",
        )

    def test_rejects_non_finite_values(self):
        self.assertEqual(
            validate_candidate_percentage({"percentage": "NaN"}),
            "Percentage must be between 0 and 100.",
        )
        self.assertEqual(
            validate_candidate_percentage({"percentage": "inf"}),
            "Percentage must be between 0 and 100.",
        )

    def test_allows_blank_optional_value(self):
        self.assertIsNone(validate_candidate_percentage({"percentage": ""}))
        self.assertIsNone(validate_candidate_percentage({"percentage": None}))


if __name__ == "__main__":
    unittest.main()
