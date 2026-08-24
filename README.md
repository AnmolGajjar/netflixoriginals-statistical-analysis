# Netflix Originals Statistical Analysis & ETL

[![Python 3.10–3.13](https://img.shields.io/badge/python-3.10%E2%80%933.13-blue)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)

An end-to-end content analytics portfolio project covering source validation,
cached TMDB enrichment, duplicate and missing-data handling, DuckDB SQL,
exploratory visualization, hypothesis testing with effect sizes, held-out Ridge
regression, and silhouette-selected K-Means content archetypes.

The repository runs without credentials on a **fictional 48-title synthetic
sample**. Its verified sample regression is weak (`R² = -0.102`, MAE `0.466`),
which is reported honestly: available features do not beat the held-out mean
baseline on this split. Replace the sample with licensed data before making any
statement about Netflix.

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
python scripts/run_analysis.py --config configs/sample.yaml
```

**Stack:** Python · Pandas · NumPy · SciPy · scikit-learn · DuckDB/SQL · TMDB
API · Matplotlib · Seaborn · pytest

## Business and analytical question

How can release timing, genre, runtime, language, external popularity, and vote
evidence be combined into a reproducible view of a content catalog—while
keeping descriptive, inferential, predictive, and clustering claims distinct?

The project is primarily an ETL, SQL, statistics, and exploratory-analysis
workflow. Regression is a diagnostic, not a claim that public metadata can
reliably predict content quality.

## Pipeline

```mermaid
flowchart LR
    A["licensed source CSV"] --> B["schema + duplicate validation"]
    K["TMDB API key"] --> C["cached title/year enrichment"]
    B --> C
    C --> D["normalize + missing flags + outlier flags"]
    D --> E["clean CSV + DuckDB tables"]
    E --> F["joins, CTEs, CASE, windows, ranking"]
    D --> G["EDA + hypothesis test"]
    D --> H["held-out Ridge regression"]
    D --> I["scaled K-Means + silhouette selection"]
    F --> J["machine-readable reports + focused figures"]
    G --> J
    H --> J
    I --> J
```

## Verified sample workflow

Running the bundled config produces these actual outputs from the fictional,
seeded sample:

- 49 input rows → 48 unique validated rows; one duplicate removed; 48 cached
  enrichment matches; no TMDB numeric imputations.
- Four SQL reports execute successfully: 6 genre rows, 18 within-genre ranked
  titles, 6 yearly-trend rows, and 2 cluster-profile rows.
- Ridge test performance: `R² = -0.102`, `MAE = 0.466`, `RMSE = 0.595` on 12
  held-out rows. `tmdb_vote_average` is excluded because it is a rating proxy for
  the IMDb-score target.
- K-Means selects `K=2` by maximum silhouette (`0.377`) among K=2…6. These are
  content archetypes—not customer or audience segments.

These numbers are a reproducibility check for code paths, not an estimate of
Netflix catalog behavior. No earlier regression figure is repeated because its
original data, split, and model artifacts are unavailable.

## Data acquisition and reproducibility

The committed sample and TMDB-like cache contain only fictional records created
by `scripts/create_sample_data.py`. For real analysis:

1. Obtain a current Netflix Originals/source dataset under a license that
   permits your use. Keep restricted/raw downloads outside Git.
2. Normalize it to the schema in [data/README.md](data/README.md).
3. Copy `.env.example` to `.env`, set `TMDB_API_KEY`, and never commit it.
4. Create a config with `fetch_tmdb: true` for the first run. Subsequent runs
   reuse the title/year cache.
5. Manually audit ambiguous matches; title/year matching is not a unique ID.
6. Preserve source version, retrieval date, cache snapshot, config, and package
   versions alongside the report.

TMDB fields can change as votes accumulate. Cache reuse improves reproducibility
but makes the analysis a snapshot that must be dated.

## ETL and data quality

The workflow validates required columns, normalizes text/date/numeric fields,
removes exact title/date duplicates, rejects impossible runtime and score rows,
derives year/month, joins cached enrichment, and creates explicit missing-value
indicators before median imputation. Runtime IQR outliers are **flagged and
retained**, preventing automatic deletion of potentially legitimate long films.

The output includes cleaned CSV and a DuckDB database. TMDB response parsing is
tested with mocks; the default CI performs no network call.

## SQL analytics

SQL under `sql/` is executed—not decorative keyword stuffing:

- `01_genre_summary.sql`: a left join plus grouped score/runtime/popularity
  aggregates;
- `02_ranked_titles.sql`: CTEs, a vote-evidence `CASE`, and within-genre
  `DENSE_RANK`;
- `03_yearly_trends.sql`: yearly aggregation, `LAG`, and a three-year window
  average; and
- `04_cluster_profiles.sql`: grouped content-archetype metrics and a benchmarked
  popularity band.

Each query writes a CSV under `reports/sql/`, making the analytical layer both
executable and reviewable.

## Statistical methodology

The sample comparison uses a two-sided Welch test for Drama versus Comedy IMDb
scores because equal variance is not assumed. The report also includes group
sizes and means, median-centered Levene diagnostic, Shapiro diagnostics, Cohen's
d, and a seeded 5,000-resample bootstrap confidence interval for the mean
difference.

In the synthetic sample, the estimated mean difference is `0.40` points with a
95% bootstrap interval `[0.075, 0.725]` and `p = 0.042`. This is an intentionally
generated sample result and says nothing about Netflix. Even on real
observational data, statistical significance would not establish causality or
business importance; genre assignment, selection, time, language, and exposure
are confounders.

## Regression

Target: `imdb_score`. Features: runtime, premiere year, TMDB popularity, TMDB
vote count, genre, and language. Numeric features are standardized; categorical
features are one-hot encoded inside a scikit-learn pipeline fit on training data
only. Ridge regularization is used, and a seeded 75/25 holdout reports R², MAE,
and RMSE.

The negative sample R² means the model performs worse than predicting the test
set with the training-target mean. It is not rescued with selective resplitting
or an inflated interpretation. A defensible real study would use temporal or
repeated cross-validation, uncertainty across splits, baseline comparisons,
feature-availability timing, and a target tied to an actual decision.

## Clustering

Runtime, popularity, vote count, and IMDb score are standardized before K-Means.
The workflow evaluates K=2…6 with inertia and silhouette, then selects the
maximum silhouette and reports centers back in original units. The clustering
plot shows both diagnostics. Labels are called **content archetypes** because
the rows describe titles, not viewers.

Cluster stability across seeds/resamples and domain usefulness should be tested
before operational use; K-Means also assumes roughly spherical Euclidean groups.

## Key Findings

From the bundled synthetic sample only:

- Animation has the largest mean IMDb score among genres with at least three
  rows (`7.01`, `n=8`).
- The largest generated yearly release count is 12 in 2017.
- Popularity and IMDb score show essentially no monotonic association
  (Spearman `ρ = -0.012`, `p = 0.936`).
- The IQR rule flags 1 of 48 runtimes for review.
- K=2 has the strongest configured silhouette, but that mathematical separation
  is not itself a business segmentation.

Observed relationships, statistical tests, and interpretations remain separate
in `reports/analysis_summary.json`.

## Figures and outputs

The workflow produces four question-driven figures:

- release counts by year;
- IMDb-score distributions by genre;
- popularity versus score with vote-count evidence; and
- inertia/silhouette cluster selection.

It also writes the enriched dataset, DuckDB database, four SQL CSVs, and one
JSON summary containing ETL counts, inference, regression, clustering, findings,
and limitations.

## Repository map

```text
src/netflix_analysis/    ingestion, TMDB, ETL, SQL, statistics, ML, figures
sql/                     executed analytical queries
configs/sample.yaml      no-key reproducible workflow
data/sample/             fictional source records
data/cache/              fictional sample enrichment cache
reports/                 actual sample JSON, SQL outputs, and figures
tests/                   parsing, joins, SQL, statistics, regression, clustering
```

## What I Would Do With More Data

- Use a licensed full release and timestamped TMDB snapshots.
- Add acquisition cost, completion, regional availability, retention, and
  decision-relevant outcomes.
- Use temporal validation and repeated cross-validation, with uncertainty over
  performance estimates.
- Audit matching errors, missing-not-at-random enrichment, and field changes.
- Pre-register a small number of hypotheses or adjust for multiple comparisons.

## Limitations

The bundled findings are synthetic; title/year matching can be wrong; TMDB
popularity is time-varying; IMDb/TMDB audiences are selected populations; the
workflow has no causal identification strategy; and a small public catalog
cannot answer user-level product questions. The sample is useful for proving
engineering and methodological behavior, not domain conclusions.

## Testing

```bash
ruff check .
pytest
python scripts/run_analysis.py --config configs/sample.yaml
```

Tests cover source schema checks, duplicate removal, cache joins, TMDB parsing,
missing credentials, DuckDB SQL execution, effect/uncertainty reporting,
rating-proxy exclusion, and K selection.

## License

MIT. The fictional sample is safe to redistribute. Real source and TMDB data
remain subject to their own licenses and terms.
