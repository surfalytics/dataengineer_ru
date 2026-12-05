-- Блоки разделены строкой с @@. Они идут по порядку в одной сессии DuckDB.
CREATE TABLE features AS
SELECT * FROM (VALUES
    ('ped_17', 'image', 'v1', TIMESTAMP '2026-01-10 08:00:00', [0.90, 0.10, 0.00, 0.10]::FLOAT[4], 20.0),
    ('ped_17', 'image', 'v1', TIMESTAMP '2026-01-10 08:00:10', [0.50, 0.40, 0.30, 0.20]::FLOAT[4],  4.0),
    ('ped_17', 'lidar', 'v1', TIMESTAMP '2026-01-10 08:00:00', [0.80, 0.20, 0.10, 0.10]::FLOAT[4], 18.0),
    ('ped_17', 'lidar', 'v1', TIMESTAMP '2026-01-10 08:00:10', [0.85, 0.15, 0.10, 0.10]::FLOAT[4], 18.0),
    ('car_04', 'image', 'v1', TIMESTAMP '2026-01-10 08:00:03', [0.10, 0.90, 0.10, 0.00]::FLOAT[4], 19.0),
    ('sign_09', 'image', 'v1', TIMESTAMP '2026-01-10 08:00:04', [0.10, 0.10, 0.90, 0.20]::FLOAT[4], 17.0)
) t(entity_id, modality, version, ts, emb, snr);

CREATE TABLE labels AS
SELECT * FROM (VALUES
    ('ped_17', TIMESTAMP '2026-01-10 08:00:07', true),
    ('ped_17', TIMESTAMP '2026-01-10 08:00:12', false)
) t(entity_id, ts, yielded);

SELECT modality, count(*) AS rows, round(avg(snr), 1) AS avg_snr FROM features GROUP BY modality ORDER BY modality;
-- @@
-- Offline store: вся история. Online store: только последняя запись на (entity, modality).
CREATE VIEW online_store AS
SELECT * FROM features
QUALIFY row_number() OVER (PARTITION BY entity_id, modality ORDER BY ts DESC) = 1;

SELECT entity_id, modality, ts, snr FROM online_store ORDER BY entity_id, modality;
-- @@
-- Ошибка: берём из online store. Для метки в 08:00:07 признак «из будущего» (leak).
SELECT l.ts AS label_ts, f.ts AS feature_ts, f.ts > l.ts AS leak
FROM labels l JOIN online_store f ON f.entity_id = l.entity_id AND f.modality = 'image'
ORDER BY l.ts;
-- @@
-- Правильно: point-in-time. ASOF JOIN берёт последний признак не позже метки.
SELECT l.ts AS label_ts, f.ts AS feature_ts, f.snr
FROM labels l ASOF JOIN (SELECT * FROM features WHERE modality = 'image') f
  ON l.entity_id = f.entity_id AND l.ts >= f.ts
ORDER BY l.ts;
-- @@
-- Поиск по смыслу: какие image-объекты ближе всего к запросу «пешеход».
SELECT entity_id, ts, round(array_cosine_similarity(emb, [1.0, 0.0, 0.0, 0.0]::FLOAT[4]), 3) AS sim
FROM features WHERE modality = 'image'
ORDER BY sim DESC LIMIT 3;
-- @@
-- Задание 1: early fusion в SQL. Склеиваем image и lidar одного момента в вектор из 8 чисел.
SELECT i.entity_id, i.ts, list_concat(i.emb::FLOAT[], l.emb::FLOAT[]) AS fused
FROM features i JOIN features l
  ON l.entity_id = i.entity_id AND l.ts = i.ts AND l.modality = 'lidar'
WHERE i.modality = 'image'
ORDER BY i.ts;
-- @@
-- Задание 2: пропавшая modality. У car_04 нет lidar: подставляем нулевой вектор и флаг.
SELECT i.entity_id,
       coalesce(l.emb::FLOAT[], [0, 0, 0, 0]::FLOAT[]) AS lidar_emb,
       l.emb IS NULL AS lidar_missing
FROM (SELECT * FROM online_store WHERE modality = 'image') i
LEFT JOIN (SELECT * FROM online_store WHERE modality = 'lidar') l USING (entity_id)
ORDER BY i.entity_id;
-- @@
-- Задание 3: доверяем по SNR. Пропускаем image с SNR ниже 10 и считаем долю надёжных признаков.
SELECT modality, count(*) FILTER (WHERE snr >= 10) AS ok, count(*) AS total
FROM features GROUP BY modality ORDER BY modality;
