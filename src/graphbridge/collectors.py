from __future__ import annotations

import asyncio
import csv
import json
from pathlib import Path
from typing import Any

import httpx

from .config import GraphBridgeConfig, SourceConfig
from .metrics import MetricsStore
from .utils import dig_json_path, flatten_numeric_values, is_number, sanitize_key


class SourceRunner:
    def __init__(self, config: GraphBridgeConfig, metrics: MetricsStore) -> None:
        self.config = config
        self.metrics = metrics
        self._tasks: list[asyncio.Task[None]] = []
        self._stop_event = asyncio.Event()

    async def start(self) -> None:
        for source in self.config.sources:
            if not source.enabled:
                continue
            self.metrics.register_source(source.name, source.type)
            task = asyncio.create_task(self._run_source_loop(source), name=f"graphbridge:{source.name}")
            self._tasks.append(task)

    async def stop(self) -> None:
        self._stop_event.set()
        for task in self._tasks:
            task.cancel()
        await asyncio.gather(*self._tasks, return_exceptions=True)
        self._tasks.clear()

    async def _run_source_loop(self, source: SourceConfig) -> None:
        while not self._stop_event.is_set():
            try:
                values = await self.collect_once(source)
                self.metrics.update_values(source.name, values, source.type)
            except Exception as exc:  # noqa: BLE001 - product-friendly error visibility
                self.metrics.mark_error(source.name, source.type, str(exc))
            try:
                await asyncio.wait_for(self._stop_event.wait(), timeout=source.interval_seconds)
            except asyncio.TimeoutError:
                pass

    async def collect_once(self, source: SourceConfig) -> dict[str, float]:
        if source.type == "rest":
            return await self._collect_rest(source)
        if source.type == "file":
            return await asyncio.to_thread(self._collect_file, source)
        raise ValueError(f"Unsupported source type: {source.type}")

    async def _collect_rest(self, source: SourceConfig) -> dict[str, float]:
        if not source.url:
            raise ValueError("REST source is missing url")
        async with httpx.AsyncClient(timeout=source.timeout_seconds) as client:
            response = await client.request(source.method, source.url, headers=source.headers)
            response.raise_for_status()
            data = response.json()
        data = dig_json_path(data, source.json_path)
        values = flatten_numeric_values(
            data,
            max_items=self.config.settings.max_numeric_values_per_payload,
            max_key_length=self.config.settings.max_label_length,
        )
        if not values:
            raise ValueError("REST source returned no numeric values")
        return values

    def _collect_file(self, source: SourceConfig) -> dict[str, float]:
        if not source.path:
            raise ValueError("File source is missing path")
        path = Path(source.path)
        if not path.is_absolute() and self.config.path:
            path = self.config.path.parent / path
        if not path.exists():
            raise FileNotFoundError(str(path))

        file_format = (source.format or path.suffix.lstrip(".")).lower()
        if file_format == "json":
            return self._collect_json_file(path)
        if file_format == "csv":
            return self._collect_csv_file(path, source)
        raise ValueError(f"Unsupported file format: {file_format}")

    def _collect_json_file(self, path: Path) -> dict[str, float]:
        data = json.loads(path.read_text(encoding="utf-8"))
        values = flatten_numeric_values(
            data,
            max_items=self.config.settings.max_numeric_values_per_payload,
            max_key_length=self.config.settings.max_label_length,
        )
        if not values:
            raise ValueError("JSON file contains no numeric values")
        return values

    def _collect_csv_file(self, path: Path, source: SourceConfig) -> dict[str, float]:
        with path.open("r", encoding="utf-8", newline="") as handle:
            reader = csv.DictReader(handle)
            rows = list(reader)

        values: dict[str, float] = {"row_count": float(len(rows))}
        key_col = source.csv_key_column
        value_col = source.csv_value_column

        if key_col and value_col:
            for row in rows:
                metric_name = row.get(key_col)
                metric_value = row.get(value_col)
                if metric_name and is_number(metric_value):
                    values[sanitize_key(metric_name, self.config.settings.max_label_length)] = float(metric_value)
            return values

        # Fallback: aggregate all numeric columns as sums and keep last values.
        sums: dict[str, float] = {}
        last_values: dict[str, float] = {}
        for row in rows:
            for key, value in row.items():
                if is_number(value):
                    clean_key = sanitize_key(key, self.config.settings.max_label_length)
                    numeric = float(value)
                    sums[f"{clean_key}_sum"] = sums.get(f"{clean_key}_sum", 0.0) + numeric
                    last_values[f"{clean_key}_last"] = numeric
        values.update(sums)
        values.update(last_values)
        if len(values) == 1:
            raise ValueError("CSV file contains no numeric values")
        return values
