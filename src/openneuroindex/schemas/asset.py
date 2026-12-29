from pydantic import BaseModel, ConfigDict, Field


class AssetRecord(BaseModel):
    """A file in a published source version; paths are always relative."""

    model_config = ConfigDict(extra="forbid")

    source_asset_id: str
    relative_path: str
    version: str
    size_bytes: int | None = Field(default=None, ge=0)
    checksum_algorithm: str | None = None
    checksum_value: str | None = None
    access: str = "public"
    dependency_list: list[str] = Field(default_factory=list)
    directory: bool = False
