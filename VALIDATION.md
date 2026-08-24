# Validation record

Validated locally on 2026-08-14 with Python 3.12.

- `ruff check .` — passed
- `pytest` — 8 passed
- `python scripts/run_analysis.py --config configs/sample.yaml` — passed
- Four DuckDB SQL files executed and wrote 32 total report rows
- Four analytical figures and `reports/analysis_summary.json` regenerated

The bundled run uses 48 fictional synthetic titles. Its held-out Ridge result
is R² `-0.102`, MAE `0.466`, RMSE `0.595`; the negative R² is intentionally
reported rather than reframed. Licensed real data, live TMDB enrichment, title
match auditing, and stronger temporal/repeated validation remain manual.
