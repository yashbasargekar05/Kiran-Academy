"""Unit and route tests for RPMS candidate percentage validation.

Run from the Placement System folder with:
    python -m unittest discover -s tests -v
"""
import unittest
from unittest.mock import patch

import app as rpms_app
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


class CandidateCreateRouteTests(unittest.TestCase):
    def setUp(self):
        rpms_app.app.config.update(TESTING=True, WTF_CSRF_ENABLED=False)
        self.client = rpms_app.app.test_client()
        with self.client.session_transaction() as session:
            session["user_id"] = 1
            session["role_code"] = "ADMIN"
            session["full_name"] = "Test Administrator"

    def candidate_form(self, percentage):
        return {
            "candidate_code": "TEST001",
            "full_name": "Test Candidate",
            "email": "test@example.com",
            "mobile": "9999999999",
            "qualification": "B.Tech",
            "passing_year": "2027",
            "percentage": percentage,
        }

    @patch("app.log_activity")
    @patch("app.execute")
    def test_percentage_120_is_rejected_before_insert(self, execute_mock, _log_mock):
        response = self.client.post(
            "/candidates/new", data=self.candidate_form("120")
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Percentage must be between 0 and 100.", response.data)
        execute_mock.assert_not_called()

    @patch("app.log_activity")
    @patch("app.execute", return_value=123)
    def test_percentage_75_reaches_insert(self, execute_mock, _log_mock):
        response = self.client.post(
            "/candidates/new", data=self.candidate_form("75")
        )
        self.assertEqual(response.status_code, 302)
        execute_mock.assert_called_once()
        sql = execute_mock.call_args.args[0]
        params = execute_mock.call_args.args[1]
        self.assertIn("INSERT INTO candidates", sql)
        self.assertIn("75", params)


if __name__ == "__main__":
    unittest.main()
