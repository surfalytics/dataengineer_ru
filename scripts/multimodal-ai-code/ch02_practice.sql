-- Шаг 1. Каталог StreamBuy: метаданные и вектор в одной таблице
CREATE TABLE products AS
SELECT * FROM (VALUES
    (1, 'Кроссовки синие',  'shoes',  79.0,  true,  [0.90, 0.10, 0.00, 0.10]::FLOAT[4]),
    (2, 'Кроссовки белые',  'shoes',  129.0, true,  [0.85, 0.15, 0.05, 0.10]::FLOAT[4]),
    (3, 'Кроссовки чёрные', 'shoes',  89.0,  false, [0.88, 0.12, 0.02, 0.08]::FLOAT[4]),
    (4, 'Беспроводная мышь','tech',   45.0,  true,  [0.10, 0.90, 0.10, 0.00]::FLOAT[4]),
    (5, 'Ноутбук 14 дюймов',      'tech',   950.0, true,  [0.05, 0.80, 0.30, 0.10]::FLOAT[4]),
    (6, 'Кружка керамика',  'home',   12.0,  true,  [0.10, 0.10, 0.90, 0.20]::FLOAT[4]),
    (7, 'Плед',             'home',   35.0,  true,  [0.20, 0.10, 0.80, 0.30]::FLOAT[4])
) t(id, name, category, price, in_stock, emb);

SELECT count(*) AS products, count(*) FILTER (WHERE len(emb) <> 4) AS bad_dims FROM products;

-- Шаг 2. Три стадии: фильтр метаданных, ранжирование по вектору, top-3
SELECT name, price,
       round(array_cosine_similarity(emb, [0.90, 0.10, 0.00, 0.10]::FLOAT[4]), 3) AS sim
FROM products
WHERE in_stock AND price < 100
ORDER BY sim DESC
LIMIT 3;

-- Задание 1. Горячие и холодные данные по числу просмотров за 7 дней
CREATE TABLE views AS
SELECT 1 + (i % 7) AS product_id, i AS view_id
FROM generate_series(1, 200) t(i)
WHERE (i % 7) < 3 OR i % 5 = 0;

SELECT p.name, count(v.view_id) AS views_7d,
       CASE WHEN count(v.view_id) >= 20 THEN 'hot (RAM)' ELSE 'cold (object storage)' END AS tier
FROM products p LEFT JOIN views v ON v.product_id = p.id
GROUP BY p.name
ORDER BY views_7d DESC, p.name;

-- Задание 2. «Matryoshka»: ранжируем по первым 2 измерениям из 4
SELECT name,
       round(array_cosine_similarity(emb, [0.90, 0.10, 0.00, 0.10]::FLOAT[4]), 3) AS sim_4d,
       round(array_cosine_similarity(list_slice(emb, 1, 2)::FLOAT[2], [0.90, 0.10]::FLOAT[2]), 3) AS sim_2d
FROM products
ORDER BY sim_4d DESC;

-- Задание 3. Binary quantization: один бит на число (больше 0.15 = 1)
SELECT name, list_transform(emb, x -> CASE WHEN x > 0.15 THEN 1 ELSE 0 END) AS bits
FROM products
WHERE category IN ('shoes', 'home')
ORDER BY id;
