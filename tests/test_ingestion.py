"""Unit tests for the ingestion node (load_data, validate_data_structure,
validate_required_fields, ingest)."""

import json
import tempfile
import unittest
from pathlib import Path

from infra_optimizer.config import INPUT_PATH
from infra_optimizer.nodes.ingestion import (
    ingest,
    load_data,
    validate_data_structure,
    validate_required_fields,
)

REQUIRED_FIELDS = [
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


def make_valid_record():
    return {
        "timestamp": "2023-10-01T12:00:00Z",
        "cpu_usage": 10,
        "memory_usage": 20,
        "latency_ms": 30,
        "disk_usage": 40,
        "network_in_kbps": 50,
        "network_out_kbps": 60,
        "io_wait": 1,
        "thread_count": 2,
        "active_connections": 3,
        "error_rate": 0.1,
        "uptime_seconds": 100,
        "temperature_celsius": 30,
        "power_consumption_watts": 40,
        "service_status": {"database": "online", "api_gateway": "online", "cache": "online"},
    }


class TestLoadData(unittest.TestCase):
    def test_loads_real_input(self):
        data = load_data()
        self.assertIsInstance(data, list)
        self.assertEqual(len(data), 500)
        self.assertIsInstance(data[0], dict)
        self.assertIn("timestamp", data[0])

    def test_default_path_is_input_path(self):
        self.assertEqual(load_data(), load_data(INPUT_PATH))

    def test_explicit_input_path(self):
        self.assertEqual(load_data(INPUT_PATH), load_data(INPUT_PATH))

    def test_str_path_works(self):
        payload = [{"a": 1}]
        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".json", delete=False, encoding="utf-8"
        ) as file:
            json.dump(payload, file)
            path = Path(file.name)
        try:
            self.assertEqual(load_data(str(path)), payload)
        finally:
            path.unlink(missing_ok=True)

    def test_file_not_found_raises(self):
        missing = Path("/nonexistent/does_not_exist.json")
        with self.assertRaises(FileNotFoundError) as context:
            load_data(missing)
        self.assertEqual(
            str(context.exception), f"Input file not found: {missing}"
        )

    def test_file_not_found_with_str_path(self):
        missing = "/nonexistent/does_not_exist.json"
        with self.assertRaises(FileNotFoundError) as context:
            load_data(missing)
        self.assertEqual(
            str(context.exception), f"Input file not found: {missing}"
        )

    def test_invalid_json_raises_value_error(self):
        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".json", delete=False, encoding="utf-8"
        ) as file:
            file.write("{ this is not valid json")
            path = Path(file.name)
        try:
            with self.assertRaises(ValueError) as context:
                load_data(path)
            self.assertEqual(
                str(context.exception), f"Invalid JSON file: {path}"
            )
        finally:
            path.unlink(missing_ok=True)

    def test_empty_file_raises_value_error(self):
        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".json", delete=False, encoding="utf-8"
        ) as file:
            path = Path(file.name)
        try:
            with self.assertRaises(ValueError) as context:
                load_data(path)
            self.assertEqual(
                str(context.exception), f"Invalid JSON file: {path}"
            )
        finally:
            path.unlink(missing_ok=True)

    def test_extra_data_raises_value_error(self):
        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".json", delete=False, encoding="utf-8"
        ) as file:
            file.write("[1, 2] [3, 4]")
            path = Path(file.name)
        try:
            with self.assertRaises(ValueError) as context:
                load_data(path)
            self.assertEqual(
                str(context.exception), f"Invalid JSON file: {path}"
            )
        finally:
            path.unlink(missing_ok=True)

    def test_invalid_utf8_raises_unicode_decode_error(self):
        with tempfile.NamedTemporaryFile(
            mode="wb", suffix=".json", delete=False
        ) as file:
            file.write(b"\xff\xfe")
            path = Path(file.name)
        try:
            with self.assertRaises(UnicodeDecodeError):
                load_data(path)
        finally:
            path.unlink(missing_ok=True)

    def test_directory_path_raises(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)
            with self.assertRaises(IsADirectoryError):
                load_data(path)

    def test_custom_valid_list_file(self):
        payload = [{"timestamp": "2023-10-01T12:00:00Z", "cpu_usage": 10}]
        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".json", delete=False, encoding="utf-8"
        ) as file:
            json.dump(payload, file)
            path = Path(file.name)
        try:
            self.assertEqual(load_data(path), payload)
        finally:
            path.unlink(missing_ok=True)

    def test_custom_empty_list_file(self):
        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".json", delete=False, encoding="utf-8"
        ) as file:
            json.dump([], file)
            path = Path(file.name)
        try:
            self.assertEqual(load_data(path), [])
        finally:
            path.unlink(missing_ok=True)

    def test_custom_dict_file(self):
        payload = {"key": "value", "number": 42}
        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".json", delete=False, encoding="utf-8"
        ) as file:
            json.dump(payload, file)
            path = Path(file.name)
        try:
            self.assertEqual(load_data(path), payload)
        finally:
            path.unlink(missing_ok=True)

    def test_custom_scalar_files(self):
        for payload in (42, "text", None, True, 3.14):
            with tempfile.NamedTemporaryFile(
                mode="w", suffix=".json", delete=False, encoding="utf-8"
            ) as file:
                json.dump(payload, file)
                path = Path(file.name)
            try:
                self.assertEqual(load_data(path), payload)
            finally:
                path.unlink(missing_ok=True)

    def test_custom_nested_file(self):
        payload = {"items": [{"a": 1}, {"b": [2, 3]}], "count": 2}
        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".json", delete=False, encoding="utf-8"
        ) as file:
            json.dump(payload, file)
            path = Path(file.name)
        try:
            self.assertEqual(load_data(path), payload)
        finally:
            path.unlink(missing_ok=True)


class TestValidateDataStructure(unittest.TestCase):
    def test_valid_single_dict(self):
        data = [{"a": 1}]
        self.assertIs(validate_data_structure(data), data)

    def test_valid_multiple_dicts(self):
        data = [{"a": 1}, {"b": 2}, {"c": 3}]
        self.assertIs(validate_data_structure(data), data)

    def test_valid_empty_dicts(self):
        data = [{}, {}]
        self.assertIs(validate_data_structure(data), data)

    def test_valid_nested_values_are_not_checked(self):
        data = [{"x": [1, 2], "y": None, "z": {"a": True}}]
        self.assertIs(validate_data_structure(data), data)

    def test_valid_dict_subclass(self):
        class MyDict(dict):
            pass

        data = [MyDict(a=1)]
        self.assertIs(validate_data_structure(data), data)

    def test_valid_list_subclass(self):
        class MyList(list):
            pass

        data = MyList([{"a": 1}])
        self.assertIs(validate_data_structure(data), data)

    def test_real_loaded_data(self):
        data = load_data()
        self.assertIs(validate_data_structure(data), data)

    def test_returns_same_object_without_mutation(self):
        data = [{"a": 1}, {"b": 2}]
        result = validate_data_structure(data)
        self.assertIs(result, data)
        self.assertEqual(result, [{"a": 1}, {"b": 2}])

    def test_not_a_list_none(self):
        with self.assertRaises(ValueError) as context:
            validate_data_structure(None)
        self.assertEqual(str(context.exception), "Input data must be a list.")

    def test_not_a_list_str(self):
        with self.assertRaises(ValueError) as context:
            validate_data_structure("not a list")
        self.assertEqual(str(context.exception), "Input data must be a list.")

    def test_not_a_list_dict(self):
        with self.assertRaises(ValueError) as context:
            validate_data_structure({"a": 1})
        self.assertEqual(str(context.exception), "Input data must be a list.")

    def test_not_a_list_tuple(self):
        with self.assertRaises(ValueError) as context:
            validate_data_structure(({"a": 1},))
        self.assertEqual(str(context.exception), "Input data must be a list.")

    def test_not_a_list_set(self):
        with self.assertRaises(ValueError) as context:
            validate_data_structure({1, 2})
        self.assertEqual(str(context.exception), "Input data must be a list.")

    def test_not_a_list_int(self):
        with self.assertRaises(ValueError) as context:
            validate_data_structure(42)
        self.assertEqual(str(context.exception), "Input data must be a list.")

    def test_not_a_list_float(self):
        with self.assertRaises(ValueError) as context:
            validate_data_structure(3.14)
        self.assertEqual(str(context.exception), "Input data must be a list.")

    def test_not_a_list_bool(self):
        with self.assertRaises(ValueError) as context:
            validate_data_structure(True)
        self.assertEqual(str(context.exception), "Input data must be a list.")

    def test_not_a_list_bytes(self):
        with self.assertRaises(ValueError) as context:
            validate_data_structure(b"data")
        self.assertEqual(str(context.exception), "Input data must be a list.")

    def test_not_a_list_range(self):
        with self.assertRaises(ValueError) as context:
            validate_data_structure(range(3))
        self.assertEqual(str(context.exception), "Input data must be a list.")

    def test_empty_list_raises(self):
        with self.assertRaises(ValueError) as context:
            validate_data_structure([])
        self.assertEqual(str(context.exception), "Input data cannot be empty.")

    def test_non_dict_element_at_start(self):
        with self.assertRaises(ValueError) as context:
            validate_data_structure([42, {"a": 1}])
        self.assertEqual(
            str(context.exception), "Record at index 0 must be a dictionary."
        )

    def test_non_dict_element_in_middle(self):
        with self.assertRaises(ValueError) as context:
            validate_data_structure([{"a": 1}, 42, {"b": 2}])
        self.assertEqual(
            str(context.exception), "Record at index 1 must be a dictionary."
        )

    def test_non_dict_element_at_end(self):
        with self.assertRaises(ValueError) as context:
            validate_data_structure([{"a": 1}, {"b": 2}, "x"])
        self.assertEqual(
            str(context.exception), "Record at index 2 must be a dictionary."
        )

    def test_stops_at_first_invalid_element(self):
        with self.assertRaises(ValueError) as context:
            validate_data_structure([1, 2, 3])
        self.assertEqual(
            str(context.exception), "Record at index 0 must be a dictionary."
        )

    def test_none_element_raises(self):
        with self.assertRaises(ValueError) as context:
            validate_data_structure([{"a": 1}, None])
        self.assertEqual(
            str(context.exception), "Record at index 1 must be a dictionary."
        )

    def test_str_element_raises(self):
        with self.assertRaises(ValueError) as context:
            validate_data_structure(["x", "y"])
        self.assertEqual(
            str(context.exception), "Record at index 0 must be a dictionary."
        )


    def test_empty_list_element_raises(self):
        with self.assertRaises(ValueError) as context:
            validate_data_structure([[]])
        self.assertEqual(
            str(context.exception), "Record at index 0 must be a dictionary."
        )

    def test_non_dict_mapping_element_raises(self):
        from collections import UserDict

        with self.assertRaises(ValueError) as context:
            validate_data_structure([UserDict({"a": 1})])
        self.assertEqual(
            str(context.exception), "Record at index 0 must be a dictionary."
        )


class TestValidateRequiredFields(unittest.TestCase):
    def test_valid_record_returns_same_object(self):
        data = [make_valid_record()]
        self.assertIs(validate_required_fields(data), data)

    def test_multiple_valid_records(self):
        data = [make_valid_record(), make_valid_record()]
        self.assertIs(validate_required_fields(data), data)

    def test_empty_list_returns_same_object(self):
        data = []
        self.assertIs(validate_required_fields(data), data)

    def test_extra_fields_are_allowed(self):
        record = make_valid_record()
        record["extra_field"] = "value"
        data = [record]
        self.assertIs(validate_required_fields(data), data)

    def test_none_field_value_is_allowed(self):
        record = make_valid_record()
        record["cpu_usage"] = None
        data = [record]
        self.assertIs(validate_required_fields(data), data)

    def test_missing_first_field(self):
        record = make_valid_record()
        del record["timestamp"]
        data = [record]
        with self.assertRaises(ValueError) as context:
            validate_required_fields(data)
        self.assertEqual(
            str(context.exception),
            "Missing field 'timestamp' in record at index 0.",
        )

    def test_missing_service_status(self):
        record = make_valid_record()
        del record["service_status"]
        data = [record]
        with self.assertRaises(ValueError) as context:
            validate_required_fields(data)
        self.assertEqual(
            str(context.exception),
            "Missing field 'service_status' in record at index 0.",
        )

    def test_missing_field_in_second_record(self):
        data = [make_valid_record(), make_valid_record()]
        del data[1]["latency_ms"]
        with self.assertRaises(ValueError) as context:
            validate_required_fields(data)
        self.assertEqual(
            str(context.exception),
            "Missing field 'latency_ms' in record at index 1.",
        )

    def test_missing_field_stops_at_first_required_field(self):
        record = make_valid_record()
        del record["timestamp"]
        del record["cpu_usage"]
        data = [record]
        with self.assertRaises(ValueError) as context:
            validate_required_fields(data)
        self.assertEqual(
            str(context.exception),
            "Missing field 'timestamp' in record at index 0.",
        )

    def test_missing_field_stops_at_first_record(self):
        first = make_valid_record()
        second = make_valid_record()
        del first["disk_usage"]
        del second["io_wait"]
        data = [first, second]
        with self.assertRaises(ValueError) as context:
            validate_required_fields(data)
        self.assertEqual(
            str(context.exception),
            "Missing field 'disk_usage' in record at index 0.",
        )

    def test_all_fields_missing_reports_timestamp(self):
        data = [{}]
        with self.assertRaises(ValueError) as context:
            validate_required_fields(data)
        self.assertEqual(
            str(context.exception),
            "Missing field 'timestamp' in record at index 0.",
        )


    def test_required_fields_list_is_complete(self):
        record = make_valid_record()
        self.assertEqual(sorted(record.keys()), sorted(REQUIRED_FIELDS))


class TestValidateIntegration(unittest.TestCase):
    def test_loaded_valid_data_passes_both_validations(self):
        data = load_data()
        self.assertIs(validate_data_structure(data), data)
        self.assertIs(validate_required_fields(data), data)

    def test_loaded_non_list_is_rejected_by_structure(self):
        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".json", delete=False, encoding="utf-8"
        ) as file:
            json.dump({"a": 1}, file)
            path = Path(file.name)
        try:
            data = load_data(path)
            with self.assertRaises(ValueError):
                validate_data_structure(data)
        finally:
            path.unlink(missing_ok=True)

    def test_loaded_empty_list_is_rejected_by_structure(self):
        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".json", delete=False, encoding="utf-8"
        ) as file:
            json.dump([], file)
            path = Path(file.name)
        try:
            data = load_data(path)
            with self.assertRaises(ValueError):
                validate_data_structure(data)
        finally:
            path.unlink(missing_ok=True)

    def test_loaded_list_with_non_dict_is_rejected_by_structure(self):
        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".json", delete=False, encoding="utf-8"
        ) as file:
            json.dump([1, 2, 3], file)
            path = Path(file.name)
        try:
            data = load_data(path)
            with self.assertRaises(ValueError):
                validate_data_structure(data)
        finally:
            path.unlink(missing_ok=True)

    def test_loaded_list_missing_field_is_rejected_by_required_fields(self):
        record = make_valid_record()
        del record["timestamp"]
        payload = [record]
        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".json", delete=False, encoding="utf-8"
        ) as file:
            json.dump(payload, file)
            path = Path(file.name)
        try:
            data = load_data(path)
            validate_data_structure(data)
            with self.assertRaises(ValueError) as context:
                validate_required_fields(data)
            self.assertEqual(
                str(context.exception),
                "Missing field 'timestamp' in record at index 0.",
            )
        finally:
            path.unlink(missing_ok=True)

    def test_loaded_valid_list_passes_both(self):
        payload = [make_valid_record(), make_valid_record()]
        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".json", delete=False, encoding="utf-8"
        ) as file:
            json.dump(payload, file)
            path = Path(file.name)
        try:
            data = load_data(path)
            self.assertIs(validate_data_structure(data), data)
            self.assertIs(validate_required_fields(data), data)
        finally:
            path.unlink(missing_ok=True)


class TestIngest(unittest.TestCase):
    def test_ingest_real_input(self):
        data = ingest()
        self.assertIsInstance(data, list)
        self.assertEqual(len(data), 500)
        self.assertEqual(data, load_data(INPUT_PATH))

    def test_ingest_explicit_path(self):
        self.assertEqual(ingest(INPUT_PATH), load_data(INPUT_PATH))

    def test_ingest_str_path(self):
        self.assertEqual(ingest(str(INPUT_PATH)), load_data(INPUT_PATH))

    def test_ingest_valid_custom_file(self):
        payload = [make_valid_record()]
        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".json", delete=False, encoding="utf-8"
        ) as file:
            json.dump(payload, file)
            path = Path(file.name)
        try:
            self.assertEqual(ingest(path), payload)
        finally:
            path.unlink(missing_ok=True)

    def test_ingest_file_not_found(self):
        missing = Path("/nonexistent/does_not_exist.json")
        with self.assertRaises(FileNotFoundError) as context:
            ingest(missing)
        self.assertEqual(
            str(context.exception), f"Input file not found: {missing}"
        )

    def test_ingest_invalid_json(self):
        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".json", delete=False, encoding="utf-8"
        ) as file:
            file.write("{ bad")
            path = Path(file.name)
        try:
            with self.assertRaises(ValueError) as context:
                ingest(path)
            self.assertEqual(
                str(context.exception), f"Invalid JSON file: {path}"
            )
        finally:
            path.unlink(missing_ok=True)

    def test_ingest_empty_list(self):
        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".json", delete=False, encoding="utf-8"
        ) as file:
            json.dump([], file)
            path = Path(file.name)
        try:
            with self.assertRaises(ValueError) as context:
                ingest(path)
            self.assertEqual(
                str(context.exception), "Input data cannot be empty."
            )
        finally:
            path.unlink(missing_ok=True)

    def test_ingest_non_dict_element(self):
        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".json", delete=False, encoding="utf-8"
        ) as file:
            json.dump([1, 2, 3], file)
            path = Path(file.name)
        try:
            with self.assertRaises(ValueError) as context:
                ingest(path)
            self.assertEqual(
                str(context.exception),
                "Record at index 0 must be a dictionary.",
            )
        finally:
            path.unlink(missing_ok=True)

    def test_ingest_missing_field(self):
        record = make_valid_record()
        del record["timestamp"]
        payload = [record]
        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".json", delete=False, encoding="utf-8"
        ) as file:
            json.dump(payload, file)
            path = Path(file.name)
        try:
            with self.assertRaises(ValueError) as context:
                ingest(path)
            self.assertEqual(
                str(context.exception),
                "Missing field 'timestamp' in record at index 0.",
            )
        finally:
            path.unlink(missing_ok=True)

    def test_ingest_directory_path(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)
            with self.assertRaises(IsADirectoryError):
                ingest(path)


if __name__ == "__main__":
    unittest.main()
