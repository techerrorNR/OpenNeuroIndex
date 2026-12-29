import json
from pathlib import Path

import typer

from .catalogue.search import SearchFilters
from .client import Client
from .connectors.openneuro import OpenNeuroConnector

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


if __name__ == "__main__":
    app()
