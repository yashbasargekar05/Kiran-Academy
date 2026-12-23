"""Unit and route tests for RPMS candidate percentage validation.

Run from the Placement System folder with:
    python -m unittest discover -s tests -v
"""
import unittest
from datetime import date, timedelta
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


class DuplicateApplicationRouteTests(unittest.TestCase):
    def setUp(self):
        rpms_app.app.config.update(TESTING=True, WTF_CSRF_ENABLED=False)
        self.client = rpms_app.app.test_client()
        with self.client.session_transaction() as session:
            session["user_id"] = 1
            session["role_code"] = "ADMIN"
            session["full_name"] = "Test Administrator"

    def application_form(self):
        return {
            "application_code": "APP-TEST-001",
            "candidate_id": "10",
            "job_id": "20",
            "eligibility_status": "PENDING",
            "application_status": "APPLIED",
        }

    @patch("app.execute")
    @patch("app.query", return_value={"application_id": 7})
    def test_duplicate_candidate_job_pair_is_rejected(self, _query_mock, execute_mock):
        response = self.client.post("/applications/new", data=self.application_form())
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"already applied for this job", response.data)
        execute_mock.assert_not_called()

    @patch("app.log_activity")
    @patch("app.execute", return_value=99)
    @patch("app.query", return_value=None)
    def test_new_candidate_job_pair_is_inserted(self, _query_mock, execute_mock, _log_mock):
        response = self.client.post("/applications/new", data=self.application_form())
        self.assertEqual(response.status_code, 302)
        self.assertIn("INSERT INTO applications", execute_mock.call_args.args[0])


class EligibilityRouteTests(unittest.TestCase):
    def setUp(self):
        rpms_app.app.config.update(TESTING=True, WTF_CSRF_ENABLED=False)
        self.client = rpms_app.app.test_client()
        with self.client.session_transaction() as session:
            session["user_id"] = 1
            session["role_code"] = "ADMIN"
            session["full_name"] = "Test Administrator"

    @patch("app.log_activity")
    @patch("app.execute")
    @patch("app.query")
    def test_closed_job_inactive_candidate_and_expired_deadline_fail(
        self, query_mock, execute_mock, _log_mock
    ):
        query_mock.return_value = {
            "application_id": 5,
            "profile_status": "INACTIVE",
            "percentage": 80,
            "passing_year": 2027,
            "backlog_count": 0,
            "job_status": "CLOSED",
            "application_deadline": date.today() - timedelta(days=1),
            "min_percentage": 60,
            "min_passing_year": 2026,
            "max_passing_year": 2028,
            "max_backlogs": 1,
        }
        response = self.client.post("/applications/5/check-eligibility")
        self.assertEqual(response.status_code, 302)
        update_sql = execute_mock.call_args.args[0]
        update_params = execute_mock.call_args.args[1]
        self.assertIn("UPDATE applications SET eligibility_status", update_sql)
        self.assertEqual(update_params[0], "NOT_ELIGIBLE")
        self.assertIn("Candidate profile is not ACTIVE", update_params[1])
        self.assertIn("Job is not OPEN", update_params[1])
        self.assertIn("Application deadline has passed", update_params[1])

    @patch("app.log_activity")
    @patch("app.execute")
    @patch("app.query")
    def test_active_candidate_open_job_and_valid_academics_pass(
        self, query_mock, execute_mock, _log_mock
    ):
        query_mock.return_value = {
            "application_id": 6,
            "profile_status": "ACTIVE",
            "percentage": 80,
            "passing_year": 2027,
            "backlog_count": 0,
            "job_status": "OPEN",
            "application_deadline": date.today() + timedelta(days=10),
            "min_percentage": 60,
            "min_passing_year": 2026,
            "max_passing_year": 2028,
            "max_backlogs": 1,
        }
        response = self.client.post("/applications/6/check-eligibility")
        self.assertEqual(response.status_code, 302)
        self.assertEqual(execute_mock.call_args.args[1][0], "ELIGIBLE")



if __name__ == "__main__":
    unittest.main()
