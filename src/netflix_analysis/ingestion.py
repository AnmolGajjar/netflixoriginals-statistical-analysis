"""Source ingestion and schema validation."""

from __future__ import annotations

from pathlib import Path

import pandas as pd

REQUIRED_COLUMNS = {
    "title",
    "genre",
    "premiere_date",
    "runtime",
    "imdb_score",
    "language",
}


def load_source(path: str | Path) -> pd.DataFrame:
    source = Path(path)
    if not source.is_file():
        raise FileNotFoundError(f"Source dataset does not exist: {source}")
    frame = pd.read_csv(source)
    if missing := REQUIRED_COLUMNS - set(frame.columns):
        raise ValueError(f"Source is missing required columns: {sorted(missing)}")
    return frame
