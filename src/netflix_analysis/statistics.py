"""Hypothesis testing, effect size, uncertainty, and regression."""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd
from scipy import stats
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler


def _cohens_d(first: np.ndarray, second: np.ndarray) -> float:
    denominator = len(first) + len(second) - 2
    pooled = np.sqrt(
        ((len(first) - 1) * first.var(ddof=1) + (len(second) - 1) * second.var(ddof=1))
        / denominator
    )
    return float((first.mean() - second.mean()) / pooled) if pooled else 0.0


def compare_genres(
    frame: pd.DataFrame,
    first_genre: str = "Drama",
    second_genre: str = "Comedy",
    seed: int = 42,
) -> dict[str, Any]:
    """Welch's t-test with assumption diagnostics, effect size, and bootstrap CI."""
    first = frame.loc[frame.genre == first_genre, "imdb_score"].dropna().to_numpy()
    second = frame.loc[frame.genre == second_genre, "imdb_score"].dropna().to_numpy()
    if min(len(first), len(second)) < 3:
        return {"status": "insufficient_data", "groups": [first_genre, second_genre]}
    test = stats.ttest_ind(first, second, equal_var=False)
    levene = stats.levene(first, second, center="median")
    rng = np.random.default_rng(seed)
    bootstrapped = np.array(
        [
            rng.choice(first, len(first), replace=True).mean()
            - rng.choice(second, len(second), replace=True).mean()
            for _ in range(5_000)
        ]
    )
    interval = np.quantile(bootstrapped, [0.025, 0.975])
    return {
        "status": "ok",
        "method": "Welch independent-samples t-test",
        "first_genre": first_genre,
        "second_genre": second_genre,
        "n_first": len(first),
        "n_second": len(second),
        "mean_first": float(first.mean()),
        "mean_second": float(second.mean()),
        "mean_difference": float(first.mean() - second.mean()),
        "mean_difference_95pct_bootstrap_ci": [float(interval[0]), float(interval[1])],
        "t_statistic": float(test.statistic),
        "p_value": float(test.pvalue),
        "cohens_d": _cohens_d(first, second),
        "levene_p_value": float(levene.pvalue),
        "normality_p_values": {
            first_genre: float(stats.shapiro(first).pvalue),
            second_genre: float(stats.shapiro(second).pvalue),
        },
        "interpretation_guardrail": (
            "Observational association only; p-values do not measure practical "
            "importance or causality."
        ),
    }


def fit_regression(frame: pd.DataFrame, seed: int = 42, test_size: float = 0.25) -> dict[str, Any]:
    """Predict IMDb score without using TMDB vote average as a proxy target."""
    numeric = ["runtime", "premiere_year", "tmdb_popularity", "tmdb_vote_count"]
    categorical = ["genre", "language"]
    features = numeric + categorical
    data = frame.dropna(subset=["imdb_score", *features]).copy()
    if len(data) < 12:
        return {"status": "insufficient_data", "rows": len(data)}
    train, test = train_test_split(data, test_size=test_size, random_state=seed)
    preprocessor = ColumnTransformer(
        [
            ("numeric", StandardScaler(), numeric),
            (
                "categorical",
                OneHotEncoder(handle_unknown="ignore", sparse_output=False),
                categorical,
            ),
        ]
    )
    model = Pipeline([("preprocess", preprocessor), ("model", Ridge(alpha=1.0))])
    model.fit(train[features], train["imdb_score"])
    predictions = model.predict(test[features])
    feature_names = model.named_steps["preprocess"].get_feature_names_out()
    coefficients = model.named_steps["model"].coef_
    ranked = sorted(
        zip(feature_names.tolist(), coefficients.tolist(), strict=True),
        key=lambda item: abs(item[1]),
        reverse=True,
    )
    return {
        "status": "ok",
        "target": "imdb_score",
        "features": features,
        "excluded_proxy_feature": "tmdb_vote_average",
        "model": "Ridge(alpha=1.0)",
        "split": {"train_rows": len(train), "test_rows": len(test), "random_seed": seed},
        "r2": float(r2_score(test["imdb_score"], predictions)),
        "mae": float(mean_absolute_error(test["imdb_score"], predictions)),
        "rmse": float(mean_squared_error(test["imdb_score"], predictions) ** 0.5),
        "top_coefficients": [
            {"feature": name, "coefficient": float(value)} for name, value in ranked[:8]
        ],
        "limitations": (
            "Small observational data, one random split, synthetic sample when using "
            "the bundled config, "
            "and no claim of causal or production predictive value."
        ),
    }
