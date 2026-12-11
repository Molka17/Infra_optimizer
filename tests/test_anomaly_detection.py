"""Unit tests for the anomaly detection node."""

import unittest

from infra_optimizer.config import (
    CPU_THRESHOLD,
    DISK_THRESHOLD,
    ERROR_RATE_THRESHOLD,
    LATENCY_THRESHOLD,
    MEMORY_THRESHOLD,
    TEMPERATURE_THRESHOLD,
)
from infra_optimizer.nodes.anomaly_detection import (
    determine_severity,
    detect_all_anomalies,
    detect_cpu_anomaly,
    detect_disk_anomaly,
    detect_error_rate_anomaly,
    detect_latency_anomaly,
    detect_memory_anomaly,
    detect_record_anomalies,
    detect_temperature_anomaly,
)


def make_record(**overrides):
    record = {
        "timestamp": "2023-10-01T12:00:00Z",
        "cpu_usage": 50,
        "memory_usage": 50,
        "latency_ms": 100,
        "disk_usage": 50,
        "error_rate": 0.05,
        "temperature_celsius": 50,
    }
    record.update(overrides)
    return record


class TestDetermineSeverity(unittest.TestCase):
    def test_low(self):
        self.assertEqual(determine_severity(95, 90), "low")

    def test_medium(self):
        self.assertEqual(determine_severity(100, 90), "medium")

    def test_high(self):
        self.assertEqual(determine_severity(120, 90), "high")

    def test_zero_threshold(self):
        self.assertEqual(determine_severity(5, 0), "high")


class TestDetectCpuAnomaly(unittest.TestCase):
    def test_above_threshold(self):
        record = make_record(cpu_usage=CPU_THRESHOLD + 1)
        result = detect_cpu_anomaly(record)
        self.assertIsNotNone(result)
        self.assertEqual(result["metric"], "cpu_usage")

    def test_below_threshold(self):
        record = make_record(cpu_usage=CPU_THRESHOLD - 1)
        self.assertIsNone(detect_cpu_anomaly(record))

    def test_exactly_at_threshold(self):
        record = make_record(cpu_usage=CPU_THRESHOLD)
        self.assertIsNone(detect_cpu_anomaly(record))


class TestDetectMemoryAnomaly(unittest.TestCase):
    def test_above_threshold(self):
        record = make_record(memory_usage=MEMORY_THRESHOLD + 1)
        self.assertIsNotNone(detect_memory_anomaly(record))

    def test_below_threshold(self):
        record = make_record(memory_usage=MEMORY_THRESHOLD - 1)
        self.assertIsNone(detect_memory_anomaly(record))

    def test_exactly_at_threshold(self):
        record = make_record(memory_usage=MEMORY_THRESHOLD)
        self.assertIsNone(detect_memory_anomaly(record))


class TestDetectLatencyAnomaly(unittest.TestCase):
    def test_above_threshold(self):
        record = make_record(latency_ms=LATENCY_THRESHOLD + 1)
        self.assertIsNotNone(detect_latency_anomaly(record))

    def test_below_threshold(self):
        record = make_record(latency_ms=LATENCY_THRESHOLD - 1)
        self.assertIsNone(detect_latency_anomaly(record))

    def test_exactly_at_threshold(self):
        record = make_record(latency_ms=LATENCY_THRESHOLD)
        self.assertIsNone(detect_latency_anomaly(record))


class TestDetectDiskAnomaly(unittest.TestCase):
    def test_above_threshold(self):
        record = make_record(disk_usage=DISK_THRESHOLD + 1)
        self.assertIsNotNone(detect_disk_anomaly(record))

    def test_below_threshold(self):
        record = make_record(disk_usage=DISK_THRESHOLD - 1)
        self.assertIsNone(detect_disk_anomaly(record))

    def test_exactly_at_threshold(self):
        record = make_record(disk_usage=DISK_THRESHOLD)
        self.assertIsNone(detect_disk_anomaly(record))


class TestDetectErrorRateAnomaly(unittest.TestCase):
    def test_above_threshold(self):
        record = make_record(error_rate=ERROR_RATE_THRESHOLD + 0.01)
        self.assertIsNotNone(detect_error_rate_anomaly(record))

    def test_below_threshold(self):
        record = make_record(error_rate=ERROR_RATE_THRESHOLD - 0.01)
        self.assertIsNone(detect_error_rate_anomaly(record))

    def test_exactly_at_threshold(self):
        record = make_record(error_rate=ERROR_RATE_THRESHOLD)
        self.assertIsNone(detect_error_rate_anomaly(record))


class TestDetectTemperatureAnomaly(unittest.TestCase):
    def test_above_threshold(self):
        record = make_record(temperature_celsius=TEMPERATURE_THRESHOLD + 1)
        self.assertIsNotNone(detect_temperature_anomaly(record))

    def test_below_threshold(self):
        record = make_record(temperature_celsius=TEMPERATURE_THRESHOLD - 1)
        self.assertIsNone(detect_temperature_anomaly(record))

    def test_exactly_at_threshold(self):
        record = make_record(temperature_celsius=TEMPERATURE_THRESHOLD)
        self.assertIsNone(detect_temperature_anomaly(record))


class TestDetectRecordAnomalies(unittest.TestCase):
    def test_no_anomalies(self):
        self.assertEqual(detect_record_anomalies(make_record()), [])

    def test_single_anomaly(self):
        record = make_record(cpu_usage=CPU_THRESHOLD + 1)
        anomalies = detect_record_anomalies(record)
        self.assertEqual(len(anomalies), 1)

    def test_multiple_anomalies(self):
        record = make_record(
            cpu_usage=CPU_THRESHOLD + 1,
            memory_usage=MEMORY_THRESHOLD + 1,
            temperature_celsius=TEMPERATURE_THRESHOLD + 1,
        )
        self.assertEqual(len(detect_record_anomalies(record)), 3)

    def test_all_anomalies(self):
        record = make_record(
            cpu_usage=CPU_THRESHOLD + 1,
            memory_usage=MEMORY_THRESHOLD + 1,
            latency_ms=LATENCY_THRESHOLD + 1,
            disk_usage=DISK_THRESHOLD + 1,
            error_rate=ERROR_RATE_THRESHOLD + 0.01,
            temperature_celsius=TEMPERATURE_THRESHOLD + 1,
        )
        self.assertEqual(len(detect_record_anomalies(record)), 6)


class TestDetectAllAnomalies(unittest.TestCase):
    def test_empty_input(self):
        self.assertEqual(detect_all_anomalies([]), [])

    def test_single_anomaly(self):
        data = [make_record(cpu_usage=CPU_THRESHOLD + 1)]
        anomalies = detect_all_anomalies(data)
        self.assertEqual(len(anomalies), 1)

    def test_aggregates_across_records(self):
        data = [
            make_record(cpu_usage=CPU_THRESHOLD + 1),
            make_record(memory_usage=MEMORY_THRESHOLD + 1),
        ]
        self.assertEqual(len(detect_all_anomalies(data)), 2)

    def test_real_data_runs(self):
        from infra_optimizer.nodes.ingestion import ingest
        from infra_optimizer.config import INPUT_PATH

        data = ingest(INPUT_PATH)
        result = detect_all_anomalies(data)
        self.assertIsInstance(result, list)


if __name__ == "__main__":
    unittest.main()
