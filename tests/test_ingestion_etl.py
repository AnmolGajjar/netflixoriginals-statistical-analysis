import json
from pathlib import Path

import pandas as pd
import pytest

from netflix_analysis.etl import clean_and_enrich
from netflix_analysis.ingestion import load_source
from netflix_analysis.tmdb import TMDBClient


def source_frame() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "title": ["Example", "Example", "Other"],
            "genre": ["drama", "drama", "comedy"],
            "premiere_date": ["2020-01-01", "2020-01-01", "2021-02-01"],
            "runtime": [100, 100, 90],
            "imdb_score": [7.0, 7.0, 6.0],
            "language": ["english", "english", "spanish"],
        }
    )


def test_source_schema_validation(tmp_path: Path) -> None:
    path = tmp_path / "source.csv"
    pd.DataFrame({"title": ["x"]}).to_csv(path, index=False)
    with pytest.raises(ValueError, match="required columns"):
        load_source(path)


def test_clean_join_and_duplicate_removal(tmp_path: Path) -> None:
    cache = {
        "example|2020": {
            "tmdb_id": 1,
            "tmdb_popularity": 10,
            "tmdb_vote_average": 7,
            "tmdb_vote_count": 100,
            "tmdb_release_date": "2020-01-01",
        },
        "other|2021": {
            "tmdb_id": 2,
            "tmdb_popularity": 8,
            "tmdb_vote_average": 6,
            "tmdb_vote_count": 50,
            "tmdb_release_date": "2021-02-01",
        },
    }
    cache_path = tmp_path / "cache.json"
    cache_path.write_text(json.dumps(cache), encoding="utf-8")
    cleaned, report = clean_and_enrich(source_frame(), TMDBClient(cache_path))
    assert len(cleaned) == 2
    assert report.duplicate_rows_removed == 1
    assert report.cache_matches == 2
    assert cleaned.genre.tolist() == ["Drama", "Comedy"]
