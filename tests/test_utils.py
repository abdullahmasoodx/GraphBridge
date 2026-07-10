from graphbridge.utils import flatten_numeric_values, sanitize_key


def test_sanitize_key():
    assert sanitize_key("Orders Total") == "orders_total"
    assert sanitize_key("api.latency-ms") == "api_latency_ms"


def test_flatten_numeric_values():
    payload = {
        "orders": {"total": 10, "failed": 2},
        "name": "demo",
        "latency_ms": "120.5",
        "active": True,
    }
    values = flatten_numeric_values(payload)
    assert values["orders_total"] == 10
    assert values["orders_failed"] == 2
    assert values["latency_ms"] == 120.5
    assert "active" not in values
