import numpy as np
import pandas as pd

from netflix_analysis.clustering import cluster_content
from netflix_analysis.statistics import compare_genres, fit_regression


def analytical_frame(rows: int = 40) -> pd.DataFrame:
    rng = np.random.default_rng(4)
    return pd.DataFrame(
        {
            "genre": np.where(np.arange(rows) % 2, "Drama", "Comedy"),
            "language": np.where(np.arange(rows) % 3, "English", "Spanish"),
            "runtime": rng.normal(100, 15, rows),
            "premiere_year": rng.integers(2018, 2024, rows),
            "tmdb_popularity": rng.lognormal(3, 0.4, rows),
            "tmdb_vote_count": rng.integers(50, 5000, rows),
            "tmdb_vote_average": rng.normal(6.5, 0.5, rows),
            "imdb_score": rng.normal(6.5, 0.7, rows),
        }
    )


def test_statistical_report_includes_effect_and_uncertainty() -> None:
    result = compare_genres(analytical_frame())
    assert result["status"] == "ok"
    assert "cohens_d" in result
    assert len(result["mean_difference_95pct_bootstrap_ci"]) == 2


def test_regression_excludes_rating_proxy() -> None:
    result = fit_regression(analytical_frame())
    assert result["status"] == "ok"
    assert "tmdb_vote_average" not in result["features"]
    assert {"r2", "mae", "rmse"} <= result.keys()


def test_clustering_selects_k_by_silhouette() -> None:
    labeled, result = cluster_content(analytical_frame(), 2, 4)
    assert result["status"] == "ok"
    assert result["selected_k"] in {2, 3, 4}
    assert (labeled.content_cluster >= 0).all()
