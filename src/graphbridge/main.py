from __future__ import annotations

import os
import random
import time
from contextlib import asynccontextmanager
from typing import Any

from fastapi import Body, FastAPI, HTTPException, Query, Response
from fastapi.responses import HTMLResponse

from .collectors import SourceRunner
from .config import load_config
from .metrics import MetricsStore
from .utils import flatten_numeric_values, sanitize_source

CONFIG = load_config(os.getenv("GRAPHBRIDGE_CONFIG"))
METRICS = MetricsStore(CONFIG.settings)
RUNNER = SourceRunner(CONFIG, METRICS)


@asynccontextmanager
async def lifespan(app: FastAPI):
    await RUNNER.start()
    try:
        yield
    finally:
        await RUNNER.stop()


app = FastAPI(
    title="GraphBridge",
    description="Connect APIs, webhooks, JSON files, and CSV files to Grafana through Prometheus metrics.",
    version="0.1.0",
    lifespan=lifespan,
)


@app.get("/", response_class=HTMLResponse)
def home() -> str:
    sources = METRICS.sources_payload()
    source_rows = "".join(
        f"<tr><td>{item['name']}</td><td>{item['type']}</td><td>{'UP' if item['up'] else 'DOWN'}</td><td>{item['last_sample_count']}</td></tr>"
        for item in sources
    ) or "<tr><td colspan='4'>No sources loaded yet. Send data to /ingest or edit config.yaml.</td></tr>"
    return f"""
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>GraphBridge</title>
  <style>
    body {{ font-family: Inter, Arial, sans-serif; background: #07111f; color: #e8f3ff; margin: 0; }}
    .wrap {{ max-width: 960px; margin: 0 auto; padding: 44px 20px; }}
    .hero {{ border: 1px solid rgba(100, 200, 255, .25); background: linear-gradient(135deg, rgba(18, 132, 255, .18), rgba(35, 255, 180, .08)); border-radius: 24px; padding: 32px; box-shadow: 0 20px 70px rgba(0,0,0,.32); }}
    h1 {{ font-size: 42px; margin: 0 0 10px; }}
    p {{ color: #b8c7d9; line-height: 1.6; }}
    code, pre {{ background: rgba(255,255,255,.08); color: #dff7ff; border-radius: 10px; }}
    pre {{ padding: 16px; overflow:auto; }}
    a {{ color: #6ee7ff; }}
    table {{ width: 100%; border-collapse: collapse; margin-top: 20px; }}
    th, td {{ border-bottom: 1px solid rgba(255,255,255,.12); text-align: left; padding: 12px; }}
    .cards {{ display:grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 14px; margin: 24px 0; }}
    .card {{ border: 1px solid rgba(255,255,255,.12); border-radius: 18px; padding: 18px; background: rgba(255,255,255,.05); }}
  </style>
</head>
<body>
  <div class="wrap">
    <div class="hero">
      <h1>GraphBridge</h1>
      <p>Connect APIs, webhooks, JSON files, and CSV files to Grafana through Prometheus metrics.</p>
      <pre>curl -X POST 'http://localhost:9108/ingest?source=orders' \\
  -H 'Content-Type: application/json' \\
  -d '{{"orders":25,"failed":2,"revenue":540.5}}'</pre>
      <p><a href="/metrics">View /metrics</a> · <a href="/api/sources">View source status</a> · <a href="/docs">API docs</a></p>
    </div>
    <div class="cards">
      <div class="card"><strong>Webhook</strong><p>Push any JSON payload and numeric fields become metrics.</p></div>
      <div class="card"><strong>REST API</strong><p>Poll JSON APIs from config.yaml and expose values to Prometheus.</p></div>
      <div class="card"><strong>Files</strong><p>Read JSON and CSV files from scripts, exports, or cron jobs.</p></div>
      <div class="card"><strong>Grafana</strong><p>Docker Compose includes Prometheus and a ready dashboard.</p></div>
    </div>
    <h2>Source status</h2>
    <table><thead><tr><th>Source</th><th>Type</th><th>Status</th><th>Last samples</th></tr></thead><tbody>{source_rows}</tbody></table>
  </div>
</body>
</html>
"""


@app.get("/health")
def health() -> dict[str, Any]:
    return {"status": "ok", "config_path": str(CONFIG.path), "sources": len(CONFIG.sources)}


@app.get("/metrics")
def metrics() -> Response:
    return Response(content=METRICS.as_text(), media_type=METRICS.content_type())


@app.post("/ingest")
def ingest(
    payload: Any = Body(...),
    source: str = Query("webhook", min_length=1, max_length=120),
) -> dict[str, Any]:
    source = sanitize_source(source, CONFIG.settings.max_label_length)
    try:
        values = flatten_numeric_values(
            payload,
            max_items=CONFIG.settings.max_numeric_values_per_payload,
            max_key_length=CONFIG.settings.max_label_length,
        )
        if not values:
            METRICS.record_ingest(source, "no_numeric_values")
            raise HTTPException(status_code=422, detail="Payload contains no numeric values")
        result = METRICS.update_values(source, values, source_type="webhook")
        METRICS.record_ingest(source, "ok")
        return {"ok": True, **result}
    except HTTPException:
        raise
    except Exception as exc:  # noqa: BLE001
        METRICS.record_ingest(source, "error")
        METRICS.mark_error(source, "webhook", str(exc))
        raise HTTPException(status_code=500, detail=str(exc)) from exc


@app.get("/api/sources")
def sources() -> dict[str, Any]:
    return {"sources": METRICS.sources_payload()}


@app.get("/demo/random")
def demo_random() -> dict[str, Any]:
    # Useful for local demos and Grafana screenshots.
    return {
        "orders": {
            "total": random.randint(90, 180),
            "failed": random.randint(0, 8),
            "pending": random.randint(2, 20),
        },
        "revenue": round(random.uniform(900, 2500), 2),
        "latency_ms": random.randint(120, 450),
        "active_users": random.randint(20, 90),
        "timestamp": int(time.time()),
    }
