from __future__ import annotations

import shutil
from pathlib import Path

import typer
import uvicorn
from rich.console import Console

from .config import load_config

app = typer.Typer(help="GraphBridge: connect anything to Grafana through Prometheus metrics.")
console = Console()


@app.command()
def serve(
    config: str = typer.Option("config.yaml", "--config", "-c", help="Path to GraphBridge YAML config."),
    host: str | None = typer.Option(None, "--host", help="Override host."),
    port: int | None = typer.Option(None, "--port", help="Override port."),
    reload: bool = typer.Option(False, "--reload", help="Enable Uvicorn reload for development."),
) -> None:
    """Start the GraphBridge server."""
    import os

    os.environ["GRAPHBRIDGE_CONFIG"] = config
    cfg = load_config(config)
    run_host = host or cfg.server.host
    run_port = port or cfg.server.port
    console.print(f"[bold cyan]GraphBridge[/] running on http://{run_host}:{run_port}")
    console.print(f"Config: {Path(config).resolve()}")
    uvicorn.run("graphbridge.main:app", host=run_host, port=run_port, reload=reload)


@app.command()
def init(path: str = typer.Argument("config.yaml", help="Where to create the config file.")) -> None:
    """Create a starter config.yaml file."""
    destination = Path(path)
    if destination.exists():
        raise typer.BadParameter(f"File already exists: {destination}")
    package_root = Path(__file__).resolve().parents[2]
    sample = package_root / "config.example.yaml"
    if sample.exists():
        shutil.copy(sample, destination)
    else:
        destination.write_text(
            "server:\n  host: 0.0.0.0\n  port: 9108\n\nsources: []\n",
            encoding="utf-8",
        )
    console.print(f"Created [green]{destination}[/]")


@app.command("check-config")
def check_config(config: str = typer.Option("config.yaml", "--config", "-c")) -> None:
    """Validate and print basic config information."""
    cfg = load_config(config)
    console.print(f"Config path: {cfg.path}")
    console.print(f"Server: {cfg.server.host}:{cfg.server.port}")
    console.print(f"Sources: {len(cfg.sources)}")
    for source in cfg.sources:
        console.print(f"- {source.name} ({source.type}) every {source.interval_seconds}s")


if __name__ == "__main__":
    app()
