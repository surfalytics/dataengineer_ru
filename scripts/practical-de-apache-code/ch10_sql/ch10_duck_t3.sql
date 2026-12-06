WITH unit AS (
  SELECT id, list_transform(v, x -> x / sqrt(list_sum(list_transform(v, y -> y * y)))) AS u
  FROM reviews
)
SELECT id,
       round(list_dot_product(u, [0.0, 1.0, 0.0]), 3) AS dot,
       round(list_cosine_similarity(u, [0.0, 1.0, 0.0]), 3) AS cosine
FROM unit ORDER BY id LIMIT 3;
