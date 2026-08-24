"""TMDB enrichment client with environment credentials and durable caching."""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

import requests

TMDB_SEARCH_URL = "https://api.themoviedb.org/3/search/movie"


def parse_search_response(payload: dict[str, Any]) -> dict[str, Any] | None:
    """Normalize the best TMDB movie search result into the project schema."""
    results = payload.get("results") or []
    if not results:
        return None
    result = results[0]
    return {
        "tmdb_id": result.get("id"),
        "tmdb_popularity": result.get("popularity"),
        "tmdb_vote_average": result.get("vote_average"),
        "tmdb_vote_count": result.get("vote_count"),
        "tmdb_release_date": result.get("release_date"),
    }


class TMDBClient:
    def __init__(
        self,
        cache_path: str | Path,
        api_key: str | None = None,
        timeout: float = 15,
    ) -> None:
        self.cache_path = Path(cache_path)
        self.api_key = api_key or os.getenv("TMDB_API_KEY")
        self.timeout = timeout
        self.cache: dict[str, dict[str, Any] | None] = {}
        if self.cache_path.exists():
            self.cache = json.loads(self.cache_path.read_text(encoding="utf-8"))

    @staticmethod
    def cache_key(title: str, year: int) -> str:
        return f"{title.strip().lower()}|{year}"

    def search(self, title: str, year: int, fetch: bool = True) -> dict[str, Any] | None:
        key = self.cache_key(title, year)
        if key in self.cache:
            return self.cache[key]
        if not fetch:
            return None
        if not self.api_key:
            raise RuntimeError("TMDB_API_KEY is required when fetch_tmdb is enabled")
        response = requests.get(
            TMDB_SEARCH_URL,
            params={"api_key": self.api_key, "query": title, "year": year},
            timeout=self.timeout,
        )
        response.raise_for_status()
        parsed = parse_search_response(response.json())
        self.cache[key] = parsed
        self.save()
        return parsed

    def save(self) -> None:
        self.cache_path.parent.mkdir(parents=True, exist_ok=True)
        self.cache_path.write_text(json.dumps(self.cache, indent=2) + "\n", encoding="utf-8")
