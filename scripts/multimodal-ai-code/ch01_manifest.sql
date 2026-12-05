CREATE TABLE manifest AS
SELECT * FROM (VALUES
    ('enc_001', 'P001', 'xray',   TIMESTAMP '2025-09-22 14:00:00', 'RadiologyPACS', 0.92, [0.90, 0.10, 0.00, 0.10]::FLOAT[4]),
    ('enc_001', 'P001', 'note',   TIMESTAMP '2025-09-22 14:20:00', 'EHR',           0.88, [0.80, 0.20, 0.10, 0.10]::FLOAT[4]),
    ('enc_001', 'P001', 'vitals', TIMESTAMP '2025-09-22 14:05:00', 'ICU_monitor',   1.00, NULL::FLOAT[4]),
    ('enc_002', 'P002', 'xray',   TIMESTAMP '2025-09-22 15:00:00', 'RadiologyPACS', 0.95, [0.10, 0.90, 0.10, 0.00]::FLOAT[4]),
    ('enc_002', 'P002', 'note',   TIMESTAMP '2025-09-22 17:10:00', 'EHR',           0.90, [0.00, 0.80, 0.20, 0.10]::FLOAT[4]),
    ('enc_002', 'P002', 'vitals', TIMESTAMP '2025-09-22 15:02:00', 'ICU_monitor',   1.00, NULL::FLOAT[4]),
    ('enc_003', 'P003', 'xray',   TIMESTAMP '2025-09-22 16:00:00', 'RadiologyPACS', 0.90, [0.85, 0.15, 0.05, 0.10]::FLOAT[4]),
    ('enc_003', 'P003', 'note',   TIMESTAMP '2025-09-22 16:15:00', 'EHR',           0.85, [0.10, 0.10, 0.90, 0.20]::FLOAT[4]),
    ('enc_004', 'P004', 'xray',   TIMESTAMP '2025-09-22 16:30:00', 'RadiologyPACS', 0.20, [0.50, 0.50, 0.50, 0.50]::FLOAT[4]),
    ('enc_004', 'P004', 'note',   TIMESTAMP '2025-09-22 16:40:00', NULL,            0.85, [0.20, 0.10, 0.80, 0.30]::FLOAT[4])
) t(encounter_id, entity_id, modality, ts, provenance, quality_score, embedding);

SELECT modality, count(*) AS records FROM manifest GROUP BY modality ORDER BY modality;
SELECT encounter_id, modality,
       CASE WHEN provenance IS NULL THEN 'нет provenance: reject'
            ELSE 'quality_score < 0.3: quarantine' END AS problem
FROM manifest
WHERE provenance IS NULL OR quality_score < 0.3;
CREATE TABLE curated AS
SELECT encounter_id,
       any_value(entity_id) AS entity_id,
       max(ts) FILTER (WHERE modality = 'xray')   AS xray_ts,
       max(ts) FILTER (WHERE modality = 'note')   AS note_ts,
       max(ts) FILTER (WHERE modality = 'vitals') AS vitals_ts,
       count(*) AS modalities
FROM manifest
WHERE provenance IS NOT NULL AND quality_score >= 0.3
GROUP BY encounter_id
ORDER BY encounter_id;

SELECT * FROM curated;
SELECT encounter_id, note_ts - xray_ts AS note_lag
FROM curated
WHERE note_ts - xray_ts > INTERVAL 30 MINUTE;
SELECT encounter_id, 3 - modalities AS missing_modalities
FROM curated
WHERE modalities < 3;
SELECT n.encounter_id AS note_encounter,
       round(array_cosine_similarity(x.embedding, n.embedding), 3) AS similarity
FROM manifest x
JOIN manifest n ON n.modality = 'note' AND n.provenance IS NOT NULL
WHERE x.encounter_id = 'enc_001' AND x.modality = 'xray'
ORDER BY similarity DESC
LIMIT 3;
