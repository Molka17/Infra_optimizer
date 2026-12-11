"""Unit tests for the pipeline entry point and generated report."""

import json
import unittest

from infra_optimizer.config import OUTPUT_PATH
from infra_optimizer.main import main


class TestMain(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        main()

    def test_output_file_exists(self):
        self.assertTrue(OUTPUT_PATH.exists())

    def test_valid_json(self):
        with open(OUTPUT_PATH, encoding="utf-8") as file:
            data = json.load(file)
        self.assertIsInstance(data, dict)

    def test_top_level_keys(self):
        with open(OUTPUT_PATH, encoding="utf-8") as file:
            data = json.load(file)
        self.assertEqual(
            set(data.keys()),
            {"timestamp", "insights", "anomalies", "recommendations", "service_status_summary"},
        )

    def test_anomaly_fields(self):
        with open(OUTPUT_PATH, encoding="utf-8") as file:
            data = json.load(file)
        for anomaly in data["anomalies"]:
            self.assertEqual(
                set(anomaly.keys()),
                {"metric", "value", "threshold", "severity", "description"},
            )
            self.assertNotIn("record_index", anomaly)
            self.assertIn(anomaly["severity"], {"low", "medium", "high"})

    def test_recommendation_schema(self):
        with open(OUTPUT_PATH, encoding="utf-8") as file:
            data = json.load(file)
        for rec in data["recommendations"]:
            self.assertEqual(
                set(rec.keys()),
                {"id", "action", "target", "parameters", "benefit_estimate"},
            )

    def test_service_status_summary(self):
        with open(OUTPUT_PATH, encoding="utf-8") as file:
            data = json.load(file)
        summary = data["service_status_summary"]
        self.assertEqual(set(summary.keys()), {"online", "degraded", "offline"})
        for key in ("online", "degraded", "offline"):
            self.assertIsInstance(summary[key], list)

    def test_insights_keys(self):
        with open(OUTPUT_PATH, encoding="utf-8") as file:
            data = json.load(file)
        self.assertEqual(
            set(data["insights"].keys()),
            {
                "average_latency_ms",
                "max_cpu_usage",
                "max_memory_usage",
                "error_rate",
                "uptime_seconds",
            },
        )


if __name__ == "__main__":
    unittest.main()