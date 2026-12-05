CREATE TABLE media_files AS
SELECT * FROM (VALUES
    ('a01', 'ORD1001', 'order',  NULL,                          NULL, NULL, NULL,  0.05),
    ('a02', 'ORD1001', 'sensor', 'fryer-3/00:00',               NULL, NULL, NULL,  0.40),
    ('a03', 'ORD1001', 'sensor', 'fryer-3/00:01',               NULL, NULL, NULL,  1.80),
    ('a04', 'ORD1001', 'review', 'reviews/1001.txt',            NULL, NULL, NULL,  2.10),
    ('a05', 'ORD1002', 'review', 'reviews/1002.txt',            NULL, NULL, NULL,  7.50),
    ('a06', 'ORD1001', 'image',  's3://byteats/img/bowl1.jpg', 3024, 4032, 0.31, 12.00),
    ('a07', 'ORD1002', 'image',  's3://byteats/img/bowl2.jpg',  480,  360, 0.27, 18.00),
    ('a08', 'ORD1002', 'image',  's3://byteats/img/bowl3.jpg', 3024, 4032, 0.004, 45.00),
    ('a09', 'ORD1001', 'video',  's3://byteats/vid/prep1.mp4', 1920, 1080, NULL, 240.00),
    ('a10', 'ORD1002', 'order',  NULL,                          NULL, NULL, NULL,  0.07)
) t(asset_id, order_id, modality, uri, width, height, edge_density, latency_s);

SELECT modality, count(*) AS assets, max(latency_s) AS max_latency_s
FROM media_files GROUP BY modality ORDER BY modality;

-- ----
CREATE TABLE tier_policy AS
SELECT * FROM (VALUES
    ('order',  0.1,   'stream, полный payload'),
    ('sensor', 1.0,   'hot + warm'),
    ('review', 5.0,   'текст + embedding'),
    ('image',  30.0,  'object storage + thumbnails'),
    ('video',  600.0, 'cold storage + keyframes')
) t(modality, target_s, storage);

SELECT m.asset_id, m.modality, m.latency_s, p.target_s
FROM media_files m JOIN tier_policy p USING (modality)
WHERE m.latency_s > p.target_s
ORDER BY m.asset_id;

-- ----
CREATE VIEW validation AS
SELECT asset_id, modality,
       CASE WHEN modality = 'image' AND least(width, height) < 640 THEN 'resolution below 640px'
            WHEN modality = 'image' AND edge_density < 0.02 THEN 'edge density below 0.02'
       END AS reason
FROM media_files;

SELECT modality, reason, count(*) AS dead_letters
FROM validation WHERE reason IS NOT NULL
GROUP BY modality, reason ORDER BY reason;

-- ----
CREATE TABLE embeddings AS
SELECT * FROM (VALUES
    ('a04', 'emb-a', 'v1', [0.90, 0.10, 0.00, 0.10]::FLOAT[4]),
    ('a05', 'emb-b', 'v2', [0.10, 0.90, 0.10, 0.00]::FLOAT[4]),
    ('a06', 'emb-b', 'v2', [0.85, 0.15, 0.05, 0.10]::FLOAT[4]),
    ('a07', 'emb-a', 'v1', [0.20, 0.80, 0.10, 0.10]::FLOAT[4]),
    ('a09', 'emb-b', 'v2', [0.10, 0.10, 0.90, 0.20]::FLOAT[4])
) t(asset_id, model, schema_version, vec);

SELECT e.asset_id, m.modality, e.model
FROM embeddings e JOIN media_files m USING (asset_id)
WHERE e.schema_version <> 'v2' ORDER BY e.asset_id;

-- ----
SELECT e.asset_id, m.modality,
       round(array_cosine_similarity(e.vec, [0.90, 0.10, 0.00, 0.10]::FLOAT[4]), 3) AS similarity
FROM embeddings e JOIN media_files m USING (asset_id)
WHERE e.schema_version = 'v2'
ORDER BY similarity DESC LIMIT 3;

-- ----
SELECT m.order_id,
       count(*) FILTER (WHERE m.modality = 'sensor' AND m.latency_s > 1.0) AS late_sensor,
       count(*) FILTER (WHERE m.modality = 'review') AS reviews
FROM media_files m GROUP BY m.order_id ORDER BY m.order_id;

-- ----
SELECT modality, count(*) AS rejected
FROM validation WHERE reason IS NOT NULL GROUP BY modality;

-- ----
SELECT e.model, count(*) AS vectors, count(DISTINCT m.modality) AS modalities
FROM embeddings e JOIN media_files m USING (asset_id)
GROUP BY e.model ORDER BY e.model;
