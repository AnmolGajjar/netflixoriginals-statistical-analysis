WITH yearly AS (
    SELECT
        premiere_year,
        COUNT(*) AS releases,
        AVG(imdb_score) AS mean_imdb_score,
        AVG(runtime) AS mean_runtime
    FROM content
    GROUP BY premiere_year
)
SELECT
    premiere_year,
    releases,
    ROUND(mean_imdb_score, 3) AS mean_imdb_score,
    ROUND(mean_runtime, 1) AS mean_runtime,
    releases - LAG(releases) OVER (ORDER BY premiere_year) AS release_change,
    ROUND(
        AVG(mean_imdb_score) OVER (
            ORDER BY premiere_year ROWS BETWEEN 2 PRECEDING AND CURRENT ROW
        ),
        3
    ) AS three_year_moving_score
FROM yearly
ORDER BY premiere_year;
