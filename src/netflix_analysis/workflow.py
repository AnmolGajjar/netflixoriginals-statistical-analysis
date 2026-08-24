"""Orchestrate ETL, SQL, EDA, statistics, regression, and clustering."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from scipy import stats

from .clustering import cluster_content
from .config import AnalysisConfig
from .database import build_database, run_sql_reports
from .etl import clean_and_enrich
from .ingestion import load_source
from .statistics import compare_genres, fit_regression
from .tmdb import TMDBClient
from .visualization import save_figures


def _key_findings(frame, clustering: dict[str, Any]) -> list[str]:
    findings: list[str] = []
    genre_summary = frame.groupby("genre").imdb_score.agg(["mean", "count"])
    eligible = genre_summary[genre_summary["count"] >= 3]
    if not eligible.empty:
        top_genre = eligible["mean"].idxmax()
        findings.append(
            f"In this dataset, {top_genre} has the highest mean IMDb score among genres "
            f"with at least three titles ({eligible.loc[top_genre, 'mean']:.2f}; "
            f"n={int(eligible.loc[top_genre, 'count'])})."
        )
    yearly = frame.groupby("premiere_year").size()
    if not yearly.empty:
        findings.append(
            f"The largest observed release count is {int(yearly.max())} in {int(yearly.idxmax())}."
        )
    correlation = stats.spearmanr(frame.tmdb_popularity, frame.imdb_score)
    findings.append(
        f"Popularity and IMDb score have Spearman rho={correlation.statistic:.3f} "
        f"(p={correlation.pvalue:.3g}); this is an association, not a causal estimate."
    )
    findings.append(
        f"The IQR rule flags {int(frame.runtime_outlier_iqr.sum())} of {len(frame)} runtimes; "
        "flags are retained for review rather than automatically deleted."
    )
    if clustering.get("status") == "ok":
        findings.append(
            f"K={clustering['selected_k']} maximizes silhouette among the configured candidates; "
            "the labels describe content archetypes, not audience segments."
        )
    return findings


def run_workflow(config: AnalysisConfig) -> dict[str, Any]:
    report_root = Path(config.report_directory)
    report_root.mkdir(parents=True, exist_ok=True)
    source = load_source(config.source_path)
    client = TMDBClient(config.tmdb_cache_path)
    cleaned, etl_report = clean_and_enrich(source, client, config.fetch_tmdb)
    labeled, clustering = cluster_content(
        cleaned, config.cluster_k_min, config.cluster_k_max, config.random_seed
    )
    processed = Path(config.processed_path)
    processed.parent.mkdir(parents=True, exist_ok=True)
    labeled.to_csv(processed, index=False)
    build_database(labeled, config.database_path)
    sql_reports = run_sql_reports(config.database_path, config.sql_directory, report_root / "sql")
    hypothesis = compare_genres(labeled, seed=config.random_seed)
    regression = fit_regression(labeled, config.random_seed, config.test_size)
    save_figures(labeled, clustering, report_root / "figures")
    summary: dict[str, Any] = {
        "data_scope": (
            "Bundled workflow uses fictional synthetic titles and TMDB-like cached attributes. "
            "Replace the source and cache for real analysis."
        ),
        "etl": etl_report.to_dict(),
        "sql_report_rows": sql_reports,
        "hypothesis_test": hypothesis,
        "regression": regression,
        "clustering": clustering,
        "key_findings": _key_findings(labeled, clustering),
        "what_i_would_do_with_more_data": [
            "Use a licensed full Netflix Originals release plus timestamped TMDB snapshots.",
            (
                "Add acquisition cost, completion, regional availability, and "
                "audience-retention outcomes."
            ),
            (
                "Use temporal validation and repeated cross-validation before discussing "
                "prediction quality."
            ),
            (
                "Analyze title matching errors and uncertainty from missing or changing "
                "TMDB attributes."
            ),
        ],
    }
    (report_root / "analysis_summary.json").write_text(
        json.dumps(summary, indent=2) + "\n", encoding="utf-8"
    )
    return summary
