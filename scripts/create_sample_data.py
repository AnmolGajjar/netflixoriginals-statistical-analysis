#!/usr/bin/env python3
"""Generate the bundled fictional source and TMDB-like cache deterministically."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

GENRES = {
    "Drama": (112, 6.7),
    "Comedy": (96, 6.3),
    "Documentary": (88, 7.0),
    "Thriller": (105, 6.4),
    "Animation": (82, 6.8),
    "Science Fiction": (118, 6.5),
}
LANGUAGES = ["English", "English", "English", "Spanish", "French", "Hindi"]


def main() -> None:
    rng = np.random.default_rng(42)
    rows: list[dict[str, object]] = []
    cache: dict[str, dict[str, object]] = {}
    index = 0
    for genre_index, (genre, (runtime_center, score_center)) in enumerate(GENRES.items()):
        for sequence in range(8):
            year = 2017 + (sequence % 6)
            title = f"{genre.replace(' ', '')} Project {sequence + 1:02d}"
            runtime = max(55, round(rng.normal(runtime_center, 13)))
            score = round(float(np.clip(rng.normal(score_center, 0.55), 4.5, 8.5)), 1)
            date = pd.Timestamp(year, 1 + (sequence * 2 + genre_index) % 12, 5 + sequence * 2)
            language = LANGUAGES[(sequence + genre_index) % len(LANGUAGES)]
            rows.append(
                {
                    "title": title,
                    "genre": genre,
                    "premiere_date": date.date().isoformat(),
                    "runtime": runtime,
                    "imdb_score": score,
                    "language": language,
                }
            )
            popularity = round(float(rng.lognormal(3.0 + genre_index * 0.04, 0.45)), 3)
            votes = int(max(25, popularity * rng.uniform(45, 110)))
            cache[f"{title.lower()}|{year}"] = {
                "tmdb_id": 10_000 + index,
                "tmdb_popularity": popularity,
                "tmdb_vote_average": round(float(np.clip(score + rng.normal(0, 0.45), 0, 10)), 2),
                "tmdb_vote_count": votes,
                "tmdb_release_date": date.date().isoformat(),
            }
            index += 1
    # One duplicate intentionally exercises duplicate removal in the ETL report.
    rows.append(rows[0].copy())
    sample = Path("data/sample/netflix_originals_sample.csv")
    sample.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows).to_csv(sample, index=False)
    cache_path = Path("data/cache/tmdb_cache.json")
    cache_path.parent.mkdir(parents=True, exist_ok=True)
    cache_path.write_text(json.dumps(cache, indent=2) + "\n", encoding="utf-8")
    print(f"Created {len(rows)} source rows and {len(cache)} cached enrichments")


if __name__ == "__main__":
    main()
