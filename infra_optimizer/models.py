"""Data models for input records and the expected output report."""

from dataclasses import dataclass, field
from typing import Any


@dataclass
class ServiceStatus:
    database: str = "online"
    api_gateway: str = "online"
    cache: str = "online"


@dataclass
class InfraRecord:
    timestamp: str
    cpu_usage: int
    memory_usage: int
    latency_ms: int
    disk_usage: int
    network_in_kbps: int
    network_out_kbps: int
    io_wait: int
    thread_count: int
    active_connections: int
    error_rate: float
    uptime_seconds: int
    temperature_celsius: int
    power_consumption_watts: int
    service_status: ServiceStatus = field(default_factory=ServiceStatus)


@dataclass
class Anomaly:
    metric: str
    value: float
    threshold: float
    severity: str  # low | medium | high
    description: str


@dataclass
class Recommendation:
    id: str
    action: str
    target: str
    parameters: dict[str, Any] = field(default_factory=dict)
    benefit_estimate: str = ""


@dataclass
class Insights:
    average_latency_ms: float
    max_cpu_usage: int
    max_memory_usage: int
    error_rate: float
    uptime_seconds: int


@dataclass
class ServiceStatusSummary:
    online: list[str] = field(default_factory=list)
    degraded: list[str] = field(default_factory=list)
    offline: list[str] = field(default_factory=list)


@dataclass
class OutputReport:
    timestamp: str
    insights: Insights
    anomalies: list[Anomaly] = field(default_factory=list)
    recommendations: list[Recommendation] = field(default_factory=list)
    service_status_summary: ServiceStatusSummary = field(
        default_factory=ServiceStatusSummary
    )