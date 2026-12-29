# OpenNeuroIndex

**Less time searching. More time researching the brain.**

OpenNeuroIndex is a metadata-first, local-first toolkit for discovering and comparing public neuroscience datasets. It keeps catalogue work lightweight and reproducible: researchers search permitted metadata locally, inspect published dataset versions, and plan future downloads without mirroring raw recordings into GitHub.

This repository currently contains the first MVP milestone:

- typed Pydantic schemas for datasets and assets;
- a read-only OpenNeuro GraphQL connector;
- deterministic JSONL catalogue storage;
- offline catalogue search;
- a small Python API and command-line interface;
- fixture-backed tests that run without network access.

The project is research software only. It is not a clinical, diagnostic, or data-hosting service.

## Requirements

- Python 3.11 or newer
- Network access only for live OpenNeuro inspection
- No account or cloud database is required for offline search

## Installation

```bash
git clone https://github.com/techerrorNR/OpenNeuroIndex.git
cd OpenNeuroIndex
python -m pip install -e ".[dev]"
```

Once released to PyPI, the normal end-user installation will be:

```bash
python -m pip install openneuroindex
```

Installing from PyPI installs the library, CLI, and Python dependencies. It does not silently contact an archive or download metadata during `pip install`. Metadata downloads are explicit so installations remain predictable, reproducible, and safe in restricted environments.

The package also provides the `openneuroindex` command and can be run as a module:

```bash
openneuroindex modalities
python -m openneuroindex modalities
```

## Publishing a release

The repository includes [`publish.yml`](.github/workflows/publish.yml). It builds the wheel and source distribution, then publishes them to PyPI using Trusted Publishing when a GitHub Release is marked **published**. The PyPI pending publisher should use repository `techerrorNR/OpenNeuroIndex`, workflow `publish.yml`, and environment `pypi`.

To publish version `0.1.0`:

1. Update the version in `pyproject.toml` and `src/openneuroindex/__init__.py`.
2. Commit and push the version change.
3. Create a matching Git tag and GitHub Release, then click **Publish release**.
4. Wait for the `Publish Python package` workflow to finish.
5. Install it with `python -m pip install openneuroindex`.

Until the first PyPI release is published, install directly from GitHub:

```bash
python -m pip install "git+https://github.com/techerrorNR/OpenNeuroIndex.git"
```

## Getting metadata after installation

After installation, metadata is obtained with an explicit sync:

```bash
openneuroindex sync
```

The sync command reads reviewed OpenNeuro accession/version pairs from `metadata/sources.json`, downloads permitted metadata only, and writes a local JSONL catalogue. It never downloads raw recordings. The current release starts with an empty source list by design; add approved entries before syncing:

```json
[
  {"source": "openneuro", "accession": "DATASET_ID", "version": "VERSION"}
]
```

Then search the resulting catalogue:

```bash
openneuroindex search --catalogue metadata/catalogue.jsonl --modality EEG
```

The planned first-run setup command and automatic public catalogue bootstrap are not implemented yet. Do not expect `pip install` itself to create or download a catalogue.

EEG dependencies are separate:

```bash
python -m pip install -e ".[eeg,dev]"
```

## Command-line usage

### Search an offline catalogue

```bash
openneuroindex search --catalogue tests/fixtures/catalogue.jsonl --modality EEG --query memory
```

Use JSON output for scripts:

```bash
openneuroindex search --catalogue tests/fixtures/catalogue.jsonl --min-participants 50 --json
```

Search supports `--query`, `--modality`, `--source`, `--min-participants`, and `--include-unknown`. Unknown participant counts do not satisfy numeric filters unless `--include-unknown` is supplied.

List the normalized modality vocabulary:

```bash
openneuroindex modalities
```

The current vocabulary contains EEG, fMRI, MRI, MEG, Neural spikes, Electrophysiology, and Behavioural. These are supported search labels, not a claim that the current local catalogue contains a live dataset for every label. Source-specific labels remain preserved when they do not map to this vocabulary.

### Inspect a published OpenNeuro version

```bash
openneuroindex inspect openneuro:ds000001:1.0.0 --json
```

This makes a read-only request to OpenNeuro’s documented GraphQL API. The accession and version above are examples; verify that a dataset and snapshot exist before using them. The command does not download recordings and package import has no network side effects.

## Python API

```python
from openneuroindex import Client
from openneuroindex.catalogue.search import SearchFilters

client = Client(catalogue="tests/fixtures/catalogue.jsonl")
records = client.search(SearchFilters(modality="EEG", query="memory"))

for record in records:
    print(record.key, record.title)
```

For live OpenNeuro metadata:

```python
from openneuroindex.connectors.openneuro import OpenNeuroConnector

connector = OpenNeuroConnector()
record = connector.inspect("ds000001", "1.0.0")
assets = connector.assets("ds000001", "1.0.0")
connector.close()
```

## Architecture

```text
src/openneuroindex/
  schemas/       Typed dataset and asset records
  connectors/    Read-only source integrations
  catalogue/     JSONL persistence and deterministic search
  client.py      Public Python API
  cli.py         Typer command-line interface
tests/           Offline fixtures and unit tests
docs/            Source verification and policy notes
```

The stable dataset key is `source:accession:version`. Unknown metadata remains null; values are not fabricated. Source identifiers, canonical URLs, and provenance are retained where available.

## Privacy and data boundaries

OpenNeuroIndex does not publish raw recordings, participant identifiers, credentials, unpublished files, embargoed files, or patient-level records. Dataset rights remain with the original owners. Public accessibility does not automatically mean that redistribution is permitted.

Local downloads and processing are researcher-controlled and should remain outside version control. See [DATA_POLICY.md](DATA_POLICY.md), [SECURITY.md](SECURITY.md), and [docs/sources.md](docs/sources.md).

## Development and tests

```bash
pytest
ruff check .
```

Tests use mocked HTTP responses and local fixtures, so they do not download scientific datasets or require live service access.

Every push to `main` and every pull request targeting `main` runs the test and Ruff checks on Ubuntu, Windows, and macOS with Python 3.11, 3.12, and 3.13. The workflow uses read-only repository permissions.

The repository also contains a static GitHub Pages landing page in [`site/`](site/). To activate deployment, open the repository’s **Settings → Pages** page and select **GitHub Actions** as the source. After that, pushes changing `site/` or the Pages workflow can deploy the site.

The metadata workflow follows the same scheduled/manual update pattern as OpenGraha. It reads only explicitly listed published snapshots from [`metadata/sources.json`](metadata/sources.json), validates the resulting records through the typed connector, and commits `metadata/catalogue.jsonl` only when content changes. The source list currently starts empty by design; add reviewed `openneuro` accession/version pairs before enabling a live sync.

## Roadmap

Planned milestones, not yet implemented commands:

1. Versioned public catalogue sync with local DuckDB search.
2. Selective file manifests, BIDS dependency resolution, and safe resumable downloads.
3. Local EEG quality reports, configurable preprocessing, statistics, and provenance exports.
4. DANDI/NWB metadata integration and cross-archive comparison.
5. Static catalogue website, notebooks, and PyPI release automation.

No scheduled sync, remote deployment, or automatic catalogue update is claimed to be active by this repository.

## Licensing and citation

Original source code is MIT licensed. Dataset licenses and citation requirements remain with each source archive and dataset. Please cite the source dataset separately when using catalogue results. See [CITATION.cff](CITATION.cff) and [LICENSE](LICENSE).
