"""Analysis node: compute insights and detect anomalies.

Implementation intentionally deferred to a later step.
"""

from typing import Any


def calculate_average_latency(data):
    """Calculate the average latency across all records."""

    if not data:
        raise ValueError("Input data cannot be empty.")

    total_latency = 0

    for record in data:
        total_latency += record["latency_ms"]

    return total_latency / len(data)


def calculate_max_cpu_usage(data):
    """Calculate the maximum CPU usage across all records."""

    if not data:
        raise ValueError("Input data cannot be empty.")

    max_cpu = data[0]["cpu_usage"]

    for record in data:
        if record["cpu_usage"] > max_cpu:
            max_cpu = record["cpu_usage"]

    return max_cpu


def calculate_max_memory_usage(data):
    """Calculate the maximum memory usage across all records."""

    if not data:
        raise ValueError("Input data cannot be empty.")

    max_memory = data[0]["memory_usage"]

    for record in data:
        if record["memory_usage"] > max_memory:
            max_memory = record["memory_usage"]

    return max_memory


def calculate_average_error_rate(data):
    """Calculate the average error rate across all records."""

    if not data:
        raise ValueError("Input data cannot be empty.")

    total_error_rate = 0

    for record in data:
        total_error_rate += record["error_rate"]

    return total_error_rate / len(data)


def get_latest_uptime(data):
    """Retrieve the latest uptime value across all records."""

    if not data:
        raise ValueError("Input data cannot be empty.")

    return data[-1]["uptime_seconds"]


def summarize_service_status(data):
    """Summarize the latest status of each infrastructure service."""

    if not data:
        raise ValueError("Input data cannot be empty.")

    summary = {
        "online": [],
        "degraded": [],
        "offline": []
    }

    latest_status = data[-1]["service_status"]

    for service, status in latest_status.items():
        if status not in summary:
            raise ValueError(f"Unknown service status: {status}")

        summary[status].append(service)

    return summary


def analyze(records: list[dict[str, Any]]) -> dict[str, Any]:
    """Calculate infrastructure insights from the input records."""

    insights = {
        "average_latency_ms": calculate_average_latency(records),
        "max_cpu_usage": calculate_max_cpu_usage(records),
        "max_memory_usage": calculate_max_memory_usage(records),
        "error_rate": calculate_average_error_rate(records),
        "uptime_seconds": get_latest_uptime(records)
    }

    return insights


