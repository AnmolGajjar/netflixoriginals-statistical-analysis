"""DuckDB analytical layer and executable SQL report runner."""

from __future__ import annotations

from pathlib import Path

import duckdb
import pandas as pd

GENRE_GROUPS = {
    "Drama": "Scripted",
    "Comedy": "Scripted",
    "Documentary": "Factual",
    "Thriller": "Scripted",
    "Animation": "Scripted",
    "Science Fiction": "Scripted",
}


def build_database(frame: pd.DataFrame, path: str | Path) -> None:
    destination = Path(path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    lookup = pd.DataFrame(
        [{"genre": genre, "genre_group": group} for genre, group in GENRE_GROUPS.items()]
    )
    with duckdb.connect(str(destination)) as connection:
        connection.register("content_frame", frame)
        connection.execute("CREATE OR REPLACE TABLE content AS SELECT * FROM content_frame")
        connection.register("genre_frame", lookup)
        connection.execute("CREATE OR REPLACE TABLE genre_lookup AS SELECT * FROM genre_frame")


def run_sql_reports(
    database_path: str | Path,
    sql_directory: str | Path,
    output_directory: str | Path,
) -> dict[str, int]:
    output = Path(output_directory)
    output.mkdir(parents=True, exist_ok=True)
    row_counts: dict[str, int] = {}
    with duckdb.connect(str(database_path), read_only=True) as connection:
        for query_path in sorted(Path(sql_directory).glob("*.sql")):
            result = connection.execute(query_path.read_text(encoding="utf-8")).fetchdf()
            name = query_path.stem
            result.to_csv(output / f"{name}.csv", index=False)
            row_counts[name] = len(result)
    return row_counts
