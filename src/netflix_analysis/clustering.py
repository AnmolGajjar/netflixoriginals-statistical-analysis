"""K-Means selection and content-archetype interpretation data."""

from __future__ import annotations

from typing import Any

import pandas as pd
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
from sklearn.preprocessing import StandardScaler

FEATURES = ["runtime", "tmdb_popularity", "tmdb_vote_count", "imdb_score"]


def cluster_content(
    frame: pd.DataFrame, k_min: int = 2, k_max: int = 6, seed: int = 42
) -> tuple[pd.DataFrame, dict[str, Any]]:
    data = frame.dropna(subset=FEATURES).copy()
    if len(data) < k_min + 2:
        return frame.assign(content_cluster=-1), {"status": "insufficient_data"}
    scaler = StandardScaler()
    matrix = scaler.fit_transform(data[FEATURES])
    candidates = range(k_min, min(k_max, len(data) - 1) + 1)
    diagnostics: list[dict[str, float | int]] = []
    models: dict[int, KMeans] = {}
    for k in candidates:
        model = KMeans(n_clusters=k, random_state=seed, n_init=20).fit(matrix)
        diagnostics.append(
            {
                "k": k,
                "inertia": float(model.inertia_),
                "silhouette": float(silhouette_score(matrix, model.labels_)),
            }
        )
        models[k] = model
    selected = max(diagnostics, key=lambda row: row["silhouette"])["k"]
    model = models[int(selected)]
    labeled = frame.copy()
    labeled["content_cluster"] = -1
    labeled.loc[data.index, "content_cluster"] = model.labels_
    centers = pd.DataFrame(scaler.inverse_transform(model.cluster_centers_), columns=FEATURES)
    centers.insert(0, "content_cluster", range(int(selected)))
    counts = labeled["content_cluster"].value_counts().sort_index().to_dict()
    return labeled, {
        "status": "ok",
        "selected_k": int(selected),
        "selection_rule": "maximum silhouette among configured candidates",
        "features": FEATURES,
        "diagnostics": diagnostics,
        "centers_original_units": centers.to_dict(orient="records"),
        "cluster_counts": {str(key): int(value) for key, value in counts.items()},
        "terminology": "Content archetypes, not customer segments.",
    }
