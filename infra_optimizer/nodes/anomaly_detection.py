
"""Anomaly detection node: identify abnormal infrastructure metrics."""

from infra_optimizer.config import (
    CPU_THRESHOLD,
    MEMORY_THRESHOLD,
    LATENCY_THRESHOLD,
    DISK_THRESHOLD,
    ERROR_RATE_THRESHOLD,
    TEMPERATURE_THRESHOLD,
)

def determine_severity(value, threshold):
    """Determine anomaly severity based on the relative threshold exceedance."""

    if threshold == 0:
        return "high" if value > threshold else "low"

    exceedance = (value - threshold) / threshold

    if exceedance <= 0.10:
        return "low"
    elif exceedance <= 0.25:
        return "medium"
    else:
        return "high"


def detect_cpu_anomaly(record):
    """Detect abnormal CPU usage."""
    if record["cpu_usage"] > CPU_THRESHOLD:
        return {
            "metric": "cpu_usage",
            "value": record["cpu_usage"],
            "threshold": CPU_THRESHOLD,
            "severity": determine_severity(record["cpu_usage"], CPU_THRESHOLD),
            "description": "CPU usage exceeds the allowed threshold."
        }
    return None


def detect_memory_anomaly(record):
    """Detect abnormal memory usage."""
    if record["memory_usage"] > MEMORY_THRESHOLD:
        return {
            "metric": "memory_usage",
            "value": record["memory_usage"],
            "threshold": MEMORY_THRESHOLD,
            "severity": determine_severity(record["memory_usage"], MEMORY_THRESHOLD),
            "description": "Memory usage exceeds the allowed threshold."
        }
    return None


def detect_latency_anomaly(record):
    """Detect abnormal latency."""
    if record["latency_ms"] > LATENCY_THRESHOLD:
        return {
            "metric": "latency_ms",
            "value": record["latency_ms"],
            "threshold": LATENCY_THRESHOLD,
            "severity": determine_severity(record["latency_ms"], LATENCY_THRESHOLD),
            "description": "Latency exceeds the allowed threshold."
        }
    return None


def detect_disk_anomaly(record):
    """Detect abnormal disk usage."""
    if record["disk_usage"] > DISK_THRESHOLD:
        return {
            "metric": "disk_usage",
            "value": record["disk_usage"],
            "threshold": DISK_THRESHOLD,
            "severity": determine_severity(record["disk_usage"], DISK_THRESHOLD),
            "description": "Disk usage exceeds the allowed threshold."
        }
    return None


def detect_error_rate_anomaly(record):
    """Detect an abnormal error rate."""
    if record["error_rate"] > ERROR_RATE_THRESHOLD:
        return {
            "metric": "error_rate",
            "value": record["error_rate"],
            "threshold": ERROR_RATE_THRESHOLD,
            "severity": determine_severity(record["error_rate"], ERROR_RATE_THRESHOLD),
            "description": "Error rate exceeds the allowed threshold."
        }
    return None


def detect_temperature_anomaly(record):
    """Detect abnormal temperature."""
    if record["temperature_celsius"] > TEMPERATURE_THRESHOLD:
        return {
            "metric": "temperature_celsius",
            "value": record["temperature_celsius"],
            "threshold": TEMPERATURE_THRESHOLD,
            "severity": determine_severity(record["temperature_celsius"], TEMPERATURE_THRESHOLD),
            "description": "Temperature exceeds the allowed threshold."
        }
    return None


def detect_record_anomalies(record):
    """Detect all anomalies in a single infrastructure record."""
    anomalies = []

    detection_functions = [
        detect_cpu_anomaly,
        detect_memory_anomaly,
        detect_latency_anomaly,
        detect_disk_anomaly,
        detect_error_rate_anomaly,
        detect_temperature_anomaly,
    ]

    for detection_function in detection_functions:
        anomaly = detection_function(record)
        if anomaly is not None:
            anomalies.append(anomaly)

    return anomalies




def detect_all_anomalies(data):
    """Detect anomalies across all infrastructure records."""

    anomalies = []

    for record in data:
        record_anomalies = detect_record_anomalies(record)

        for anomaly in record_anomalies:
            anomalies.append(anomaly.copy())

    return anomalies

