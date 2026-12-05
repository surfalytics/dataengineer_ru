-- Контракт как таблица, «каталог» из information_schema, отчёт о нарушениях.
CREATE TABLE object_images (
    object_id         INTEGER PRIMARY KEY,
    primary_image     VARCHAR,
    additional_images VARCHAR[],
    created_at        TIMESTAMP NOT NULL
);

CREATE TABLE contract (table_name VARCHAR, column_name VARCHAR, data_type VARCHAR, is_nullable VARCHAR);
INSERT INTO contract VALUES
    ('object_images', 'object_id',         'INTEGER',   'NO'),
    ('object_images', 'primary_image',     'VARCHAR',   'YES'),
    ('object_images', 'additional_images', 'VARCHAR[]', 'YES'),
    ('object_images', 'created_at',        'TIMESTAMP', 'NO');

-- Наш «каталог данных»: только метаданные, самих данных мы не читаем.
CREATE VIEW catalog AS
SELECT table_name, column_name, data_type, is_nullable
FROM information_schema.columns
WHERE table_schema = 'main' AND table_name = 'object_images';

CREATE VIEW violations AS
SELECT table_name, column_name, problem FROM (
    SELECT c.table_name, c.column_name,
           CASE WHEN k.column_name IS NULL THEN 'колонки нет в таблице'
                WHEN k.data_type <> c.data_type THEN 'тип ' || k.data_type || ', ожидали ' || c.data_type
                WHEN k.is_nullable <> c.is_nullable THEN 'NULL: ' || k.is_nullable || ', ожидали ' || c.is_nullable
           END AS problem
    FROM contract c
    LEFT JOIN catalog k USING (table_name, column_name)
) WHERE problem IS NOT NULL;

SELECT * FROM catalog ORDER BY column_name;

SELECT count(*) AS нарушений FROM violations;

-- Задание 1: команда переименовала колонку.
ALTER TABLE object_images RENAME COLUMN primary_image TO image;
SELECT * FROM violations;

-- Задание 2: команда сменила тип колонки.
ALTER TABLE object_images ALTER created_at TYPE VARCHAR;
SELECT * FROM violations ORDER BY column_name;

-- Задание 3: колонки в таблице, о которых контракт молчит.
SELECT k.table_name, k.column_name
FROM catalog k
LEFT JOIN contract c USING (table_name, column_name)
WHERE c.column_name IS NULL;
