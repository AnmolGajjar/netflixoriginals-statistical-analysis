SELECT
    c.genre,
    COALESCE(g.genre_group, 'Other') AS genre_group,
    COUNT(*) AS title_count,
    ROUND(AVG(c.imdb_score), 3) AS mean_imdb_score,
    ROUND(AVG(c.runtime), 1) AS mean_runtime_minutes,
    ROUND(AVG(c.tmdb_popularity), 2) AS mean_tmdb_popularity
FROM content AS c
LEFT JOIN genre_lookup AS g USING (genre)
GROUP BY c.genre, genre_group
ORDER BY mean_imdb_score DESC;
