from pathlib import Path

from openneuroindex.catalogue.search import SearchFilters, search_records
from openneuroindex.catalogue.store import read_jsonl, write_jsonl


def test_search_filters_unknown_numeric_by_default():
    records = read_jsonl(Path("tests/fixtures/catalogue.jsonl"))
    assert [r.accession for r in search_records(records, SearchFilters(modality="EEG"))] == [
        "ds000001"
    ]
    assert search_records(records, SearchFilters(min_participants=1))[0].accession == "ds000001"


def test_jsonl_write_is_deterministic(tmp_path):
    records = read_jsonl(Path("tests/fixtures/catalogue.jsonl"))
    first = tmp_path / "a.jsonl"
    second = tmp_path / "b.jsonl"
    write_jsonl(records, first)
    write_jsonl(list(reversed(records)), second)
    assert first.read_bytes() == second.read_bytes()
