import json
from collections import Counter
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


def calculate_metrics(jobs):
    statuses = Counter(job["status"] for job in jobs)

    return {
        "total_jobs": len(jobs),
        "needs_review": statuses["needs_review"],
        "pending_assessment": statuses["pending_assessment"],
        "quotes_awaiting_assessment": sum(
            job.get("request_type") == "quote"
            and job["status"] in {
                "needs_review", "pending_assessment"
            }
            for job in jobs
        ),
        "quoted": statuses["quoted"],
        "booked": statuses["booked"],
        "in_repair": statuses["in_repair"],
        "completed": statuses["completed"],
        "cancelled": statuses["cancelled"],
    }


def generate_report(jobs):
    sites = sorted({job["site"] for job in jobs})

    return {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "summary": calculate_metrics(jobs),
        "by_site": {
            site: calculate_metrics([
                job for job in jobs if job["site"] == site
            ])
            for site in sites
        }
    }


class ReportingHandler(BaseHTTPRequestHandler):

    def send_json(self, data, status=200):
        response = json.dumps(data).encode("utf-8")

        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(response)))
        self.end_headers()
        self.wfile.write(response)

    def do_GET(self):
        if self.path == "/health":
            self.send_json({"status": "healthy"})
        else:
            self.send_json({"error": "Not found"}, 404)

    def do_POST(self):
        if self.path != "/report":
            self.send_json({"error": "Not found"}, 404)
            return

        try:
            length = int(self.headers.get("Content-Length", 0))

            if not 0 < length <= 1_000_000:
                self.send_json({"error": "Invalid request size"}, 400)
                return

            data = json.loads(self.rfile.read(length))
            jobs = data["jobs"]

            if not isinstance(jobs, list):
                raise ValueError("jobs must be a list")

            report = generate_report(jobs)
            self.send_json(report)

        except (ValueError, KeyError, TypeError):
            self.send_json({"error": "Invalid job data"}, 400)


if __name__ == "__main__":
    server = ThreadingHTTPServer(
        ("0.0.0.0", 8000),
        ReportingHandler
    )

    print("Reporting service running on port 8000", flush=True)
    server.serve_forever()