# GraphBridge API

## `GET /health`

Returns service health.

```json
{
  "status": "ok",
  "config_path": "config.yaml",
  "sources": 3
}
```

## `GET /metrics`

Returns Prometheus metrics.

Prometheus scrape example:

```yaml
scrape_configs:
  - job_name: graphbridge
    static_configs:
      - targets: ["graphbridge:9108"]
```

## `POST /ingest?source=name`

Accepts arbitrary JSON and extracts numeric values.

```bash
curl -X POST 'http://localhost:9108/ingest?source=orders' \
  -H 'Content-Type: application/json' \
  -d '{"orders":25,"failed":2,"revenue":540.5}'
```

Response:

```json
{
  "ok": true,
  "source": "orders",
  "sample_count": 3,
  "keys": ["orders", "failed", "revenue"]
}
```

## `GET /api/sources`

Returns current source status.

## `GET /demo/random`

Returns random demo data for dashboards.
