# Contributing

Install the development dependencies with `python -m pip install -e ".[dev]"`, then run `pytest` and `ruff check .` before opening a change.

Do not commit recordings, derivatives, credentials, local caches, participant-level data, or manifests containing sensitive identifiers. New source connectors must use documented official interfaces, preserve source identifiers and citations, and add fixture-backed tests.
