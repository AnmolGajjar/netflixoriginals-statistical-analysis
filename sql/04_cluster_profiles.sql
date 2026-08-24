SELECT
    content_cluster,
    COUNT(*) AS titles,
    ROUND(AVG(runtime), 1) AS mean_runtime,
    ROUND(AVG(imdb_score), 3) AS mean_imdb_score,
    ROUND(AVG(tmdb_popularity), 2) AS mean_popularity,
    ROUND(AVG(tmdb_vote_count), 0) AS mean_vote_count,
    CASE
        WHEN AVG(tmdb_popularity) >= (SELECT AVG(tmdb_popularity) FROM content)
            THEN 'above-average popularity'
        ELSE 'below-average popularity'
    END AS popularity_band
FROM content
GROUP BY content_cluster
ORDER BY content_cluster;
