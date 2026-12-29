from pathlib import Path

from openneuroindex.catalogue.store import read_jsonl, write_jsonl
from openneuroindex.catalogue.sync import sync_openneuro


def test_empty_source_list_preserves_existing_catalogue(tmp_path):
    source_file = tmp_path / "sources.json"
    output_file = tmp_path / "catalogue.jsonl"
    source_file.write_text("[]", encoding="utf-8")
    records = read_jsonl(Path("tests/fixtures/catalogue.jsonl"))
    write_jsonl(records, output_file)

    synced = sync_openneuro(source_file, output_file)

    assert [record.key for record in synced] == [record.key for record in records]
