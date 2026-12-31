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

## Why OpenNeuroIndex?

Neuroscience data discovery is often split across archive web pages, source-specific APIs, versioned snapshots, and local scripts. OpenNeuroIndex provides a small, inspectable layer between those sources and a researcher's workstation:

- discover datasets through reusable metadata rather than copying recordings;
- keep source versions, identifiers, licenses, and provenance visible;
- search locally after a permitted metadata sync;
- make later download and processing decisions explicit and reproducible;
- support multiple modalities without pretending that they are scientifically interchangeable.

The design is intentionally local-first. Researchers keep control of downloaded data and processing; the public repository contains code, documentation, fixtures, and permitted metadata only.

## Project status

| Area | Status |
| --- | --- |
| Python package and CLI | Working MVP |
| OpenNeuro version inspection | Working read-only connector |
| Offline JSONL search | Working |
| Modality vocabulary | Working: 7 normalized labels |
| Fixture-backed tests | Working: offline and network-independent |
| Cross-platform CI | Configured for Linux, Windows, and macOS |
| GitHub Pages landing page | Configured |
| PyPI publishing | Configured through GitHub Trusted Publishing |
| Public catalogue sync | Configuration-driven; one documented OpenNeuro snapshot configured |
| Raw downloads, EEG processing, DANDI | Planned |

This status is deliberately conservative: a configured workflow is not described as a successful live service until it has been exercised against the relevant source and deployment settings.

## Example research workflow

```text
install package
      ↓
configure reviewed source/version metadata
      ↓
sync permitted metadata locally
      ↓
search and inspect datasets
      ↓
plan a small, explicit file selection
      ↓
download/process locally in a later milestone
```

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

The sync command reads reviewed OpenNeuro accession/version pairs from `metadata/sources.json`, downloads permitted metadata only, and writes a local JSONL catalogue. It never downloads raw recordings. One documented OpenNeuro snapshot is configured; add more approved entries as needed:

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

Planned milestones and possible future contributions:

### 1. Catalogue and discovery

- verify and populate a versioned public metadata catalogue;
- add DuckDB/Parquet indexes for larger local catalogues;
- support pagination, ranking, compare views, DOI links, and freshness indicators;
- preserve source-specific fields while mapping search labels deterministically.

### 2. Safe selective downloads

- list versioned assets on demand;
- resolve BIDS sidecars, events, channels, electrodes, and inherited metadata;
- generate reviewable manifests with known and unknown sizes;
- add HTTPS retries, rate limits, range-resume support, checksums, and atomic writes;
- refuse path traversal, silent overwrite, and credentials in logs.

### 3. Local EEG quality and processing

- add MNE/MNE-BIDS readers for supported formats;
- produce pre-cleaning quality reports for sampling, channels, missingness, clipping, annotations, and line noise;
- provide explicit filter, reference, resampling, and bad-channel recipes;
- calculate documented PSD and band-power features;
- export derivatives, reports, statistics, and provenance without modifying raw inputs.

### 4. Cross-archive research

- add public DANDI metadata and NWB asset selection;
- compare datasets by modality, units, task, sampling rate, channels, access, and version;
- add later connectors for other public archives only after reviewing their APIs, licenses, and access rules;
- represent incompatibility and missing metadata instead of flattening unlike modalities.

### 5. Researcher experience and community

- publish notebooks using small, reproducible fixtures;
- add accessible catalogue cards and compare pages;
- provide stable Python API documentation and examples;
- add optional local UI without requiring a hosted backend;
- maintain source verification notes and dependency-license audits;
- invite contributions for connectors, fixtures, validation rules, documentation, and accessibility.

No future item should silently mirror raw recordings, collect participant records, bypass controlled-access gates, or make clinical claims.

### 6. Long-term clinical research direction

In a much later, separately validated project phase, OpenNeuroIndex may support research tools that help clinicians and researchers read structured MRI/DICOM studies and EEG recordings or reports. Possible capabilities include:

- importing DICOM studies from an authorized local folder, archive, or physical media such as an MRI CD;
- extracting technical metadata and organizing MRI series without changing the source files;
- generating transparent MRI and EEG summaries, quality checks, and links to the underlying images or signals;
- highlighting possible findings for a qualified clinician to review;
- preserving an audit trail showing which source files, model version, and parameters produced each suggestion.

This is not implemented and is not a promise of clinical performance. Any future clinical-facing tool must be assistive rather than autonomous: it must not diagnose, replace a doctor, or make treatment decisions. It would require de-identification or consent, strict access control, encryption, bias and failure analysis, expert-reviewed validation on representative data, human sign-off, and review of applicable medical-device and health-privacy requirements before real clinical use. Raw patient MRI/EEG files will never be added to this public repository.

## Good first contributions

- add a schema or search-filter test;
- improve an error message or CLI example;
- review and document an official source API or metadata policy;
- add an accessibility improvement to the static site;
- implement a small connector fixture without network access;
- improve type annotations, documentation, or Windows/macOS compatibility.

See [CONTRIBUTING.md](CONTRIBUTING.md) before contributing. New source integrations should include official documentation links, reuse-policy notes, fixture responses, and tests for partial or changed API responses.

## Licensing and citation

Original source code is MIT licensed. Dataset licenses and citation requirements remain with each source archive and dataset. Please cite the source dataset separately when using catalogue results. See [CITATION.cff](CITATION.cff) and [LICENSE](LICENSE).
