-- Шаг 1. Структурированные данные: таблица с типами столбцов
CREATE TABLE patients (patient_id INTEGER, name VARCHAR, birth_date DATE, sugar_mmol DECIMAL(3,1));
INSERT INTO patients VALUES
    (1, 'Ada Obi', DATE '1990-04-12', 5.4),
    (2, 'Tom Lee', DATE '1985-11-02', 7.8),
    (3, 'Mia Roe', DATE '2001-07-30', 6.1);

-- Полуструктурированные данные: JSON, у каждой записи свой набор ключей
CREATE TABLE events (doc JSON);
INSERT INTO events VALUES
    ('{"patient_id": 1, "type": "steps", "value": 8400}'),
    ('{"patient_id": 2, "type": "pulse", "value": 88, "device": {"brand": "Fit", "model": "X1"}}'),
    ('{"patient_id": 3, "type": "note", "text": "Жалоб нет"}');

-- Шаг 2. Проверяем: в таблицах 3 + 3 строки
SELECT 'patients' AS tbl, count(*) AS n FROM patients
UNION ALL
SELECT 'events', count(*) FROM events;

-- Задание 1. Структурированные данные: у кого сахар выше 6?
SELECT name, sugar_mmol FROM patients WHERE sugar_mmol > 6 ORDER BY name;

-- Задание 2. Полуструктурированные данные: достаём поля из JSON
SELECT
    doc->>'$.patient_id' AS patient_id,
    doc->>'$.type' AS type,
    doc->>'$.device.brand' AS brand
FROM events
ORDER BY 1;

-- Задание 3. Чистим данные из разных систем: даты, регистр, дубли
CREATE TABLE raw_records (source VARCHAR, name VARCHAR, birth VARCHAR);
INSERT INTO raw_records VALUES
    ('Hospital A', 'ada obi', '12/04/1990'),
    ('Hospital B', 'Ada Obi', '1990-04-12'),
    ('Lab', 'Tom Lee', '02.11.1985'),
    ('Hospital A', 'Mia Roe', NULL);

SELECT DISTINCT
    lower(name) AS name,
    coalesce(
        try_strptime(birth, '%d/%m/%Y'),
        try_strptime(birth, '%Y-%m-%d'),
        try_strptime(birth, '%d.%m.%Y')
    )::DATE AS birth_date
FROM raw_records
ORDER BY name;
