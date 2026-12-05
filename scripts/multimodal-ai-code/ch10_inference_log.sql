CREATE TABLE inference_log AS
SELECT i AS request_id,
       TIMESTAMP '2025-11-15 08:30:00' + INTERVAL (i * 3) SECOND AS ts,
       CASE WHEN i % 10 = 0 THEN 'v2.4' ELSE 'v2.3' END AS manifest,
       120 + hash(i) % 50 + CASE WHEN i % 10 = 0 AND i % 40 = 0 THEN 120 ELSE 0 END AS latency_ms,
       CASE WHEN i % 10 = 0 AND i % 40 = 0 THEN 'audio_missing'
            WHEN i % 37 = 0 THEN 'ocr_empty' ELSE 'ok' END AS status
FROM range(1, 201) t(i);

CREATE TABLE feedback AS
SELECT * FROM (VALUES
    (37, 'ocr'), (74, 'ocr'), (40, 'audio'), (80, 'audio'), (120, 'audio'),
    (55, 'fusion'), (148, 'vision')
) t(request_id, flagged_modality);

SELECT count(*) AS requests, count(DISTINCT manifest) AS manifests FROM inference_log;
SELECT manifest,
       count(*) AS requests,
       round(avg(latency_ms), 1) AS avg_ms,
       round(quantile_cont(latency_ms, 0.95), 1) AS p95_ms,
       round(avg((status <> 'ok')::INT), 3) AS failure_rate
FROM inference_log
GROUP BY manifest ORDER BY manifest;
SELECT l.manifest, f.flagged_modality, count(*) AS flags
FROM feedback f JOIN inference_log l USING (request_id)
GROUP BY ALL ORDER BY l.manifest, flags DESC;
CREATE TABLE segments AS
SELECT * FROM (VALUES
    ('rack_07', TIMESTAMP '2025-11-15 02:10:00', [0.90, 0.80, 0.10, 0.10]::FLOAT[4]),
    ('rack_07', TIMESTAMP '2025-11-15 02:10:05', [0.85, 0.90, 0.20, 0.10]::FLOAT[4]),
    ('rack_12', TIMESTAMP '2025-11-15 03:40:00', [0.10, 0.10, 0.90, 0.80]::FLOAT[4]),
    ('rack_12', TIMESTAMP '2025-11-15 03:40:05', [0.20, 0.10, 0.80, 0.90]::FLOAT[4]),
    ('rack_03', TIMESTAMP '2025-11-15 04:05:00', [0.70, 0.30, 0.50, 0.10]::FLOAT[4])
) t(rack, window_start, fused);
SELECT rack, window_start,
       round(array_cosine_similarity(fused, [0.90, 0.85, 0.10, 0.10]::FLOAT[4]), 3) AS similarity
FROM segments
ORDER BY similarity DESC
LIMIT 3;
