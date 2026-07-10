FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    GRAPHBRIDGE_CONFIG=/app/config.yaml

WORKDIR /app

COPY pyproject.toml README.md LICENSE ./
COPY src ./src
COPY config.example.yaml ./config.yaml
COPY examples ./examples

RUN pip install --no-cache-dir -e .

EXPOSE 9108

CMD ["graphbridge", "serve", "--config", "/app/config.yaml", "--host", "0.0.0.0", "--port", "9108"]
