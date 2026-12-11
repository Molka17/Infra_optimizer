"""Audit tests for anomaly episode tracking and recommendation generation."""

import unittest

from infra_optimizer.nodes.anomaly_detection import (
    determine_severity,
    detect_all_anomalies,
)
from infra_optimizer.nodes.recommendation import generate_recommendations


CPU_THRESHOLD = 90
MEMORY_THRESHOLD = 85


def cpu_record(value, timestamp="t"):
    return {
        "timestamp": timestamp,
        "cpu_usage": value,
        "memory_usage": 50,
        "latency_ms": 100,
        "disk_usage": 50,
        "error_rate": 0.0,
        "temperature_celsius": 50,
    }


def memory_record(value, timestamp="t"):
    return {
        "timestamp": timestamp,
        "cpu_usage": 50,
        "memory_usage": value,
        "latency_ms": 100,
        "disk_usage": 50,
        "error_rate": 0.0,
        "temperature_celsius": 50,
    }


def make_anomaly(metric, value, threshold, record_index):
    return {
        "metric": metric,
        "value": value,
        "threshold": threshold,
        "severity": determine_severity(value, threshold),
        "description": "exceeds",
        "record_index": record_index,
    }


class TestEpisodeTracking(unittest.TestCase):
    def test_three_consecutive_cpu_anomalies_one_recommendation(self):
        data = [cpu_record(95) for _ in range(3)]
        anomalies = []
        for i in range(3):
            anomalies.append(make_anomaly("cpu_usage", 95, CPU_THRESHOLD, i))
        recs = generate_recommendations(data, anomalies)
        self.assertEqual(len(recs), 1)

    def test_cpu_anomaly_normal_new_cpu_anomaly_two_recommendations(self):
        data = [cpu_record(95), cpu_record(50), cpu_record(95)]
        anomalies = [
            make_anomaly("cpu_usage", 95, CPU_THRESHOLD, 0),
            make_anomaly("cpu_usage", 95, CPU_THRESHOLD, 2),
        ]
        recs = generate_recommendations(data, anomalies)
        self.assertEqual(len(recs), 2)

    def test_cpu_and_memory_tracked_independently(self):
        data = [cpu_record(95), memory_record(90)]
        anomalies = [
            make_anomaly("cpu_usage", 95, CPU_THRESHOLD, 0),
            make_anomaly("memory_usage", 90, MEMORY_THRESHOLD, 1),
        ]
        recs = generate_recommendations(data, anomalies)
        self.assertEqual(len(recs), 2)

    def test_empty_input(self):
        self.assertEqual(detect_all_anomalies([]), [])
        self.assertEqual(generate_recommendations([], []), [])

    def test_unknown_metric(self):
        data = [cpu_record(95)]
        anomalies = [
            make_anomaly("cpu_usage", 95, CPU_THRESHOLD, 0),
            make_anomaly("unknown_metric", 1, 0, 0),
        ]
        recs = generate_recommendations(data, anomalies)
        self.assertEqual(len(recs), 1)
        self.assertEqual(recs[0]["target"], "CPU")

    def test_recommendation_ids_unique_and_sequential(self):
        data = [
            {"timestamp": "t0", "cpu_usage": 95, "memory_usage": 90, "latency_ms": 100,
             "disk_usage": 50, "error_rate": 0.0, "temperature_celsius": 50},
            {"timestamp": "t1", "cpu_usage": 50, "memory_usage": 50, "latency_ms": 100,
             "disk_usage": 50, "error_rate": 0.0, "temperature_celsius": 50},
            {"timestamp": "t2", "cpu_usage": 95, "memory_usage": 90, "latency_ms": 100,
             "disk_usage": 50, "error_rate": 0.0, "temperature_celsius": 50},
        ]
        anomalies = [
            make_anomaly("cpu_usage", 95, CPU_THRESHOLD, 0),
            make_anomaly("memory_usage", 90, MEMORY_THRESHOLD, 0),
            make_anomaly("cpu_usage", 95, CPU_THRESHOLD, 2),
            make_anomaly("memory_usage", 90, MEMORY_THRESHOLD, 2),
        ]
        recs = generate_recommendations(data, anomalies)
        ids = [r["id"] for r in recs]
        self.assertEqual(ids, ["REC-001", "REC-002", "REC-003", "REC-004"])

    def test_recommendation_required_fields_exact(self):
        data = [cpu_record(95)]
        anomalies = [make_anomaly("cpu_usage", 95, CPU_THRESHOLD, 0)]
        recs = generate_recommendations(data, anomalies)
        self.assertEqual(set(recs[0].keys()), {"id", "action", "target", "parameters", "benefit_estimate"})

    def test_final_anomaly_schema_no_record_index(self):
        data = [cpu_record(95)]
        anomalies = detect_all_anomalies(data)
        for a in anomalies:
            self.assertNotIn("record_index", a)


if __name__ == "__main__":
    unittest.main()
