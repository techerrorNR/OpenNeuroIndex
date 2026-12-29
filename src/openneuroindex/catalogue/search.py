from dataclasses import dataclass

from openneuroindex.schemas.dataset import DatasetRecord
from openneuroindex.schemas.modalities import canonical_modality


@dataclass(frozen=True)
class SearchFilters:
    query: str | None = None
    modality: str | None = None
    source: str | None = None
    min_participants: int | None = None
    include_unknown: bool = False


def search_records(records: list[DatasetRecord], filters: SearchFilters) -> list[DatasetRecord]:
    query = (filters.query or "").casefold()
    result: list[DatasetRecord] = []
    for record in records:
        haystack = " ".join(
            [record.title, record.description or "", *record.keywords, *record.task_labels]
        ).casefold()
        if query and query not in haystack:
            continue
        if filters.source and record.source.casefold() != filters.source.casefold():
            continue
        normalized_modalities = {
            canonical_modality(modality).casefold() for modality in record.modalities
        }
        if (
            filters.modality
            and canonical_modality(filters.modality).casefold() not in normalized_modalities
        ):
            continue
        if filters.min_participants is not None:
            if record.participant_count is None and not filters.include_unknown:
                continue
            if (
                record.participant_count is not None
                and record.participant_count < filters.min_participants
            ):
                continue
        result.append(record)
    return result
