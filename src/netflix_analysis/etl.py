"""Cleaning, normalization, duplicate handling, and TMDB joining."""

from __future__ import annotations

from dataclasses import asdict, dataclass

import numpy as np
import pandas as pd

from .tmdb import TMDBClient


@dataclass(frozen=True, slots=True)
class ETLReport:
    input_rows: int
    duplicate_rows_removed: int
    invalid_rows_removed: int
    output_rows: int
    cache_matches: int
    missing_tmdb_rows: int
    imputed_values: dict[str, int]

    def to_dict(self) -> dict[str, object]:
        return asdict(self)


def clean_and_enrich(
    source: pd.DataFrame,
    tmdb: TMDBClient,
    fetch_tmdb: bool = False,
) -> tuple[pd.DataFrame, ETLReport]:
    frame = source.copy()
    input_rows = len(frame)
    for column in ["title", "genre", "language"]:
        frame[column] = frame[column].astype("string").str.strip()
    frame["genre"] = frame["genre"].str.title()
    frame["language"] = frame["language"].str.title()
    frame["premiere_date"] = pd.to_datetime(frame["premiere_date"], errors="coerce")
    for column in ["runtime", "imdb_score"]:
        frame[column] = pd.to_numeric(frame[column], errors="coerce")
    duplicate_mask = frame.duplicated(subset=["title", "premiere_date"], keep="first")
    duplicates = int(duplicate_mask.sum())
    frame = frame.loc[~duplicate_mask].copy()
    valid = (
        frame["title"].notna()
        & frame["premiere_date"].notna()
        & frame["runtime"].gt(0)
        & frame["imdb_score"].between(0, 10)
    )
    invalid = int((~valid).sum())
    frame = frame.loc[valid].copy()
    frame["premiere_year"] = frame["premiere_date"].dt.year.astype(int)
    frame["premiere_month"] = frame["premiere_date"].dt.month.astype(int)

    enrichments: list[dict[str, object]] = []
    matches = 0
    for title, year in zip(frame["title"], frame["premiere_year"], strict=True):
        payload = tmdb.search(str(title), int(year), fetch=fetch_tmdb)
        if payload:
            matches += 1
        enrichments.append(payload or {})
    enrichment = pd.DataFrame(enrichments, index=frame.index)
    for column in [
        "tmdb_id",
        "tmdb_popularity",
        "tmdb_vote_average",
        "tmdb_vote_count",
        "tmdb_release_date",
    ]:
        if column not in enrichment:
            enrichment[column] = np.nan
    frame = pd.concat([frame, enrichment], axis=1)
    missing_tmdb = int(frame["tmdb_id"].isna().sum())
    imputed: dict[str, int] = {}
    for column in ["tmdb_popularity", "tmdb_vote_average", "tmdb_vote_count"]:
        frame[column] = pd.to_numeric(frame[column], errors="coerce")
        frame[f"{column}_missing"] = frame[column].isna().astype(int)
        imputed[column] = int(frame[column].isna().sum())
        median = frame[column].median()
        frame[column] = frame[column].fillna(0.0 if pd.isna(median) else median)
    lower, upper = frame["runtime"].quantile([0.25, 0.75])
    spread = upper - lower
    frame["runtime_outlier_iqr"] = (frame["runtime"] < lower - 1.5 * spread) | (
        frame["runtime"] > upper + 1.5 * spread
    )
    frame = frame.sort_values(["premiere_date", "title"]).reset_index(drop=True)
    report = ETLReport(input_rows, duplicates, invalid, len(frame), matches, missing_tmdb, imputed)
    return frame, report
