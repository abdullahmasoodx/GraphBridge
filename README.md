# GraphBridge

## Screenshot

![GraphBridge Grafana Dashboard](assets/screenshots/dashboard.png)
**Connect any app, API, webhook, JSON file, or CSV file to Grafana in minutes.**

GraphBridge is a lightweight developer tool that receives custom metrics from your applications and exposes them in a Prometheus-compatible `/metrics` endpoint. Prometheus scrapes GraphBridge, and Grafana displays the data in dashboards.

This project is useful when you have application data, business metrics, stream stats, queue counts, orders, users, revenue, errors, or custom values that you want to visualize in Grafana without building a custom Prometheus exporter from scratch.

---

## What We Built

GraphBridge is a simple bridge between your code and Grafana.

```text
Your App / API / Webhook / File
        ↓
    GraphBridge
        ↓
 Prometheus /metrics
        ↓
     Grafana
```

Included in this project:

- FastAPI backend
- Webhook ingest API
- Prometheus metrics endpoint
- REST API polling support
- JSON file polling support
- CSV file polling support
- Dockerfile
- Docker Compose setup
- Prometheus configuration
- Grafana auto-provisioning
- Ready Grafana dashboard
- Example metrics
- Developer-friendly API examples

---

## Why GraphBridge?

Normally, connecting custom application data to Grafana requires learning Prometheus exporters, metric naming, scraping, dashboard JSON, and provisioning.

GraphBridge makes the flow simple:

```text
Send JSON numbers → GraphBridge → Grafana charts
```

Example:

```json
{
  "users": 100,
  "orders": 25,
  "errors": 2,
  "revenue": 540.50
}
```

GraphBridge converts it into Prometheus metrics:

```text
graphbridge_value{source="my_app",key="users"} 100
graphbridge_value{source="my_app",key="orders"} 25
graphbridge_value{source="my_app",key="errors"} 2
graphbridge_value{source="my_app",key="revenue"} 540.5
```

---

## Use Cases

You can use GraphBridge for:

- Laravel app metrics
- FastAPI app metrics
- Node.js app metrics
- Business dashboards
- Order/revenue dashboards
- Queue/job monitoring
- Domain/DNS status monitoring
- FFmpeg stream stats
- API health monitoring
- Cron job reporting
- IoT/webhook data
- CSV/JSON file metrics
- Internal admin dashboards

---

## Tech Stack

- Python
- FastAPI
- Prometheus Python client
- Docker
- Docker Compose
- Prometheus
- Grafana

---

## Project Structure

```text
graphbridge-product/
├── app/
│   ├── main.py
│   ├── config.py
│   ├── metrics.py
│   └── pollers/
│       ├── rest.py
│       ├── json_file.py
│       └── csv_file.py
├── examples/
│   ├── sample-metrics.json
│   └── sample-metrics.csv
├── grafana/
│   ├── dashboards/
│   │   └── graphbridge-overview.json
│   └── provisioning/
│       ├── dashboards/
│       └── datasources/
├── prometheus/
│   └── prometheus.yml
├── config.example.yaml
├── config.yaml
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
└── README.md
```

---

## Requirements

Before running the project, install:

- Docker
- Docker Compose

You do not need to install Grafana or Prometheus manually. Docker Compose starts everything for you.

---

## Quick Start

Clone the repository:

```bash
git clone https://github.com/YOUR_USERNAME/graphbridge.git
cd graphbridge
```

Copy the example config:

```bash
cp config.example.yaml config.yaml
```

Start the full stack:

```bash
docker compose up --build
```

This will start:

| Service | URL |
|---|---|
| GraphBridge API | http://localhost:9108 |
| Metrics endpoint | http://localhost:9108/metrics |
| Prometheus | http://localhost:9090 |
| Grafana | http://localhost:3000 |

Grafana login:

```text
Username: admin
Password: admin
```

After login, open the dashboard:

```text
GraphBridge Overview
```

---

## Run on Windows PowerShell

Open PowerShell inside the project folder:

```powershell
cd E:\your-folder\graphbridge-product
```

Start the containers:

```powershell
docker compose up --build
```

If Grafana port `3000` is already used, edit `docker-compose.yml`:

```yaml
grafana:
  ports:
    - "3001:3000"
```

Then open Grafana at:

```text
http://localhost:3001
```

---

## API Endpoints

### Health Check

```http
GET /
```

Example:

```bash
curl http://localhost:9108
```

### Ingest Metrics

```http
POST /ingest?source=my_app
```

Body must be JSON with numeric values.

Example:

```json
{
  "users": 100,
  "orders": 25,
  "errors": 2,
  "revenue": 540.50
}
```

### Prometheus Metrics

```http
GET /metrics
```

Example:

```bash
curl http://localhost:9108/metrics
```

---

## Test Ingest API

### Linux / Mac / Git Bash

```bash
curl -X POST "http://localhost:9108/ingest?source=test_app" \
  -H "Content-Type: application/json" \
  -d '{"users":100,"orders":25,"errors":2,"revenue":540.50}'
```

### Windows PowerShell

PowerShell uses `curl` as an alias for `Invoke-WebRequest`, so use `curl.exe`:

```powershell
curl.exe -X POST "http://localhost:9108/ingest?source=test_app" -H "Content-Type: application/json" -d "{\"users\":100,\"orders\":25,\"errors\":2,\"revenue\":540.50}"
```

Or use native PowerShell:

```powershell
Invoke-RestMethod -Method POST -Uri "http://localhost:9108/ingest?source=test_app" -ContentType "application/json" -Body '{"users":100,"orders":25,"errors":2,"revenue":540.50}'
```

Now open:

```text
http://localhost:9108/metrics
```

You should see:

```text
graphbridge_value{source="test_app",key="users"} 100
graphbridge_value{source="test_app",key="orders"} 25
graphbridge_value{source="test_app",key="errors"} 2
graphbridge_value{source="test_app",key="revenue"} 540.5
```

---

## Sample Data

### Laravel App Metrics

```powershell
curl.exe -X POST "http://localhost:9108/ingest?source=laravel_app" -H "Content-Type: application/json" -d "{\"total_users\":1200,\"active_users\":85,\"orders_today\":42,\"failed_jobs\":3,\"queue_pending\":17,\"revenue_today\":9840}"
```

### FFmpeg Stream Metrics

```powershell
curl.exe -X POST "http://localhost:9108/ingest?source=ffmpeg_stream" -H "Content-Type: application/json" -d "{\"fps\":29.97,\"bitrate_kbps\":4200,\"dropped_frames\":5,\"audio_present\":1,\"video_present\":1,\"latency_ms\":850}"
```

### Domain Business Metrics

```powershell
curl.exe -X POST "http://localhost:9108/ingest?source=domain_app" -H "Content-Type: application/json" -d "{\"domains_total\":300,\"dns_pending\":12,\"dns_failed\":2,\"renewals_due\":18,\"payments_today\":7,\"revenue_today\":24500}"
```

### API Health Metrics

```powershell
curl.exe -X POST "http://localhost:9108/ingest?source=api_health" -H "Content-Type: application/json" -d "{\"requests_total\":5000,\"errors_total\":21,\"avg_response_ms\":180,\"uptime\":1}"
```

---

## Connect Laravel to GraphBridge

Add this to `.env`:

```env
GRAPHBRIDGE_URL=http://localhost:9108
```

Add this to `config/services.php`:

```php
'graphbridge' => [
    'url' => env('GRAPHBRIDGE_URL', 'http://localhost:9108'),
],
```

Create a Laravel command:

```bash
php artisan make:command SendGraphBridgeMetrics
```

Example command:

```php
<?php

namespace App\Console\Commands;

use Illuminate\Console\Command;
use Illuminate\Support\Facades\Http;
use Illuminate\Support\Facades\DB;
use App\Models\User;
use App\Models\Order;

class SendGraphBridgeMetrics extends Command
{
    protected $signature = 'graphbridge:metrics';
    protected $description = 'Send app metrics to GraphBridge';

    public function handle()
    {
        Http::post(config('services.graphbridge.url') . '/ingest?source=laravel_app', [
            'total_users' => User::count(),
            'orders_today' => Order::whereDate('created_at', today())->count(),
            'failed_jobs' => DB::table('failed_jobs')->count(),
            'queue_pending' => DB::table('jobs')->count(),
            'revenue_today' => Order::whereDate('created_at', today())->sum('total'),
        ]);

        $this->info('Metrics sent to GraphBridge');

        return Command::SUCCESS;
    }
}
```

Add schedule in `app/Console/Kernel.php`:

```php
protected function schedule(Schedule $schedule)
{
    $schedule->command('graphbridge:metrics')->everyMinute();
}
```

Run manually:

```bash
php artisan graphbridge:metrics
```

---

## Connect FastAPI / Python to GraphBridge

```python
import requests

requests.post(
    "http://localhost:9108/ingest?source=fastapi_app",
    json={
        "requests_total": 1500,
        "errors_total": 12,
        "avg_response_ms": 220,
        "active_users": 48,
    },
    timeout=5,
)
```

---

## Connect Node.js to GraphBridge

```js
await fetch("http://localhost:9108/ingest?source=node_app", {
  method: "POST",
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify({
    requests_total: 1500,
    errors_total: 12,
    avg_response_ms: 220,
    active_users: 48
  })
});
```

---

## Connect Any REST API

You can configure GraphBridge to poll a REST API.

Example `config.yaml`:

```yaml
app:
  name: GraphBridge
  scrape_interval_seconds: 15

sources:
  - name: orders_api
    type: rest
    url: https://example.com/api/stats
    interval_seconds: 30
```

If the API returns:

```json
{
  "orders": 200,
  "failed": 5,
  "revenue": 10000
}
```

GraphBridge will expose:

```text
graphbridge_value{source="orders_api",key="orders"} 200
graphbridge_value{source="orders_api",key="failed"} 5
graphbridge_value{source="orders_api",key="revenue"} 10000
```

---

## Connect JSON File

Example `config.yaml`:

```yaml
sources:
  - name: local_json
    type: json_file
    path: /app/examples/sample-metrics.json
    interval_seconds: 10
```

Example JSON file:

```json
{
  "users": 100,
  "orders": 25,
  "errors": 2
}
```

---

## Connect CSV File

Example `config.yaml`:

```yaml
sources:
  - name: local_csv
    type: csv_file
    path: /app/examples/sample-metrics.csv
    interval_seconds: 10
```

Example CSV:

```csv
key,value
users,100
orders,25
errors,2
revenue,540.50
```

---

## Docker Notes

If your app is running on your host machine, use:

```text
http://localhost:9108
```

If your app is running inside the same Docker Compose network, use:

```text
http://graphbridge:9108
```

Example Docker Compose service:

```yaml
my_laravel_app:
  build: .
  environment:
    GRAPHBRIDGE_URL: http://graphbridge:9108
```

---

## Prometheus

Prometheus is configured to scrape GraphBridge from:

```text
http://graphbridge:9108/metrics
```

Prometheus config file:

```text
prometheus/prometheus.yml
```

Example scrape config:

```yaml
scrape_configs:
  - job_name: "graphbridge"
    static_configs:
      - targets: ["graphbridge:9108"]
```

---

## Grafana

Grafana is auto-provisioned with:

- Prometheus datasource
- GraphBridge dashboard

Default login:

```text
admin / admin
```

Dashboard name:

```text
GraphBridge Overview
```

---

## Example Grafana Queries

Show all values:

```promql
graphbridge_value
```

Show Laravel app metrics:

```promql
graphbridge_value{source="laravel_app"}
```

Show only orders today:

```promql
graphbridge_value{source="laravel_app",key="orders_today"}
```

Show failed jobs:

```promql
graphbridge_value{source="laravel_app",key="failed_jobs"}
```

Show stream FPS:

```promql
graphbridge_value{source="ffmpeg_stream",key="fps"}
```

---

## Troubleshooting

### GraphBridge works but Grafana does not open

Check containers:

```bash
docker ps -a
```

Check Grafana logs:

```bash
docker logs graphbridge-grafana
```

If port `3000` is busy, change Grafana port in `docker-compose.yml`:

```yaml
ports:
  - "3001:3000"
```

Then open:

```text
http://localhost:3001
```

---

### Docker mount error: not a directory

If you see an error like:

```text
Are you trying to mount a directory onto a file?
```

Make sure `config.yaml` exists as a real file.

Create it:

```bash
cp config.example.yaml config.yaml
```

On Windows, you can create it manually:

```powershell
notepad config.yaml
```

Example:

```yaml
app:
  name: GraphBridge
  scrape_interval_seconds: 15

sources: []
```

Make sure `docker-compose.yml` mounts it like this:

```yaml
volumes:
  - ./config.yaml:/app/config.yaml:ro
```

---

### PowerShell curl error

PowerShell aliases `curl` to `Invoke-WebRequest`.

Use:

```powershell
curl.exe
```

or:

```powershell
Invoke-RestMethod
```

Correct PowerShell example:

```powershell
curl.exe -X POST "http://localhost:9108/ingest?source=test_app" -H "Content-Type: application/json" -d "{\"users\":100,\"orders\":25}"
```

---

### Metrics not showing in Grafana

Check these:

1. Open GraphBridge metrics:

```text
http://localhost:9108/metrics
```

2. Open Prometheus:

```text
http://localhost:9090
```

3. Search query:

```promql
graphbridge_value
```

4. Check Prometheus targets:

```text
http://localhost:9090/targets
```

GraphBridge target should be `UP`.

---

## Limitations

Current MVP supports numeric metric values only.

Good:

```json
{
  "orders": 25,
  "errors": 2,
  "revenue": 540.50
}
```

Not supported yet:

```json
{
  "status": "running",
  "name": "my app"
}
```

For status values, use numbers:

```json
{
  "app_online": 1,
  "payment_service_up": 1,
  "queue_worker_running": 1
}
```

---

## Roadmap

Planned future features:

- Web UI for adding sources
- Authentication token for ingest API
- Loki log support
- PostgreSQL/MySQL connector
- Redis connector
- Docker logs connector
- FFmpeg stream monitor template
- Laravel package
- Node.js SDK
- Python SDK
- Alert rules
- Dashboard generator
- Hosted version
- Grafana plugin version

---

## Product Ideas Built on GraphBridge

This project can become:

- Open-source developer tool
- SaaS monitoring product
- Laravel monitoring dashboard
- FFmpeg stream monitoring dashboard
- Business metrics dashboard
- Grafana connector boilerplate
- Paid custom monitoring setup service

---

## Security Notes

GraphBridge is designed for local/internal monitoring.

For production use:

- Put it behind a private network
- Add API authentication
- Do not expose `/ingest` publicly without protection
- Use HTTPS through a reverse proxy
- Do not send private customer data
- Send numeric operational metrics only

---

## License

MIT License

You can use, modify, and share this project.

---

## Author

Built by **Abdullah Masood**

If you like this project, consider starring the repository and sharing your feedback.
