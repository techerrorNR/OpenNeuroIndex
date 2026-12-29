# OpenNeuroIndex

Metadata-first, local-first neuroscience dataset discovery. The first milestone provides a typed Python API, a read-only OpenNeuro GraphQL connector, deterministic JSONL catalogues, offline search, and an inspect CLI. It is research software, not a clinical or diagnostic tool.

## Install

```bash
python -m pip install -e ".[dev]"
```

## Search an offline catalogue

```bash
openneuroindex search --catalogue tests/fixtures/catalogue.jsonl --modality EEG --query memory
openneuroindex search --catalogue tests/fixtures/catalogue.jsonl --json
```

## Inspect a published version

```bash
openneuroindex inspect openneuro:ds000001:1.0.0 --json
```

Inspect performs a live read-only request and may require network access. Dataset identifiers and versions in examples are placeholders unless a source confirms them. The downloader, catalogue sync, EEG processing, DANDI connector, and website are later milestones and are intentionally not represented as working commands yet.

## Development

```bash
pytest
ruff check .
```

See [docs/sources.md](docs/sources.md) for API and policy references. Original code is MIT; dataset rights remain with the original source owners.
# OpenNeuroIndex
