from pathlib import Path

import pandas as pd

from netflix_analysis.database import build_database, run_sql_reports


def test_sql_files_are_executed(tmp_path: Path) -> None:
    frame = pd.DataFrame(
        {
            "title": ["A", "B"],
            "genre": ["Drama", "Comedy"],
            "imdb_score": [7.0, 6.0],
            "runtime": [100, 90],
            "tmdb_popularity": [10.0, 8.0],
            "tmdb_vote_count": [100, 50],
            "premiere_year": [2020, 2021],
            "content_cluster": [0, 1],
        }
    )
    database = tmp_path / "analytics.duckdb"
    build_database(frame, database)
    sql_dir = tmp_path / "sql"
    sql_dir.mkdir()
    (sql_dir / "summary.sql").write_text(
        "SELECT genre, COUNT(*) AS n FROM content GROUP BY genre ORDER BY genre", encoding="utf-8"
    )
    rows = run_sql_reports(database, sql_dir, tmp_path / "reports")
    assert rows == {"summary": 2}
    assert (tmp_path / "reports/summary.csv").exists()
