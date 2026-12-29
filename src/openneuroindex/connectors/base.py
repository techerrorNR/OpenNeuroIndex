from collections.abc import Mapping
from typing import Any, Protocol


class Connector(Protocol):
    def inspect(self, accession: str, version: str) -> Mapping[str, Any]: ...

