import json
from pathlib import Path

import typer

from .catalogue.search import SearchFilters
from .catalogue.sync import sync_openneuro
from .client import Client
from .connectors.openneuro import OpenNeuroConnector
from .schemas.modalities import SUPPORTED_MODALITIES

app = typer.Typer(help="Local-first neuroscience dataset discovery.")


@app.command()
def search(
    catalogue: Path = typer.Option(..., exists=True, readable=True, help="Catalogue JSONL file"),
    query: str | None = typer.Option(None),
    modality: str | None = typer.Option(None),
    source: str | None = typer.Option(None),
    min_participants: int | None = typer.Option(None, min=0),
    include_unknown: bool = typer.Option(False),
    json_output: bool = typer.Option(False, "--json"),
) -> None:
    filters = SearchFilters(query, modality, source, min_participants, include_unknown)
    records = Client(catalogue=catalogue).search(filters)
    if json_output:
        typer.echo(json.dumps([r.model_dump(mode="json") for r in records], indent=2))
        return
    for record in records:
        typer.echo(f"{record.key}\t{record.title}\t{','.join(record.modalities)}")


@app.command()
def inspect(key: str, json_output: bool = typer.Option(False, "--json")) -> None:
    record = Client(connector=OpenNeuroConnector()).inspect(key)
    output = (
        json.dumps(record.model_dump(mode="json"), indent=2)
        if json_output
        else f"{record.key}: {record.title}\n{record.canonical_url}"
    )
    typer.echo(output)


@app.command()
def sync(
    sources: Path = typer.Option(Path("metadata/sources.json"), exists=True, readable=True),
    output: Path = typer.Option(Path("metadata/catalogue.jsonl")),
) -> None:
    """Sync explicitly listed published OpenNeuro snapshots."""
    records = sync_openneuro(sources, output)
    typer.echo(f"catalogue records: {len(records)}")


@app.command()
def modalities(json_output: bool = typer.Option(False, "--json")) -> None:
    """List normalized modality labels supported by search and the catalogue UI."""
    if json_output:
        typer.echo(json.dumps(list(SUPPORTED_MODALITIES)))
    else:
        for modality in SUPPORTED_MODALITIES:
            typer.echo(modality)


if __name__ == "__main__":
    app()
