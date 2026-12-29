"""OpenNeuroIndex: local-first neuroscience metadata discovery."""

from .client import Client
from .schemas.dataset import DatasetRecord

__all__ = ["Client", "DatasetRecord"]
__version__ = "0.1.0"
