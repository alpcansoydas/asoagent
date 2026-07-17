"""Shared HTTP plumbing for the iTunes Search API and RSS review feed.

All iTunes tools route through this module so the ~20 calls/min rate limit
and short-TTL cache are shared across tools rather than duplicated per tool.
"""

from __future__ import annotations

import json
from typing import Any

import httpx
from aiolimiter import AsyncLimiter
from cachetools import TTLCache

SEARCH_URL = "https://itunes.apple.com/search"
LOOKUP_URL = "https://itunes.apple.com/lookup"
REVIEWS_URL_TEMPLATE = (
    "https://itunes.apple.com/{country}/rss/customerreviews/id={app_id}/"
    "sortby=mostrecent/page={page}/json"
)

_CACHE: TTLCache = TTLCache(maxsize=256, ttl=300)
_client: httpx.AsyncClient | None = None
_rate_limiter: AsyncLimiter | None = None


def _get_client() -> httpx.AsyncClient:
    global _client
    if _client is None:
        _client = httpx.AsyncClient(timeout=10.0)
    return _client


def _get_rate_limiter() -> AsyncLimiter:
    # iTunes Search API is documented as "approximately 20 calls per minute".
    # Created lazily (and reset alongside the client) so it binds to the
    # event loop actually in use rather than whichever loop existed at import time.
    global _rate_limiter
    if _rate_limiter is None:
        _rate_limiter = AsyncLimiter(max_rate=20, time_period=60)
    return _rate_limiter


def _cache_key(url: str, params: dict[str, Any]) -> str:
    return url + "?" + json.dumps(params, sort_keys=True, default=str)


async def get_json(url: str, params: dict[str, Any] | None = None) -> dict[str, Any]:
    """GET a JSON endpoint, sharing rate-limit budget and a short-TTL cache."""
    params = params or {}
    key = _cache_key(url, params)
    if key in _CACHE:
        return _CACHE[key]

    async with _get_rate_limiter():
        response = await _get_client().get(url, params=params)
        response.raise_for_status()
        data = response.json()

    _CACHE[key] = data
    return data


async def aclose() -> None:
    """Close the shared client. Call on application shutdown."""
    global _client, _rate_limiter
    if _client is not None:
        await _client.aclose()
        _client = None
    _rate_limiter = None
