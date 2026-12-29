from pathlib import Path

from .catalogue.search import SearchFilters, search_records
from .catalogue.store import read_jsonl
from .connectors.openneuro import OpenNeuroConnector
from .schemas.dataset import DatasetRecord


class Client:
    def __init__(
        self, catalogue: str | Path | None = None, connector: OpenNeuroConnector | None = None
    ):
        self.catalogue = Path(catalogue) if catalogue else None
        self.connector = connector or OpenNeuroConnector()

    def search(self, filters: SearchFilters | None = None) -> list[DatasetRecord]:
        if not self.catalogue:
            raise ValueError("An offline catalogue path is required for search")
        return search_records(read_jsonl(self.catalogue), filters or SearchFilters())

    def inspect(self, key: str) -> DatasetRecord:
        source, accession, version = key.split(":", 2)
        if source != "openneuro":
            raise ValueError(f"Unsupported source: {source}")
        return self.connector.inspect(accession, version)
