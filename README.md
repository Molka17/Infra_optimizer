# Infrastructure Optimization Pipeline

A small Python application that turns simulated infrastructure logs into an
actionable optimization report. It was built for the Devoteam technical test
"Optimisation de l'Infrastructure Technique" and targets a concrete problem
for a small company: the CTO has raw technical metrics but no concise view of
system health, abnormal behaviour, or what to do about it. The application
reads a JSON log file, computes a handful of global insights, detects metric
anomalies, groups them into problem episodes, produces one recommendation per
episode, summarizes the latest service status, and writes everything to
`output.json`.

The pipeline is intentionally dependency-free: it uses only the Python standard
library. That keeps the project easy to run, review, and extend, and avoids
introducing a framework where plain functions are sufficient.

## Project overview

### Business problem

Jean, the CTO, receives simulated technical logs covering CPU, memory,
latency, disk, error rate, temperature, network, and service status over time.
Reading those records by hand does not scale, and a single abnormal value can
be lost in 500 observations. The application automates the first pass: it
highlights where the infrastructure is stressed, how severe each problem is,
and what action is worth taking.

### Purpose and expected outcome

The expected outcome is a single structured JSON report, `output.json`, that a
technical reviewer can read in seconds. It contains global insights, every
detected anomaly with severity, one recommendation per anomaly episode, and a
summary of the current service status. The report is meant to support a
human decision, not to act on the infrastructure automatically.

### Stack Decision

I chose **Python** for its simplicity, readability, and flexibility. It provides built-in support for JSON file handling, making it a natural choice for loading, validating, processing, and generating infrastructure reports.

Its modular structure also makes it easy to organize the application into independent nodes, keeping the code maintainable and easy to extend.

### Processing pipeline

The pipeline runs in six steps, orchestrated by `infra_optimizer/main.py`:

1. **Ingestion** - load `rapport.json` and validate its structure and required
   fields.
2. **Analysis** - compute global insights from all records.
3. **Anomaly detection** - scan every record for six monitored metrics that
   exceed their thresholds.
4. **Recommendation generation** - turn anomaly episodes into structured
   recommendations.
5. **Service status summary** - group the latest status of each service.
6. **Report writing** - assemble the report and write it to `output.json`.

## Architecture

The project is split into small, single-purpose modules. Each one can be
tested in isolation, and the data passed between them is plain Python data
(dictionaries and lists), which keeps the interfaces simple and explicit.

### Modules and nodes

- `infra_optimizer/config.py` holds project paths and the six metric
  thresholds. Centralizing them avoids scattering magic numbers through the
  code.
- `infra_optimizer/main.py` is the entry point and orchestrator. It calls the
  nodes in order, rounds numeric values for the report, removes internal
  fields from anomalies, and writes `output.json`.
- `infra_optimizer/nodes/ingestion.py` contains `load_data`,
  `validate_data_structure`, `validate_required_fields`, and `ingest`. It is
  responsible for turning a file on disk into a validated in-memory list.
- `infra_optimizer/nodes/analysis.py` contains the insight calculations
  (`calculate_average_latency`, `calculate_max_cpu_usage`,
  `calculate_max_memory_usage`, `calculate_average_error_rate`,
  `get_latest_uptime`), the `analyze` aggregator, and
  `summarize_service_status`.
- `infra_optimizer/nodes/anomaly_detection.py` contains `determine_severity`,
  one detector per metric, `detect_record_anomalies`, and
  `detect_all_anomalies`.
- `infra_optimizer/nodes/recommendation.py` contains
  `generate_recommendations`, including anomaly episode tracking.
- `infra_optimizer/models.py` defines dataclasses that mirror the input record
  and output report schema. The pipeline currently operates on dictionaries
  rather than these classes, so this file is retained as a documented data
  contract and a starting point for stricter typing later. It is not imported
  by the application or the tests today.

### Data flow

`ingest()` returns a list of records. `analyze()` and
`summarize_service_status()` consume that list to produce insights and the
service summary. `detect_all_anomalies()` consumes the same list and returns a
flat, chronologically ordered list of anomaly dictionaries. `generate_recommendations()`
consumes both the records and the anomalies to identify episodes and emit
recommendations. `main()` then combines these pieces into the final report
dictionary and serializes it.

### Why separate nodes

The PDF requires a multi-node architecture (ingestion, analysis,
recommendation). Beyond that requirement, splitting the work keeps each
function small and testable, makes the data flow explicit, and leaves room to
add a node (for example alerting or persistence) without rewriting the rest
of the pipeline.

## Business and technical decisions

The PDF defines the expected input shape, the multi-node structure, the output
schema, and the severity labels. Everything below that is not explicitly
required by the PDF is a decision made during implementation. The two are
kept distinct on purpose.

- **Six monitored metrics and their thresholds.** The pipeline monitors CPU
  usage (90), memory usage (85), latency (300 ms), disk usage (85), error
  rate (0.10), and temperature (80 C). The PDF asks to detect abnormal
  indicators such as excessive CPU or high latency but does not list metrics
  or thresholds. These six metrics and their limits were chosen as sensible
  operational defaults for the supplied data.
- **Strict greater-than comparisons.** A metric is anomalous only when it is
  strictly greater than its threshold; a value exactly at the threshold is
  treated as normal. The PDF does not define the boundary condition. Strict
  comparison avoids flagging a system that is merely at its configured limit.
- **Severity from relative threshold exceedance.** Severity is computed as
  `(value - threshold) / threshold`: up to 10% above the threshold is `low`,
  up to 25% is `medium`, and above 25% is `high`. The PDF requires a
  `low | medium | high` label but no formula. Relative exceedance was chosen
  so that severity scales with the size of the threshold rather than using
  absolute gaps. (If a threshold were zero, the implementation returns `high`
  when the value exceeds it; all configured thresholds are non-zero.)
- **Three severity levels.** The output schema in the PDF explicitly allows
  `low`, `medium`, and `high`. Using all three gives a simple priority scale
  for triage without over-engineering the grading.
- **Anomaly episodes.** An episode starts when a metric exceeds its threshold
  after having been normal, or on the first observation if it starts abnormal.
  Consecutive abnormal observations of the same metric belong to the same
  episode; the episode closes when the metric returns to a normal value. The
  PDF does not mention episodes; this is an implementation strategy to avoid
  repeating the same recommendation for a problem that persists across many
  consecutive observations.
- **One recommendation per episode.** Each episode generates exactly one
  recommendation, because a single ongoing issue calls for a single action.
  Generating one per observation would flood the report with duplicates.
- **New recommendation after recovery.** If a metric returns to normal and
  later exceeds the threshold again, a new episode begins and a new
  recommendation is generated. This lets recurring problems be tracked
  separately from the original one.
- **Service status from the latest observation.** The summary reflects the
  status of each service in the last record of the input. The PDF requires a
  service status summary but does not say which observation to use. The latest
  one was chosen because the report is meant to describe current health.
- **Report timestamp in current UTC time.** The `timestamp` field is set to
  `datetime.now(timezone.utc).isoformat()` when the report is generated. The
  PDF requires an ISO 8601 string but does not specify its source. UTC was
  chosen to make the value unambiguous and independent of the machine's local
  time zone.
- **Insights across all input records.** Averages and maxima are computed
  over every record in the input; uptime is taken from the last record. The
  PDF lists the insight fields but does not define the aggregation window.
  Full-dataset aggregates were chosen to give an overall picture of the
  observation period, while the latest uptime is used because it represents
  the current cumulative uptime.

## Input data

The input is `rapport.json` at the project root: a JSON array of records in
chronological order. The supplied file contains 500 records spanning
2023-10-01 to 2023-10-11.

### The 15 required fields

Each record must contain these 15 fields:

1. `timestamp` - string, ISO 8601 observation time.
2. `cpu_usage` - integer, CPU usage percentage.
3. `memory_usage` - integer, memory usage percentage.
4. `latency_ms` - integer, response latency in milliseconds.
5. `disk_usage` - integer, disk usage percentage.
6. `network_in_kbps` - integer, inbound network throughput.
7. `network_out_kbps` - integer, outbound network throughput.
8. `io_wait` - integer, I/O wait value.
9. `thread_count` - integer, number of threads.
10. `active_connections` - integer, active connection count.
11. `error_rate` - number, error rate (for example 0.02).
12. `uptime_seconds` - integer, cumulative uptime in seconds.
13. `temperature_celsius` - integer, server temperature in degrees Celsius.
14. `power_consumption_watts` - integer, power consumption in watts.
15. `service_status` - object mapping service names to status strings
    (`database`, `api_gateway`, `cache` with values `online`, `degraded`, or
    `offline`).

Extra fields are allowed and ignored.

### Input validation

`ingest()` performs three checks:

- `load_data()` reads and parses the JSON file. A missing file raises
  `FileNotFoundError`; invalid or empty JSON raises `ValueError`.
- `validate_data_structure()` requires a non-empty list whose elements are
  dictionaries.
- `validate_required_fields()` requires all 15 fields to be present in every
  record.

The validation checks presence only. It does not verify types, value ranges,
or the contents of `service_status`. This is a deliberate limitation of the
current implementation, kept simple to match the supplied data and the test
suite.

## Output report

The application writes `output.json` with this top-level structure:

- `timestamp` - ISO 8601 UTC timestamp of report generation.
- `insights` - object with `average_latency_ms`, `max_cpu_usage`,
  `max_memory_usage`, `error_rate`, and `uptime_seconds`.
- `anomalies` - array of anomaly objects, each with `metric`, `value`,
  `threshold`, `severity`, and `description`.
- `recommendations` - array of recommendation objects, each with `id`,
  `action`, `target`, `parameters`, and `benefit_estimate`.
- `service_status_summary` - object with `online`, `degraded`, and `offline`
  arrays of service names.

The `parameters` object of a recommendation contains `threshold` and
`observed_value`. Anomaly objects never contain a `record_index` field in the
final report; that field is internal and is stripped before writing.

For the supplied `rapport.json`, the current run produces 282 anomalies and
282 recommendations, with severities `low: 189`, `medium: 66`, `high: 27`,
and all three services reported as online in the latest observation.

### Example

```json
{
    "timestamp": "2026-12-11T19:40:43.291303+00:00",
    "insights": {
        "average_latency_ms": 156.02,
        "max_cpu_usage": 99,
        "max_memory_usage": 92,
        "error_rate": 0.03,
        "uptime_seconds": 1258200
    },
    "anomalies": [
        {
            "metric": "cpu_usage",
            "value": 93,
            "threshold": 90,
            "severity": "low",
            "description": "CPU usage exceeds the allowed threshold."
        }
    ],
    "recommendations": [
        {
            "id": "REC-001",
            "action": "Optimize CPU-intensive processes or scale computing resources.",
            "target": "CPU",
            "parameters": {
                "threshold": 90,
                "observed_value": 93
            },
            "benefit_estimate": "Reduce CPU utilization and improve processing capacity."
        }
    ],
    "service_status_summary": {
        "online": [
            "database",
            "api_gateway",
            "cache"
        ],
        "degraded": [],
        "offline": []
    }
}
```

## Installation and execution

### Prerequisites

- Python 3. The project was developed and tested with Python 3.14.
- No third-party packages are required; `requirements.txt` documents this.

### Installation

```bash
cd <project-directory>
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

`requirements.txt` currently contains no dependencies, so the last command is
a no-op but keeps the setup reproducible if dependencies are added later.

### Running the application

From the project root:

```bash
python3 -m infra_optimizer.main
```

This reads `rapport.json` and writes `output.json` in the project root.

### Running the tests

```bash
python3 -m unittest discover -s tests
```

For verbose output:

```bash
python3 -m unittest discover -s tests -v
```

Note that the test suite invokes the full pipeline through `test_main`, so
running the tests regenerates `output.json`.

## Testing

The test suite uses the standard library `unittest` module and covers:

- Ingestion: file loading, JSON errors, structure validation, required-field
  validation, and the combined `ingest()` flow.
- Analysis: each insight calculation, the `analyze()` aggregator, and
  `summarize_service_status()` including latest-record selection and unknown
  statuses.
- Anomaly detection: `determine_severity()` boundaries, each of the six
  detectors at, below, and above threshold, combined record detection, and
  full-dataset detection.
- Episode tracking: consecutive anomalies collapsing to one recommendation,
  recovery followed by a new episode, independent tracking per metric, and
  recommendation schema and identifiers.
- Pipeline and report: file creation, JSON validity, top-level and nested
  keys, anomaly fields, recommendation schema, and service status summary.

Verified on December 11, 2026:

```text
python3 -m unittest discover -s tests
Ran 154 tests in 0.071s
OK
```

Running the application on the supplied data produced 282 anomalies and 282
recommendations and a valid `output.json`.

## Limitations and future improvements

- Input validation checks field presence only. It does not validate types,
  ranges, or the contents of `service_status`.
- Recommendation episode tracking matches an anomaly to a record by metric and
  value equality. This works for the supplied data but could misattribute
  anomalies if identical values recur across records in unusual ways.
- Service status is summarized but not analyzed for anomalies; a degraded or
  offline service does not currently generate a recommendation.
- The data models in `models.py` are not wired into the pipeline, which runs
  on dictionaries.
- Thresholds are constants in `config.py`; externalizing them would make
  tuning easier.
- The report timestamp reflects when the report is generated, not the time
  range of the input data.
- The delivery artifact `gitingest.txt` required by the PDF is not generated
  by this repository and must be produced before submission.

No claim is made that any of these improvements are already implemented.
