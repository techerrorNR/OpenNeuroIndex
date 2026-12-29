# OpenNeuroIndex — Project specification

**Less time searching. More time researching the brain.**

Owner namespace: `techerrorNR` (proposed). Status: implementation specification, not an implemented package. Code license: MIT (proposed). Research use only; not a clinical or diagnostic tool.

## 1. Mission and boundaries
Build a metadata-first, local-first neuroscience discovery and processing toolkit. Researchers search across archives, compare datasets, select only needed files, download directly from the source, inspect quality, optionally clean signals, calculate statistics and export reproducible results. Never mirror raw brain recordings into GitHub. Never collect private participant records, credentials or unpublished/embargoed files into the public catalogue. No paid API, mandatory cloud server, LLM or database service. Do not claim uniqueness or clinical validity.

## 2. MVP and milestones
1. Python package, typed schemas, OpenNeuro connector, fixture-based tests, CLI search and inspect.
2. Versioned public metadata catalogue, DuckDB local search, deterministic daily GitHub Actions sync.
3. Selective file manifest, download planning, integrity checks, resumable downloads where supported, BIDS dependency resolution.
4. Local EEG quality reports and explicitly configured preprocessing using MNE; export provenance and statistics.
5. DANDI public metadata and NWB file selection; compare cross-archive datasets without treating different modalities as interchangeable.
6. Static GitHub Pages catalogue, notebooks, documentation, PyPI packaging. Later: PhysioNet public datasets, additional modalities, optional local UI.

MVP is OpenNeuro public datasets and EEG, with other modalities discoverable if metadata is available. Do not attempt full fMRI preprocessing or all archives in the first release.

## 3. Sources and integration rules
- OpenNeuro: https://docs.openneuro.org/api.html — GraphQL metadata and versioned file trees. https://docs.openneuro.org/user_guide.html — public download options. Inspect current schema, pagination and snapshot fields rather than inventing queries. Use documented public file links or supported official download mechanisms. Some CLI workflows need configuration/authentication; do not imply all methods are anonymous.
- OpenNeuro policy: https://docs.openneuro.org/policy/general.html — review metadata reuse terms before publishing fields. https://docs.openneuro.org/faq.html — dataset licensing and citation.
- DANDI: https://docs.dandiarchive.org/api/rest-api/ and https://docs.dandiarchive.org/user-guide-using/accessing-data/downloading/ — public versioned Dandisets and assets. Use official Python client when appropriate. https://docs.dandiarchive.org/terms-policies/policies/ — metadata CC0, dataset licenses separately specified.
- PhysioNet (later): https://physionet.org/ — index permitted public metadata only; respect dataset-specific licenses, credentials and training requirements. Never bypass access gates.
- MNE: https://mne.tools/stable/auto_tutorials/index.html — EEG processing and spectral analysis.
- BIDS: https://bids-specification.readthedocs.io/ ; NWB: https://www.nwb.org/ .

Before implementing each connector, verify current official docs, source-specific reuse policy, rate limits and API responses; record verification in docs/sources.md. No HTML scraping when a documented interface exists. Unknown fields remain null. No synthetic values in production. Keep original source identifiers and citations. Treat external descriptions as untrusted text, sanitize rendering, never execute metadata content.

## 4. Technical architecture
Python 3.11+ (test supported versions), pyproject.toml, Pydantic, HTTPX, Typer/Rich, DuckDB, PyArrow, NumPy/SciPy, optional MNE/MNE-BIDS and PyNWB extras. Use pytest, Ruff, type checking. Lock reproducible dependencies after checking compatibility. Static website built from public catalogue; no secrets in browser. Local processing and download tools run on researcher hardware. No Laravel or hosted backend required for MVP.

```text
OpenNeuroIndex/
  .github/workflows/{ci.yml,sync-metadata.yml,pages.yml}
  src/openneuroindex/
    connectors/{base.py,openneuro.py,dandi.py}
    schemas/{dataset.py,asset.py,manifest.py,provenance.py}
    catalogue/{sync.py,store.py,search.py,compare.py}
    downloader/{planner.py,transfer.py,integrity.py,bids.py}
    processing/{eeg.py,quality.py,statistics.py,export.py}
    cli.py
  metadata/{schema.json,catalogue.jsonl,sources.json}
  docs/{sources.md,architecture.md,data_dictionary.md,privacy.md,recipes.md}
  notebooks/
  tests/{fixtures,unit,integration}/
  site/
  pyproject.toml
  README.md
  LICENSE
  DATA_POLICY.md
  CITATION.cff
  CONTRIBUTING.md
  SECURITY.md
  .gitignore
```

## 5. Metadata contract
One record per source/accession/published version, with stable key `source:accession:version`. Required: schema_version, source, accession, version, title, canonical_url, access_status, source_license (nullable), source_updated_at (nullable), provenance. Optional: DOI, description (only if reuse allowed), authors, citation instructions, modalities, species, task labels, keywords, participant_count, session_count, size_bytes, file_count, formats, sampling_frequency_hz, channel_count, publication_date, source validation status. Preserve units, unknown vs zero, reported vs derived values, evidence path for inferred fields. Multiple sampling frequencies/channel counts may exist; represent per modality or asset, not a misleading single value. No participant identifiers, detailed demographics or patient-level records in public metadata. Search labels may use deterministic mapped vocabulary with raw source terms retained. Do not infer diagnoses from titles or invent participant counts. Cross-source duplicate DOI may link records, not silently merge versions.

Asset manifests are fetched on demand and kept local; include source asset ID, relative path, version, size, checksum algorithm/value if published, access, dependency list. Avoid storing temporary signed URLs in public metadata. Validate schema and deterministic sorting; stable JSON serialization. Build local DuckDB index from JSONL or Parquet. Export catalogue only when reuse rights allow. No per-run timestamps in tracked records that would cause meaningless commits.

## 6. Search and comparison
Filters: keyword, modality, task, species, source, published version, minimum participants, file format, dataset size, license, access. Unknown metadata does not satisfy numeric filters by default; expose include-unknown flag. Search title/allowed description/keywords with clear ranking; no AI required. Compare datasets on units, modality, sample rate, channels, tasks, access and version. Highlight missing fields and incompatibility. Support JSON and tabular output, pagination, sorting and offline search against last successful catalogue.

## 7. Selective downloader
Workflow: resolve published version → list assets → filter by subject/session/task/modality/run locally → include required BIDS sidecars, inherited metadata, events, channels, electrodes, coordinate system and multi-file recording companions as applicable → show manifest, known total bytes and unknown sizes → explicit confirmation or `--yes` → transfer to user directory. Never download entire dataset silently. Preserve relative directory structure. Avoid path traversal, symlinks escaping destination, unexpected redirects and credentials in logs. Use HTTPS, timeouts, bounded retries with backoff, source-aware rate limiting and bounded concurrency. Handle 429 and Retry-After. Resume only when server supports range and source identity can be validated; otherwise restart safely. Use .part files and atomic rename. Validate size and published checksums when available; distinguish locally calculated digest from independently verified source checksum. Refuse silent overwrite of changed data. Support dry run, max-bytes, offline mode, failure report and idempotent reruns. Controlled access is not supported in MVP. NWB selection means file-level selection initially, not arbitrary remote slicing unless supported and verified.

## 8. EEG processing and statistics
Read supported formats through MNE/MNE-BIDS; declare supported formats and reject unsupported ones clearly. Preserve raw inputs immutable; write derivatives separately. Quality report before any cleaning: sampling rate, duration, channel names/types, missing/nonfinite samples, flat channels, clipping indicators, amplitude distributions, annotations and line-noise indicators. Flag suspicious channels; do not automatically remove them. Configurable processing: channel selection, reference choice, high/low-pass and notch filters, resampling with anti-aliasing, explicit bad-channel handling, optional ICA only in later validated workflow. No implicit 50/60 Hz assumption. Validate cutoff against Nyquist, report phase/filter settings, preserve events and units, do not concatenate incompatible recordings. No automatic interpolation, outlier removal or imputation by default. Record counts and exclusions.

Statistics: mean, median, standard deviation, robust spread, missingness, Welch PSD with explicit window/overlap and units, configurable frequency bands and absolute/relative band power with documented integration and denominator. Distinguish per-channel, per-epoch and per-subject metrics. Never treat time samples as independent participants. Report quality before/after and limitations; no clinical interpretation. Test synthetic sine waves (clearly test fixtures), noise, missing data and invalid filter configs. Export derivatives in appropriate MNE/BIDS-compatible format where supported, CSV/Parquet for features, JSON reports; avoid flattening large raw recordings by default.

## 9. CLI and Python API contracts (proposed)
```bash
pip install -e '.[eeg,dev]'
openneuroindex sync --source openneuro
openneuroindex search --modality EEG --query memory --min-participants 50
openneuroindex inspect openneuro:ACCESSION --version VERSION
openneuroindex plan openneuro:ACCESSION --version VERSION --subject sub-01 --modality eeg --out manifest.json
openneuroindex download --manifest manifest.json --output ./research --max-bytes 500000000
openneuroindex qc ./research --output ./reports
openneuroindex preprocess ./research --config recipe.json --output ./derivatives
openneuroindex stats ./derivatives --output ./features.parquet
```
ACCESSION and VERSION are placeholders, not actual datasets. Implement CLI help and meaningful exit codes (0 success, nonzero failure; documented partial success). Python API: Client.search(filters), Client.inspect(key), Client.plan(key, selection), Client.download(manifest, destination), EEGProcessor.quality_report(), EEGProcessor.run(recipe), feature extraction functions. Use typed objects and no network activity at import time. Public API examples must run against fixtures or documented live data.

## 10. Reproducibility and privacy
Each local run creates provenance JSON containing source/version/DOI, manifest and file hashes, software versions, UTC execution time, recipe, parameters, random seed where applicable, inputs/outputs, warnings and excluded channels/epochs. Never publish participant files or local absolute paths in GitHub logs. No telemetry by default. Do not commit recordings, .env, local caches, manifests containing participant identifiers, derivatives, or credentials. Protect credentials via environment or OS keychain, never in command examples. Respect withdrawal and deletion notices: remove stale public catalogue records when confirmed withdrawn, preserve only allowed tombstone identifiers; document that Git history may retain prior public metadata and avoid ingesting sensitive content at all.

## 11. GitHub automation
Daily scheduled sync (UTC `23 3 * * *`) plus workflow_dispatch, default branch, standard hosted runner. Use minimal permissions: CI read only, sync contents write only, Pages separate scoped workflow. Pin reviewed actions to full commit SHAs when implementing; verify current official versions. Concurrency group for sync, no overlapping writes. Install locked dependencies, fetch permitted public metadata only, validate schema and source completeness, stage only allowlisted catalogue files, commit only semantic changes with bot identity, push via GITHUB_TOKEN. If source fails or pagination incomplete, retain last known good records and fail/report partial sync, never replace with empty catalogue. Confirm withdrawal separately. Set job timeout and bounded retries. Emit summary counts and errors without sensitive fields. No raw downloads in scheduled sync. CI on PRs must not run privileged jobs or access secrets. GitHub scheduling can be delayed/disabled; document manual recovery and inactivity limits. No guarantee of uninterrupted service. Pages deploy should be explicitly triggered by sync workflow or appropriate supported mechanism, not rely on GITHUB_TOKEN push automatically triggering another workflow.

## 12. Website
Static GitHub Pages: searchable catalogue, modality/source/access filters, dataset cards, detail/compare page, source links, DOI and citation, metadata freshness, download-plan command generator, docs and notebooks. No hosted processing or browser access to restricted archives. Generate local CLI commands from safe validated fields, escape shell arguments. Accessibility, responsive layout, keyboard navigation, no fabricated counts. Later optional local UI, not required for MVP.

## 13. Licensing and citations
MIT for original code only. Dataset rights stay with original owners. Publish catalogue under clearly documented terms only after reviewing each source's metadata reuse rights; no blanket CC0 claim over third-party descriptions. Preserve attribution and license identifiers; unknown licenses flagged, not treated as open. Include CITATION.cff for toolkit and source DOI citations in exports. Audit dependency licenses. No claim that public accessibility equals permission to redistribute.

## 14. Tests and acceptance criteria
- Unit: schema, missing values, pagination, deterministic sync, filters, comparison, BIDS dependencies, path traversal, manifest size, checksum mismatch, retries, partial transfers, processing and PSD numerical fixtures.
- Integration: mocked HTTP with versioned responses; small opt-in public live smoke tests with explicit byte limits; no large downloads in CI.
- CI on Linux, Windows and macOS where practical. Test optional extras separately.
- A new user can install, sync permitted metadata, search EEG, inspect a real public published version, plan a subset, download only selected files and necessary dependencies, generate local QC and export features with provenance.
- Second unchanged sync produces no Git diff; simulated upstream failure preserves valid catalogue; no raw recordings or credentials tracked.
- Document test results honestly, including skipped live tests, known unsupported formats and source limitations.

## 15. Instructions to Codex / Claude Code
Implement milestones sequentially. Start with repository scaffold, working OpenNeuro connector, typed schema and tested CLI. Verify real APIs against official docs before writing queries; use fixtures for offline CI. Do not invent dataset identifiers, metadata or scientific accuracy claims. Do not implement all future features as empty stubs; mark deferred work clearly. Run tests and report actual outcomes. Create README with installation, usage, citations and limitations. Prepare GitHub workflow but do not claim remote deployment or automatic updates have succeeded until tested on GitHub. Do not create or push remote repositories without user authorization. Keep the architecture simple and modular; do not add a paid service or copy raw scientific datasets.
