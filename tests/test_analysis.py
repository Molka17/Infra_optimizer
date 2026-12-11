"""Unit tests for the analysis node functions."""

import unittest

from infra_optimizer.nodes.analysis import (
    analyze,
    summarize_service_status,
    calculate_average_error_rate,
    calculate_average_latency,
    calculate_max_cpu_usage,
    calculate_max_memory_usage,
    get_latest_uptime,
)


class TestCalculateAverageLatency(unittest.TestCase):
    def test_correct_result(self):
        data = [{"latency_ms": 100}, {"latency_ms": 200}, {"latency_ms": 300}]
        self.assertEqual(calculate_average_latency(data), 200.0)

    def test_empty_list_raises_value_error(self):
        with self.assertRaises(ValueError):
            calculate_average_latency([])


class TestCalculateMaxCpuUsage(unittest.TestCase):
    def test_correct_result(self):
        data = [{"cpu_usage": 10}, {"cpu_usage": 95}, {"cpu_usage": 40}]
        self.assertEqual(calculate_max_cpu_usage(data), 95)

    def test_empty_list_raises_value_error(self):
        with self.assertRaises(ValueError):
            calculate_max_cpu_usage([])


class TestCalculateMaxMemoryUsage(unittest.TestCase):
    def test_correct_result(self):
        data = [{"memory_usage": 20}, {"memory_usage": 80}, {"memory_usage": 50}]
        self.assertEqual(calculate_max_memory_usage(data), 80)

    def test_empty_list_raises_value_error(self):
        with self.assertRaises(ValueError):
            calculate_max_memory_usage([])


class TestCalculateAverageErrorRate(unittest.TestCase):
    def test_correct_result(self):
        data = [{"error_rate": 0.1}, {"error_rate": 0.3}]
        self.assertAlmostEqual(calculate_average_error_rate(data), 0.2)

    def test_empty_list_raises_value_error(self):
        with self.assertRaises(ValueError):
            calculate_average_error_rate([])


class TestGetLatestUptime(unittest.TestCase):
    def test_correct_result(self):
        data = [{"uptime_seconds": 100}, {"uptime_seconds": 200}, {"uptime_seconds": 300}]
        self.assertEqual(get_latest_uptime(data), 300)

    def test_empty_list_raises_value_error(self):
        with self.assertRaises(ValueError):
            get_latest_uptime([])


class TestAnalyze(unittest.TestCase):
    def test_returns_expected_keys(self):
        data = [
            {"latency_ms": 100, "cpu_usage": 10, "memory_usage": 20,
             "error_rate": 0.1, "uptime_seconds": 1000},
            {"latency_ms": 300, "cpu_usage": 90, "memory_usage": 80,
             "error_rate": 0.3, "uptime_seconds": 2000},
        ]
        result = analyze(data)
        self.assertEqual(
            set(result.keys()),
            {"average_latency_ms", "max_cpu_usage", "max_memory_usage",
             "error_rate", "uptime_seconds"},
        )

    def test_values_match_calculations(self):
        data = [
            {"latency_ms": 100, "cpu_usage": 10, "memory_usage": 20,
             "error_rate": 0.1, "uptime_seconds": 1000},
            {"latency_ms": 300, "cpu_usage": 90, "memory_usage": 80,
             "error_rate": 0.3, "uptime_seconds": 2000},
        ]
        result = analyze(data)
        self.assertEqual(result["average_latency_ms"], 200.0)
        self.assertEqual(result["max_cpu_usage"], 90)
        self.assertEqual(result["max_memory_usage"], 80)
        self.assertAlmostEqual(result["error_rate"], 0.2)
        self.assertEqual(result["uptime_seconds"], 2000)

    def test_empty_list_raises_value_error(self):
        with self.assertRaises(ValueError):
            analyze([])


class TestSummarizeServiceStatus(unittest.TestCase):
    def test_groups_statuses(self):
        data = [{"service_status": {"database": "online", "api_gateway": "degraded",
                                    "cache": "offline"}}]
        result = summarize_service_status(data)
        self.assertEqual(result["online"], ["database"])
        self.assertEqual(result["degraded"], ["api_gateway"])
        self.assertEqual(result["offline"], ["cache"])

    def test_uses_latest_record(self):
        data = [
            {"service_status": {"database": "offline"}},
            {"service_status": {"database": "online"}},
        ]
        result = summarize_service_status(data)
        self.assertEqual(result["online"], ["database"])

    def test_empty_raises(self):
        with self.assertRaises(ValueError):
            summarize_service_status([])

    def test_unknown_status_raises(self):
        data = [{"service_status": {"database": "unknown"}}]
        with self.assertRaises(ValueError):
            summarize_service_status(data)


if __name__ == "__main__":
    unittest.main()
