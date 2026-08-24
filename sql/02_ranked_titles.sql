WITH scored AS (
    SELECT
        title,
        genre,
        premiere_year,
        imdb_score,
        tmdb_vote_count,
        CASE
            WHEN tmdb_vote_count >= 2000 THEN 'high evidence'
            WHEN tmdb_vote_count >= 500 THEN 'medium evidence'
            ELSE 'limited evidence'
        END AS vote_evidence
    FROM content
), ranked AS (
    SELECT
        *,
        DENSE_RANK() OVER (
            PARTITION BY genre
            ORDER BY imdb_score DESC, tmdb_vote_count DESC
        ) AS score_rank_within_genre
    FROM scored
)
SELECT *
FROM ranked
WHERE score_rank_within_genre <= 3
ORDER BY genre, score_rank_within_genre, title;
