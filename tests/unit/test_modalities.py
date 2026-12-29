from openneuroindex.catalogue.search import SearchFilters, search_records
from openneuroindex.catalogue.store import read_jsonl
from openneuroindex.schemas.dataset import DatasetRecord, Provenance
from openneuroindex.schemas.modalities import SUPPORTED_MODALITIES, canonical_modality


def test_modality_vocabulary_has_seven_unique_labels():
    assert len(SUPPORTED_MODALITIES) == 7
    assert len(set(SUPPORTED_MODALITIES)) == 7


def test_modality_aliases_are_normalized_for_search():
    assert canonical_modality("behavioral") == "Behavioural"
    record = DatasetRecord(
        source="fixture",
        accession="x",
        version="1",
        title="Behaviour study",
        canonical_url="https://example.invalid/x",
        modalities=["Behavioural"],
        provenance=Provenance(source_url="fixture"),
    )
    assert search_records([record], SearchFilters(modality="behavioral")) == [record]


def test_fixture_catalogue_covers_all_supported_modalities():
    records = read_jsonl("tests/fixtures/catalogue.jsonl")
    available = {modality for record in records for modality in record.modalities}
    assert set(SUPPORTED_MODALITIES) <= available
