"""Recommendation node: generate infrastructure optimization actions.

A recommendation is generated once per anomaly episode, rather than
for every abnormal observation.

An anomaly episode begins when a metric exceeds its threshold after
having previously been normal (or when it is abnormal for the first time).

The episode ends when the metric returns to a normal state.

This approach prevents the system from generating duplicate
recommendations for the same persistent problem, while allowing
a new recommendation if the problem reappears later.
"""


def generate_recommendations(data, anomalies):
    """Generate one recommendation for each new anomaly episode.

    Args:
        data: Chronologically ordered infrastructure observations.
        anomalies: Detected anomalies (five public fields only).

    Returns:
        A list of structured optimization recommendations.
    """

    recommendations = []

    # Metrics that were already anomalous in the previous observation.
    active_metrics = set()

    recommendation_rules = {
        "cpu_usage": {
            "action": "Optimize CPU-intensive processes or scale computing resources.",
            "target": "CPU",
            "benefit_estimate": "Reduce CPU utilization and improve processing capacity."
        },
        "memory_usage": {
            "action": "Optimize memory consumption or increase available RAM.",
            "target": "Memory",
            "benefit_estimate": "Reduce memory pressure and prevent memory exhaustion."
        },
        "latency_ms": {
            "action": "Investigate network delays and optimize service response times.",
            "target": "Application response time",
            "benefit_estimate": "Reduce latency and improve service responsiveness."
        },
        "disk_usage": {
            "action": "Remove unused files or increase storage capacity.",
            "target": "Disk storage",
            "benefit_estimate": "Free disk space and reduce the risk of storage exhaustion."
        },
        "error_rate": {
            "action": "Investigate application errors and review service logs.",
            "target": "Application reliability",
            "benefit_estimate": "Reduce application errors and improve service reliability."
        },
        "temperature_celsius": {
            "action": "Check server cooling systems and improve ventilation.",
            "target": "Server temperature",
            "benefit_estimate": "Reduce overheating risks and improve hardware reliability."
        }
    }

    # The supplied anomalies are flat and in chronological order. Match each
    # one to the observation it came from, consuming anomalies as we go so
    # that identical values in different records are not confused.
    remaining_anomalies = list(anomalies)

    for record in data:
        current_metrics = set()
        matched = []

        for anomaly in remaining_anomalies:
            metric = anomaly["metric"]

            # At most one anomaly per metric per observation.
            if metric in current_metrics:
                continue

            # An anomaly belongs to this observation when its value matches
            # the observed value of that metric in the record.
            if metric in record and record.get(metric) == anomaly.get("value"):
                current_metrics.add(metric)
                matched.append(anomaly)

        for anomaly in matched:
            remaining_anomalies.remove(anomaly)

        for anomaly in matched:
            metric = anomaly["metric"]

            # If the metric was already abnormal in the previous observation,
            # this anomaly belongs to the same episode: skip it.
            if metric in active_metrics:
                continue

            # Ignore metrics for which no recommendation rule exists.
            rule = recommendation_rules.get(metric)
            if rule is None:
                continue

            recommendation = {
                "id": f"REC-{len(recommendations) + 1:03d}",
                "action": rule["action"],
                "target": rule["target"],
                "parameters": {
                    "threshold": round(anomaly["threshold"], 2),
                    "observed_value": round(anomaly["value"], 2)
                },
                "benefit_estimate": rule["benefit_estimate"]
            }

            recommendations.append(recommendation)

        # Update active metrics: a metric absent from current_metrics has
        # returned to normal, closing its previous episode.
        active_metrics = current_metrics

    return recommendations
