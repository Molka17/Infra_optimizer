
import json
from infra_optimizer.config import INPUT_PATH


def load_data(path=INPUT_PATH):
    """Load and parse the JSON input file."""
    try:
        with open(path, "r", encoding="utf-8") as file:
            return json.load(file)
    except FileNotFoundError:
        raise FileNotFoundError(f"Input file not found: {path}")
    except json.JSONDecodeError:
        raise ValueError(f"Invalid JSON file: {path}")


def validate_data_structure(data):
    """Validate that the input is a non-empty list of dictionaries."""
    if not isinstance(data, list):
        raise ValueError("Input data must be a list.")

    if not data:
        raise ValueError("Input data cannot be empty.")

    for index, item in enumerate(data):
        if not isinstance(item, dict):
            raise ValueError(
                f"Record at index {index} must be a dictionary."
            )

    return data


def validate_required_fields(data):
    """Check that every record contains all required fields."""

    required_fields = [
        "timestamp",
        "cpu_usage",
        "memory_usage",
        "latency_ms",
        "disk_usage",
        "network_in_kbps",
        "network_out_kbps",
        "io_wait",
        "thread_count",
        "active_connections",
        "error_rate",
        "uptime_seconds",
        "temperature_celsius",
        "power_consumption_watts",
        "service_status",
    ]

    for index, record in enumerate(data):
        for field in required_fields:
            if field not in record:
                raise ValueError(
                    f"Missing field '{field}' in record at index {index}."
                )

    return data


def ingest(path=INPUT_PATH):
    """Load the input data and validate its structure and required fields."""
    data = load_data(path)
    validate_data_structure(data)
    validate_required_fields(data)

    return data
