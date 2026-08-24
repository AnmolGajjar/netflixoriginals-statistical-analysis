import pytest

from netflix_analysis.tmdb import TMDBClient, parse_search_response


def test_response_parsing() -> None:
    parsed = parse_search_response(
        {
            "results": [
                {
                    "id": 7,
                    "popularity": 9.2,
                    "vote_average": 6.5,
                    "vote_count": 44,
                    "release_date": "2020-01-01",
                }
            ]
        }
    )
    assert parsed == {
        "tmdb_id": 7,
        "tmdb_popularity": 9.2,
        "tmdb_vote_average": 6.5,
        "tmdb_vote_count": 44,
        "tmdb_release_date": "2020-01-01",
    }
    assert parse_search_response({"results": []}) is None


def test_missing_key_only_fails_when_fetching(tmp_path, monkeypatch) -> None:
    monkeypatch.delenv("TMDB_API_KEY", raising=False)
    client = TMDBClient(tmp_path / "cache.json")
    assert client.search("Unknown", 2020, fetch=False) is None
    with pytest.raises(RuntimeError, match="TMDB_API_KEY"):
        client.search("Unknown", 2020, fetch=True)
