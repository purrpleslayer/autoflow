import unittest

from app import calculate_metrics, generate_report


class TestOperationalReporting(unittest.TestCase):

    def setUp(self):
        self.jobs = [
            {
                "site": "Adelaide CBD",
                "status": "pending_assessment",
                "request_type": "quote"
            },
            {
                "site": "Adelaide CBD",
                "status": "needs_review",
                "request_type": "quote"
            },
            {
                "site": "North Adelaide",
                "status": "in_repair",
                "request_type": "booking"
            },
            {
                "site": "North Adelaide",
                "status": "completed",
                "request_type": "booking"
            },
            {
                "site": "Port Adelaide",
                "status": "cancelled",
                "request_type": "booking"
            }
        ]

    def test_empty_job_list(self):
        metrics = calculate_metrics([])

        self.assertTrue(
            all(value == 0 for value in metrics.values())
        )

    def test_total_job_count(self):
        metrics = calculate_metrics(self.jobs)

        self.assertEqual(metrics["total_jobs"], 5)

    def test_status_counts(self):
        metrics = calculate_metrics(self.jobs)

        self.assertEqual(metrics["pending_assessment"], 1)
        self.assertEqual(metrics["needs_review"], 1)
        self.assertEqual(metrics["in_repair"], 1)
        self.assertEqual(metrics["completed"], 1)
        self.assertEqual(metrics["cancelled"], 1)
        self.assertEqual(metrics["quoted"], 0)
        self.assertEqual(metrics["booked"], 0)

    def test_quotes_awaiting_assessment(self):
        metrics = calculate_metrics(self.jobs)

        self.assertEqual(
            metrics["quotes_awaiting_assessment"], 2
        )

    def test_booking_excluded_from_outstanding_quotes(self):
        jobs = [
            {
                "site": "Adelaide CBD",
                "status": "pending_assessment",
                "request_type": "booking"
            }
        ]

        metrics = calculate_metrics(jobs)

        self.assertEqual(
            metrics["quotes_awaiting_assessment"], 0
        )

    def test_multi_site_aggregation(self):
        report = generate_report(self.jobs)

        self.assertEqual(
            report["by_site"]["Adelaide CBD"]["total_jobs"], 2
        )
        self.assertEqual(
            report["by_site"]["North Adelaide"]["total_jobs"], 2
        )
        self.assertEqual(
            report["by_site"]["Port Adelaide"]["total_jobs"], 1
        )

    def test_report_summary(self):
        report = generate_report(self.jobs)

        self.assertEqual(report["summary"]["total_jobs"], 5)
        self.assertIn("generated_at", report)

    def test_empty_report(self):
        report = generate_report([])

        self.assertEqual(report["summary"]["total_jobs"], 0)
        self.assertEqual(report["by_site"], {})


if __name__ == "__main__":
    unittest.main()