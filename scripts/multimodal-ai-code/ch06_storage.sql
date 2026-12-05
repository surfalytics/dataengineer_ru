-- Шаг 1. Файлы по modality, инциденты с mock-embedding из 4 чисел, граф рёбрами
CREATE TABLE media_files AS
SELECT * FROM (VALUES
  ('kpi_2026-12-01.parquet', 'table', 'Zone 14', 40000000,  DATE '2026-12-01'),
  ('kpi_2026-10-01.parquet', 'table', 'Zone 14', 38000000,  DATE '2026-10-01'),
  ('A3_drone_1120.jpeg',     'image', 'Zone 14', 4200000,   DATE '2026-11-20'),
  ('A3_drone_0815.jpeg',     'image', 'Zone 14', 4100000,   DATE '2026-08-15'),
  ('A4_drone_0610.mp4',      'video', 'Zone 14', 900000000, DATE '2026-06-10'),
  ('ran_log_1128.ndjson',    'log',   'Zone 11', 120000000, DATE '2026-11-28'),
  ('ran_log_0901.ndjson',    'log',   'Zone 11', 110000000, DATE '2026-09-01')
) t(file_name, modality, zone, size_bytes, created);

CREATE TABLE incidents AS
SELECT * FROM (VALUES
  ('INC1', 'Zone 14', 'A3', DATE '2026-11-25', 'packet loss on tower',    [0.9, 0.1, 0.0, 0.2]::FLOAT[4]),
  ('INC2', 'Zone 14', 'A3', DATE '2026-11-27', 'firmware update failed',  [0.2, 0.1, 0.0, 0.9]::FLOAT[4]),
  ('INC3', 'Zone 14', 'A4', DATE '2026-11-28', 'signal degradation',      [0.8, 0.2, 0.1, 0.1]::FLOAT[4]),
  ('INC4', 'Zone 11', 'B7', DATE '2026-11-29', 'packet loss on router',   [0.9, 0.2, 0.0, 0.3]::FLOAT[4]),
  ('INC5', 'Zone 14', 'A3', DATE '2026-09-10', 'antenna misaligned',      [0.4, 0.9, 0.0, 0.0]::FLOAT[4]),
  ('INC6', 'Zone 14', 'A4', DATE '2026-10-02', 'power outage',            [0.1, 0.1, 0.9, 0.0]::FLOAT[4])
) t(incident_id, zone, asset_id, created, descr, emb);

CREATE TABLE edges AS
SELECT * FROM (VALUES
  ('A3', 'A4', 'ADJACENT_TO'), ('INC1', 'A3', 'AFFECTS'), ('INC2', 'A3', 'AFFECTS'),
  ('INC3', 'A4', 'AFFECTS'), ('INC5', 'A3', 'AFFECTS'), ('INC4', 'B7', 'AFFECTS'), ('INC6', 'A4', 'AFFECTS'), ('INC2', 'Tech_124', 'RESOLVED_BY'),
  ('INC1', 'INC2', 'RELATED_TO')
) t(src, dst, rel);

-- Шаг 2. Проверяем: у каждого инцидента с ребром AFFECTS должен быть актив из таблицы (ожидаем 0 строк)
SELECT e.src FROM edges e WHERE e.rel = 'AFFECTS' AND e.src NOT IN (SELECT incident_id FROM incidents)
UNION ALL
SELECT i.incident_id FROM incidents i WHERE i.incident_id NOT IN (SELECT src FROM edges WHERE rel = 'AFFECTS');

-- Задание 1. Уровень хранения по возрасту файла: hot до 30 дней, warm до 90, остальное cold
SELECT modality,
       CASE WHEN DATE '2026-12-01' - created <= 30 THEN 'hot'
            WHEN DATE '2026-12-01' - created <= 90 THEN 'warm' ELSE 'cold' END AS tier,
       count(*) AS files, round(sum(size_bytes) / 1e6) AS mb
FROM media_files GROUP BY ALL ORDER BY modality, tier;

-- Задание 2. Гибридный поиск: похоже на запрос, но только Zone 14 и последние 30 дней
SELECT incident_id, descr,
       round(array_cosine_similarity(emb, [0.9, 0.1, 0.0, 0.3]::FLOAT[4]), 2) AS score
FROM incidents
WHERE zone = 'Zone 14' AND created >= DATE '2026-12-01' - INTERVAL 30 DAY
ORDER BY score DESC LIMIT 3;

-- Задание 3. Обход графа на 2 шага от инцидента INC1 (рёбра в обе стороны)
WITH RECURSIVE both_ways AS (
  SELECT src AS a, dst AS b, rel FROM edges
  UNION ALL SELECT dst, src, rel FROM edges
), walk(node, depth) AS (
  SELECT 'INC1', 0
  UNION ALL
  SELECT w.b, walk.depth + 1 FROM walk JOIN both_ways w ON w.a = walk.node WHERE walk.depth < 2
)
SELECT node, min(depth) AS hops FROM walk WHERE node <> 'INC1' GROUP BY node ORDER BY hops, node;
