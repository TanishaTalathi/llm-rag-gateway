# Quality gate for the Jenkins pipeline.
#
# Scrapes the app's /metrics endpoint (Prometheus text format), reads the
# rag_groundedness_score Histogram's _sum and _count, and computes the
# average groundedness score across all requests seen so far. If the
# average is below THRESHOLD, the build should not be deployed, so this
# script exits 1 and Jenkins fails the "Quality gate" stage.
#
# If no queries have been scored yet (count == 0), there's nothing to
# judge yet, so we skip the gate instead of failing the build.
import os
import sys

import requests

METRICS_URL = os.environ.get("METRICS_URL", "http://localhost:8000/metrics")
THRESHOLD = 0.5


def parse_metric(metrics_text: str, metric_name: str) -> float | None:
    """Find a single-value Prometheus metric line like:
    rag_groundedness_score_sum 12.3
    and return its value, or None if not present.
    """
    for line in metrics_text.splitlines():
        if line.startswith("#"):
            continue
        if line.startswith(metric_name + " "):
            return float(line.split()[1])
    return None


def main() -> int:
    print(f"Fetching metrics from {METRICS_URL}")
    response = requests.get(METRICS_URL, timeout=10)
    response.raise_for_status()
    metrics_text = response.text

    score_sum = parse_metric(metrics_text, "rag_groundedness_score_sum")
    score_count = parse_metric(metrics_text, "rag_groundedness_score_count")

    if score_sum is None or score_count is None:
        print("rag_groundedness_score metric not found in /metrics; skipping gate.")
        return 0

    if score_count == 0:
        print("No groundedness scores recorded yet (count=0); skipping gate.")
        return 0

    average = score_sum / score_count
    print(f"Average groundedness score: {average:.4f} (threshold: {THRESHOLD})")

    if average < THRESHOLD:
        print(f"FAIL: average groundedness {average:.4f} is below threshold {THRESHOLD}")
        return 1

    print("PASS: average groundedness meets threshold")
    return 0


if __name__ == "__main__":
    sys.exit(main())
