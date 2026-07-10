from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml


@dataclass(slots=True)
class ServerConfig:
    host: str = "0.0.0.0"
    port: int = 9108


@dataclass(slots=True)
class SettingsConfig:
    metric_prefix: str = "graphbridge"
    max_label_length: int = 120
    max_numeric_values_per_payload: int = 200


@dataclass(slots=True)
class SourceConfig:
    name: str
    type: str
    interval_seconds: int = 30
    enabled: bool = True

    # REST source
    url: str | None = None
    method: str = "GET"
    headers: dict[str, str] = field(default_factory=dict)
    timeout_seconds: int = 10
    json_path: str | None = None

    # File source
    path: str | None = None
    format: str | None = None
    csv_key_column: str | None = None
    csv_value_column: str | None = None


@dataclass(slots=True)
class GraphBridgeConfig:
    server: ServerConfig = field(default_factory=ServerConfig)
    settings: SettingsConfig = field(default_factory=SettingsConfig)
    sources: list[SourceConfig] = field(default_factory=list)
    path: Path | None = None


def _as_int(value: Any, default: int) -> int:
    try:
        return int(value)
    except (TypeError, ValueError):
        return default


def load_config(path: str | os.PathLike[str] | None = None) -> GraphBridgeConfig:
    config_path = Path(path or os.getenv("GRAPHBRIDGE_CONFIG", "config.yaml"))
    if not config_path.exists():
        return GraphBridgeConfig(path=config_path)

    raw = yaml.safe_load(config_path.read_text(encoding="utf-8")) or {}

    server_raw = raw.get("server", {}) or {}
    settings_raw = raw.get("settings", {}) or {}

    server = ServerConfig(
        host=str(os.getenv("GRAPHBRIDGE_HOST", server_raw.get("host", "0.0.0.0"))),
        port=_as_int(os.getenv("GRAPHBRIDGE_PORT", server_raw.get("port", 9108)), 9108),
    )
    settings = SettingsConfig(
        metric_prefix=str(settings_raw.get("metric_prefix", "graphbridge")),
        max_label_length=_as_int(settings_raw.get("max_label_length", 120), 120),
        max_numeric_values_per_payload=_as_int(settings_raw.get("max_numeric_values_per_payload", 200), 200),
    )

    sources: list[SourceConfig] = []
    for item in raw.get("sources", []) or []:
        if not isinstance(item, dict):
            continue
        name = str(item.get("name", "")).strip()
        source_type = str(item.get("type", "")).strip().lower()
        if not name or not source_type:
            continue
        sources.append(
            SourceConfig(
                name=name,
                type=source_type,
                interval_seconds=max(1, _as_int(item.get("interval_seconds", 30), 30)),
                enabled=bool(item.get("enabled", True)),
                url=item.get("url"),
                method=str(item.get("method", "GET")).upper(),
                headers={str(k): str(v) for k, v in (item.get("headers") or {}).items()},
                timeout_seconds=max(1, _as_int(item.get("timeout_seconds", 10), 10)),
                json_path=item.get("json_path"),
                path=item.get("path"),
                format=(str(item.get("format")).lower() if item.get("format") else None),
                csv_key_column=item.get("csv_key_column"),
                csv_value_column=item.get("csv_value_column"),
            )
        )

    return GraphBridgeConfig(server=server, settings=settings, sources=sources, path=config_path)
