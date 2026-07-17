import pytest

from asoagent import storage as storage_module
from asoagent.config import get_settings
from asoagent.tools.itunes import client as itunes_client


@pytest.fixture(autouse=True)
def _reset_itunes_client():
    """Avoid cross-test contamination from the shared client/cache/limiter singletons."""
    itunes_client._CACHE.clear()
    itunes_client._client = None
    itunes_client._rate_limiter = None
    yield
    itunes_client._CACHE.clear()
    itunes_client._client = None
    itunes_client._rate_limiter = None


@pytest.fixture(autouse=True)
def _isolated_data_dir(tmp_path, monkeypatch):
    """Point storage at a per-test tmp dir so tests never touch the real ./data folder."""
    monkeypatch.setenv("ASOAGENT_DATA_DIR", str(tmp_path))
    get_settings.cache_clear()
    storage_module.get_storage.cache_clear()
    yield
    get_settings.cache_clear()
    storage_module.get_storage.cache_clear()
