#!/usr/bin/env bash
set -euo pipefail

URL="${GRAPHBRIDGE_URL:-http://localhost:9108}"

curl -X POST "$URL/ingest?source=orders" \
  -H 'Content-Type: application/json' \
  -d '{"orders": 25, "failed": 2, "revenue": 540.50, "latency_ms": 184}'

echo
