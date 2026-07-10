from __future__ import annotations

import math
import re
from collections.abc import Mapping, Sequence
from typing import Any

_KEY_CLEAN_RE = re.compile(r"[^a-zA-Z0-9_:]")
_MULTI_UNDERSCORE_RE = re.compile(r"_+")


def sanitize_key(value: str, max_length: int = 120) -> str:
    """Convert arbitrary JSON/file keys into stable label-friendly values."""
    value = str(value).strip().replace(".", "_").replace("-", "_")
    value = _KEY_CLEAN_RE.sub("_", value)
    value = _MULTI_UNDERSCORE_RE.sub("_", value).strip("_").lower()
    if not value:
        value = "value"
    return value[:max_length]


def sanitize_source(value: str, max_length: int = 120) -> str:
    value = sanitize_key(value, max_length=max_length)
    return value or "default"


def is_number(value: Any) -> bool:
    if isinstance(value, bool):
        return False
    if isinstance(value, (int, float)):
        return math.isfinite(float(value))
    if isinstance(value, str):
        value = value.strip()
        if not value:
            return False
        try:
            parsed = float(value)
            return math.isfinite(parsed)
        except ValueError:
            return False
    return False


def to_float(value: Any) -> float:
    return float(value)


def dig_json_path(data: Any, json_path: str | None) -> Any:
    """Resolve a simple dotted path such as data.stats.orders."""
    if not json_path:
        return data
    current = data
    for part in json_path.split("."):
        part = part.strip()
        if part == "":
            continue
        if isinstance(current, Mapping):
            current = current.get(part)
        elif isinstance(current, Sequence) and not isinstance(current, (str, bytes, bytearray)):
            try:
                current = current[int(part)]
            except (ValueError, IndexError):
                return None
        else:
            return None
    return current


def flatten_numeric_values(
    data: Any,
    prefix: str = "",
    *,
    max_items: int = 200,
    max_key_length: int = 120,
) -> dict[str, float]:
    """Flatten nested JSON-like structures and keep only numeric values."""
    output: dict[str, float] = {}

    def walk(value: Any, path: str) -> None:
        if len(output) >= max_items:
            return
        if is_number(value):
            key = sanitize_key(path or "value", max_length=max_key_length)
            output[key] = to_float(value)
            return
        if isinstance(value, Mapping):
            for child_key, child_value in value.items():
                child_path = f"{path}_{child_key}" if path else str(child_key)
                walk(child_value, child_path)
                if len(output) >= max_items:
                    break
        elif isinstance(value, Sequence) and not isinstance(value, (str, bytes, bytearray)):
            # For arrays, use indexes only when the array contains objects or nested data.
            # This avoids creating unstable high-cardinality labels from large arrays.
            for index, child_value in enumerate(value[:max_items]):
                child_path = f"{path}_{index}" if path else str(index)
                walk(child_value, child_path)
                if len(output) >= max_items:
                    break

    walk(data, prefix)
    return output
