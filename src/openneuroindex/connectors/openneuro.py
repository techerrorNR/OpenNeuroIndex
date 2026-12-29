from typing import Any

import httpx

from openneuroindex.schemas.asset import AssetRecord
from openneuroindex.schemas.dataset import DatasetRecord, Provenance


class OpenNeuroError(RuntimeError):
    pass


class OpenNeuroConnector:
    """Read-only connector for the documented OpenNeuro GraphQL API."""

    endpoint = "https://openneuro.org/crn/graphql"

    def __init__(self, client: httpx.Client | None = None, endpoint: str | None = None):
        self.client = client or httpx.Client(timeout=30.0)
        self.endpoint = endpoint or self.endpoint

    def close(self) -> None:
        self.client.close()

    def _query(self, query: str, variables: dict[str, Any] | None = None) -> dict[str, Any]:
        response = self.client.post(
            self.endpoint, json={"query": query, "variables": variables or {}}
        )
        response.raise_for_status()
        payload = response.json()
        if payload.get("errors"):
            raise OpenNeuroError(str(payload["errors"]))
        return payload.get("data", {})

    def inspect(self, accession: str, version: str) -> DatasetRecord:
        query = """
        query DatasetSnapshot($datasetId: ID!, $tag: String!) {
          dataset(id: $datasetId) { id name }
          snapshot(datasetId: $datasetId, tag: $tag) {
            id tag description { Name DatasetDOI License }
          }
        }
        """
        data = self._query(query, {"datasetId": accession, "tag": version})
        dataset = data.get("dataset")
        snapshot = data.get("snapshot")
        if not dataset or not snapshot:
            raise OpenNeuroError(f"OpenNeuro dataset/version not found: {accession}:{version}")
        description = snapshot.get("description") or {}
        title = description.get("Name") or dataset.get("name") or accession
        doi = description.get("DatasetDOI")
        return DatasetRecord(
            source="openneuro",
            accession=accession,
            version=snapshot.get("tag") or version,
            title=title,
            canonical_url=f"https://openneuro.org/datasets/{accession}/{version}",
            source_license=description.get("License"),
            doi=doi,
            description=description.get("Description") or None,
            provenance=Provenance(
                source_url=self.endpoint, evidence={"title": "snapshot.description.Name"}
            ),
        )

    def assets(self, accession: str, version: str) -> list[AssetRecord]:
        query = """
        query SnapshotFiles($datasetId: ID!, $tag: String!) {
          snapshot(datasetId: $datasetId, tag: $tag) {
            files(recursive: true) { id filename size directory annexed }
          }
        }
        """
        data = self._query(query, {"datasetId": accession, "tag": version})
        snapshot = data.get("snapshot") or {}
        return [
            AssetRecord(
                source_asset_id=item["id"], relative_path=item["filename"], version=version,
                size_bytes=item.get("size"), directory=bool(item.get("directory")),
            )
            for item in snapshot.get("files", [])
        ]
