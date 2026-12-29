from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field, computed_field


class Provenance(BaseModel):
    model_config = ConfigDict(extra="forbid")

    source_url: str
    retrieved_at: datetime | None = None
    evidence: dict[str, str] = Field(default_factory=dict)


class DatasetRecord(BaseModel):
    """One source/accession/published-version metadata record."""

    model_config = ConfigDict(extra="forbid")

    schema_version: str = "1.0"
    source: str
    accession: str
    version: str
    title: str
    canonical_url: str
    access_status: str = "public"
    source_license: str | None = None
    source_updated_at: datetime | None = None
    provenance: Provenance
    doi: str | None = None
    description: str | None = None
    authors: list[str] = Field(default_factory=list)
    citation_instructions: str | None = None
    modalities: list[str] = Field(default_factory=list)
    species: list[str] = Field(default_factory=list)
    task_labels: list[str] = Field(default_factory=list)
    keywords: list[str] = Field(default_factory=list)
    participant_count: int | None = Field(default=None, ge=0)
    session_count: int | None = Field(default=None, ge=0)
    size_bytes: int | None = Field(default=None, ge=0)
    file_count: int | None = Field(default=None, ge=0)
    formats: list[str] = Field(default_factory=list)
    sampling_frequency_hz: list[float] = Field(default_factory=list)
    channel_count: list[int] = Field(default_factory=list)
    publication_date: datetime | None = None
    validation_status: str | None = None
    extra: dict[str, Any] = Field(default_factory=dict)

    @computed_field
    @property
    def key(self) -> str:
        return f"{self.source}:{self.accession}:{self.version}"
