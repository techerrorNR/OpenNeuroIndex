import json
from pathlib import Path

from openneuroindex.catalogue.store import read_jsonl, write_jsonl
from openneuroindex.connectors.openneuro import OpenNeuroConnector
from openneuroindex.schemas.dataset import DatasetRecord


def sync_openneuro(
    sources_path: str | Path,
    output_path: str | Path,
    connector: OpenNeuroConnector | None = None,
) -> list[DatasetRecord]:
    """Refresh explicitly configured published snapshots only.

    The source list is intentionally explicit: this function never discovers or
    invents dataset identifiers, and an empty source list preserves an existing
    catalogue instead of replacing it with an empty one.
    """
    source_file = Path(sources_path)
    configured = json.loads(source_file.read_text(encoding="utf-8"))
    if not isinstance(configured, list):
        raise ValueError("metadata sources must be a JSON array")
    if not configured:
        output = Path(output_path)
        return read_jsonl(output) if output.exists() else []

    client = connector or OpenNeuroConnector()
    close_client = connector is None
    try:
        records = [
            client.inspect(item["accession"], item["version"])
            for item in configured
            if item.get("source", "openneuro") == "openneuro"
        ]
    finally:
        if close_client:
            client.close()
    write_jsonl(records, output_path)
    return records
