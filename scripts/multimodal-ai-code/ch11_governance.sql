-- Шаг 1. Каталог активов и граф lineage
CREATE TABLE assets AS SELECT * FROM (VALUES
    ('v1',  'raw',     'video',     'eu-west', 'pii_face',  'S1'),
    ('v2',  'raw',     'video',     'eu-west', 'pii_face',  'S2'),
    ('au1', 'raw',     'audio',     'eu-west', 'pii_voice', 'S1'),
    ('t1',  'raw',     'telemetry', 'us-east', 'none',      NULL),
    ('f1',  'feature', 'fused',     'eu-west', 'pii_face',  NULL),
    ('f2',  'feature', 'video',     'eu-west', 'pii_face',  NULL),
    ('f3',  'feature', 'telemetry', 'us-east', 'none',      NULL),
    ('ds1', 'dataset', 'fused',     'eu-west', 'pii_face',  NULL),
    ('ds2', 'dataset', 'fused',     'us-east', 'pii_face',  NULL),
    ('m1',  'model',   'fused',     'eu-west', 'pii_face',  NULL),
    ('m2',  'model',   'fused',     'us-east', 'pii_face',  NULL)
) t(asset_id, kind, modality, region, policy_tag, subject_id);

CREATE TABLE lineage AS SELECT * FROM (VALUES
    ('f1', 'v1'), ('f1', 'au1'), ('f2', 'v2'), ('f3', 't1'),
    ('ds1', 'f1'), ('ds1', 'f2'), ('ds2', 'f1'), ('ds2', 'f3'),
    ('m1', 'ds1'), ('m2', 'ds2')
) t(child_id, parent_id);

-- Шаг 2. Проверка: у каждого raw-актива есть policy tag (ждём 0 строк)
SELECT asset_id FROM assets WHERE kind = 'raw' AND policy_tag IS NULL;

-- Задание 1. Данные из EU, которые попали в другой регион
SELECT c.asset_id AS нарушитель, c.region AS его_регион, p.asset_id AS источник, p.region AS регион_источника
FROM lineage l
JOIN assets c ON c.asset_id = l.child_id
JOIN assets p ON p.asset_id = l.parent_id
WHERE p.region LIKE 'eu-%' AND c.region <> p.region;

-- Задание 2. Запрос на удаление: что построено из данных субъекта S1
WITH RECURSIVE affected(asset_id) AS (
    SELECT asset_id FROM assets WHERE subject_id = 'S1'
    UNION
    SELECT l.child_id FROM lineage l JOIN affected a ON l.parent_id = a.asset_id
)
SELECT a.kind, count(*) AS активов, string_agg(a.asset_id, ', ' ORDER BY a.asset_id) AS какие
FROM affected f JOIN assets a USING (asset_id)
GROUP BY a.kind ORDER BY a.kind;

-- Задание 3. Отчёт для аудитора: активы по регионам и тегам
SELECT region, policy_tag, count(*) AS активов
FROM assets GROUP BY region, policy_tag ORDER BY region, policy_tag;
