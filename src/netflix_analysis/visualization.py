"""Focused plots where each figure answers a documented question."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns


def save_figures(frame: pd.DataFrame, clustering: dict[str, Any], directory: str | Path) -> None:
    output = Path(directory)
    output.mkdir(parents=True, exist_ok=True)
    sns.set_theme(style="whitegrid")

    yearly = frame.groupby("premiere_year").size()
    figure, axis = plt.subplots(figsize=(7, 4))
    yearly.plot(kind="bar", ax=axis, color="#4C78A8")
    axis.set(title="How many titles premiered each year?", xlabel="Premiere year", ylabel="Titles")
    figure.tight_layout()
    figure.savefig(output / "release_year_counts.png", dpi=160)
    plt.close(figure)

    order = frame.groupby("genre")["imdb_score"].median().sort_values().index
    figure, axis = plt.subplots(figsize=(8, 4.5))
    sns.boxplot(data=frame, x="imdb_score", y="genre", order=order, ax=axis, color="#72B7B2")
    axis.set(
        title="How do score distributions differ by genre?", xlabel="IMDb score", ylabel="Genre"
    )
    figure.tight_layout()
    figure.savefig(output / "genre_score_distributions.png", dpi=160)
    plt.close(figure)

    figure, axis = plt.subplots(figsize=(7, 4.5))
    sns.scatterplot(
        data=frame,
        x="tmdb_popularity",
        y="imdb_score",
        hue="genre",
        size="tmdb_vote_count",
        sizes=(30, 180),
        alpha=0.8,
        ax=axis,
    )
    axis.set(title="Are popularity and IMDb score associated?")
    axis.legend(bbox_to_anchor=(1.02, 1), loc="upper left", fontsize=8)
    figure.tight_layout()
    figure.savefig(output / "popularity_vs_score.png", dpi=160)
    plt.close(figure)

    if clustering.get("status") == "ok":
        diagnostics = pd.DataFrame(clustering["diagnostics"])
        figure, axes = plt.subplots(1, 2, figsize=(9, 4))
        axes[0].plot(diagnostics.k, diagnostics.inertia, marker="o")
        axes[0].set(title="Elbow diagnostic", xlabel="K", ylabel="Inertia")
        axes[1].plot(diagnostics.k, diagnostics.silhouette, marker="o", color="#F58518")
        axes[1].set(title="Silhouette diagnostic", xlabel="K", ylabel="Silhouette")
        figure.tight_layout()
        figure.savefig(output / "cluster_selection.png", dpi=160)
        plt.close(figure)
