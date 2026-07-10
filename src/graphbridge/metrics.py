from __future__ import annotations

import time
from dataclasses import asdict, dataclass

from prometheus_client import CONTENT_TYPE_LATEST, CollectorRegistry, Counter, Gauge, generate_latest

from .config import SettingsConfig
from .utils import sanitize_key, sanitize_source


@dataclass(slots=True)
class SourceStatus:
    name: str
    type: str
    up: bool = False
    last_success_at: float | None = None
    last_error_at: float | None = None
    last_error: str | None = None
    last_sample_count: int = 0
    last_keys: list[str] | None = None


class MetricsStore:
    def __init__(self, settings: SettingsConfig | None = None) -> None:
        self.settings = settings or SettingsConfig()
        prefix = sanitize_key(self.settings.metric_prefix)
        self.registry = CollectorRegistry(auto_describe=True)
        self.value = Gauge(
            f"{prefix}_value",
            "Numeric values collected by GraphBridge. Labels: source and key.",
            labelnames=("source", "key"),
            registry=self.registry,
        )
        self.source_up = Gauge(
            f"{prefix}_source_up",
            "Whether a configured or ingested GraphBridge source is healthy. 1 means up, 0 means down.",
            labelnames=("source",),
            registry=self.registry,
        )
        self.last_success = Gauge(
            f"{prefix}_source_last_success_timestamp_seconds",
            "Unix timestamp of the last successful update for a GraphBridge source.",
            labelnames=("source",),
            registry=self.registry,
        )
        self.last_error = Gauge(
            f"{prefix}_source_last_error_timestamp_seconds",
            "Unix timestamp of the last error for a GraphBridge source.",
            labelnames=("source",),
            registry=self.registry,
        )
        self.samples_total = Counter(
            f"{prefix}_samples_total",
            "Total numeric samples collected by GraphBridge.",
            labelnames=("source",),
            registry=self.registry,
        )
        self.ingest_requests_total = Counter(
            f"{prefix}_ingest_requests_total",
            "Total webhook ingest requests received by GraphBridge.",
            labelnames=("source", "status"),
            registry=self.registry,
        )
        self.statuses: dict[str, SourceStatus] = {}

    def register_source(self, name: str, source_type: str) -> None:
        source = sanitize_source(name, self.settings.max_label_length)
        if source not in self.statuses:
            self.statuses[source] = SourceStatus(name=source, type=source_type)
            self.source_up.labels(source=source).set(0)

    def update_values(self, source_name: str, values: dict[str, float], source_type: str = "webhook") -> dict[str, object]:
        source = sanitize_source(source_name, self.settings.max_label_length)
        self.register_source(source, source_type)
        max_items = self.settings.max_numeric_values_per_payload
        clipped_values = list(values.items())[:max_items]
        keys: list[str] = []
        for raw_key, value in clipped_values:
            key = sanitize_key(raw_key, self.settings.max_label_length)
            self.value.labels(source=source, key=key).set(float(value))
            keys.append(key)
        now = time.time()
        self.source_up.labels(source=source).set(1)
        self.last_success.labels(source=source).set(now)
        self.samples_total.labels(source=source).inc(len(clipped_values))
        self.statuses[source] = SourceStatus(
            name=source,
            type=source_type,
            up=True,
            last_success_at=now,
            last_error_at=self.statuses.get(source, SourceStatus(source, source_type)).last_error_at,
            last_error=self.statuses.get(source, SourceStatus(source, source_type)).last_error,
            last_sample_count=len(clipped_values),
            last_keys=keys,
        )
        return {"source": source, "sample_count": len(clipped_values), "keys": keys}

    def mark_error(self, source_name: str, source_type: str, error: str) -> None:
        source = sanitize_source(source_name, self.settings.max_label_length)
        previous = self.statuses.get(source, SourceStatus(source, source_type))
        now = time.time()
        self.source_up.labels(source=source).set(0)
        self.last_error.labels(source=source).set(now)
        self.statuses[source] = SourceStatus(
            name=source,
            type=source_type,
            up=False,
            last_success_at=previous.last_success_at,
            last_error_at=now,
            last_error=str(error)[:500],
            last_sample_count=previous.last_sample_count,
            last_keys=previous.last_keys,
        )

    def record_ingest(self, source_name: str, status: str) -> None:
        source = sanitize_source(source_name, self.settings.max_label_length)
        self.ingest_requests_total.labels(source=source, status=status).inc()

    def as_text(self) -> bytes:
        return generate_latest(self.registry)

    def content_type(self) -> str:
        return CONTENT_TYPE_LATEST

    def sources_payload(self) -> list[dict[str, object]]:
        return [asdict(status) for status in sorted(self.statuses.values(), key=lambda item: item.name)]
