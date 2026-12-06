SELECT id, review, round(list_cosine_similarity(v, [0.1, 0.9, 0.0]), 3) AS sim
FROM reviews ORDER BY sim DESC LIMIT 2;
