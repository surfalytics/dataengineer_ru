SELECT 'по слову' AS способ, count(*) AS найдено FROM reviews WHERE review ILIKE '%доставк%'
UNION ALL
SELECT 'по смыслу', count(*) FROM reviews WHERE list_cosine_similarity(v, [0.1, 0.9, 0.0]) > 0.9;
