"""Strict workflow configuration."""

from __future__ import annotations

from pathlib import Path

import yaml
from pydantic import BaseModel, ConfigDict, Field


class AnalysisConfig(BaseModel):
    model_config = ConfigDict(extra="forbid")

    source_path: str
    tmdb_cache_path: str = "data/cache/tmdb_cache.json"
    fetch_tmdb: bool = False
    processed_path: str = "data/processed/netflix_enriched.csv"
    database_path: str = "data/processed/netflix_analytics.duckdb"
    sql_directory: str = "sql"
    report_directory: str = "reports"
    random_seed: int = 42
    test_size: float = Field(default=0.25, gt=0.1, lt=0.5)
    cluster_k_min: int = Field(default=2, ge=2)
    cluster_k_max: int = Field(default=6, ge=2)


def load_config(path: str | Path) -> AnalysisConfig:
    payload = yaml.safe_load(Path(path).read_text(encoding="utf-8")) or {}
    return AnalysisConfig.model_validate(payload)
