import json
from collections.abc import Iterable
from pathlib import Path

from openneuroindex.schemas.dataset import DatasetRecord


def read_jsonl(path: str | Path) -> list[DatasetRecord]:
    source = Path(path)
    return [
        DatasetRecord.model_validate(
            {key: value for key, value in json.loads(line).items() if key != "key"}
        )
        for line in source.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]


def write_jsonl(records: Iterable[DatasetRecord], path: str | Path) -> None:
    ordered = sorted(records, key=lambda record: record.key)
    content = "".join(
        json.dumps(record.model_dump(mode="json"), sort_keys=True) + "\n" for record in ordered
    )
    Path(path).write_text(content, encoding="utf-8")
