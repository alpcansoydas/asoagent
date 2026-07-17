from functools import lru_cache

from asoagent.config import get_settings
from asoagent.storage.base import StorageBackend
from asoagent.storage.local_fs import LocalFileStorage

__all__ = ["StorageBackend", "LocalFileStorage", "get_storage"]


@lru_cache
def get_storage() -> StorageBackend:
    """Factory for the active storage backend. The single swap point for a future DB."""
    settings = get_settings()
    return LocalFileStorage(settings.asoagent_data_dir)
