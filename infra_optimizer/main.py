
"""Entry point for the infrastructure optimization pipeline."""

import json
from datetime import datetime, timezone

from infra_optimizer.config import INPUT_PATH, OUTPUT_PATH
from infra_optimizer.nodes import (
    ingestion,
    analysis,
    anomaly_detection,
    recommendation,
)


def main() -> None:
    """Execute the infrastructure optimization pipeline."""

    print("Infrastructure optimization pipeline")

    # Step 1: Load and validate input data.
    data = ingestion.ingest(INPUT_PATH)
    print(f"Successfully ingested {len(data)} records.")

    # Step 2: Calculate global infrastructure insights.
    insights = analysis.analyze(data)

    insights = {
        metric: round(value, 2) if isinstance(value, (int, float)) else value
        for metric, value in insights.items()
    }

    # Step 3: Detect anomalies across all records.
    anomalies = anomaly_detection.detect_all_anomalies(data)

    # Step 4: Generate recommendations based on anomaly episodes.
    recommendations = recommendation.generate_recommendations(
        data, anomalies
    )

    # Step 5: Summarize the latest service statuses.
    service_status_summary = analysis.summarize_service_status(data)

    # Step 6: Remove internal fields from anomalies.
    report_anomalies = [
        {
            "metric": anomaly["metric"],
            "value": round(anomaly["value"], 2),
            "threshold": round(anomaly["threshold"], 2),
            "severity": anomaly["severity"],
            "description": anomaly["description"],
        }
        for anomaly in anomalies
    ]

    # Step 7: Assemble the final report.
    report = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "insights": insights,
        "anomalies": report_anomalies,
        "recommendations": recommendations,
        "service_status_summary": service_status_summary,
    }

    # Step 8: Write the report to the output JSON file.
    with open(OUTPUT_PATH, "w", encoding="utf-8") as file:
        json.dump(report, file, indent=4, ensure_ascii=False)

    print(f"Report successfully generated: {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
