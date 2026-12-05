-- Журнал fusion: когда пришёл сигнал каждой modality (NULL = не пришёл вообще). Окно fusion: 250 мс.
CREATE TABLE fusion_log AS
SELECT s AS session_id, m.modality,
       CASE WHEN h % 100 < m.null_pct THEN NULL
            ELSE m.base_ms + (h // 100) % m.spread_ms END AS arrival_ms
FROM range(1, 501) t(s)
CROSS JOIN (VALUES ('voice', 100, 160, 3), ('screen', 120, 160, 14),
                   ('ticket', 80, 120, 1), ('account', 20, 100, 0)) m(modality, base_ms, spread_ms, null_pct)
CROSS JOIN LATERAL (SELECT hash(s::VARCHAR || m.modality) % 100000 AS h) x;

-- Пороги слоя 2 из конфига StreamKit
CREATE TABLE thresholds AS
SELECT * FROM (VALUES ('late_arrival_rate', 0.05, 0.15), ('modality_null_rate', 0.10, 0.25)) t(metric, warn, crit);

-- Прошлые закрытые сессии с embedding (4 измерения для примера). Скорость модели: text быстро, voice и screen медленнее.
CREATE TABLE past_sessions AS
SELECT * FROM (VALUES
    (1, 'ticket', 'Ошибка E-402 при оплате',        [0.9, 0.1, 0.0, 0.1]::FLOAT[4]),
    (2, 'ticket', 'Не приходит письмо с паролем',   [0.0, 0.9, 0.2, 0.0]::FLOAT[4]),
    (3, 'voice',  'Звонок: двойное списание, E-402', [0.8, 0.2, 0.1, 0.1]::FLOAT[4]),
    (4, 'screen', 'Кадр: окно ошибки E-402',        [0.9, 0.0, 0.1, 0.2]::FLOAT[4]),
    (5, 'voice',  'Звонок: сброс пароля',           [0.1, 0.8, 0.3, 0.0]::FLOAT[4])
) t(session_id, modality, summary, emb);

-- Проверка на шаге 2: слой 2 по каждой modality
CREATE VIEW layer2 AS
SELECT modality,
       round(avg((arrival_ms > 250)::INT), 3)  AS late_arrival_rate,
       round(avg((arrival_ms IS NULL)::INT), 3) AS modality_null_rate
FROM fusion_log GROUP BY modality;

-- Дневной отчёт shadow-режима: 10 дней
CREATE TABLE shadow_daily AS
SELECT * FROM (VALUES
    (1, 0.86, 4.1, 0.010), (2, 0.87, 4.4, 0.012), (3, 0.89, 4.6, 0.010), (4, 0.90, 4.3, 0.015),
    (5, 0.89, 4.8, 0.012), (6, 0.91, 4.5, 0.011), (7, 0.92, 4.2, 0.010), (8, 0.90, 4.4, 0.013),
    (9, 0.91, 4.0, 0.010), (10, 0.93, 4.1, 0.009)
) t(day, agreement, p95_s, fail_rate);

-- Шаг 2: проверка слоя 2
SELECT * FROM layer2 ORDER BY modality;

-- Задание 1: статус каждой modality по порогам warn / crit
SELECT l.modality, l.late_arrival_rate, l.modality_null_rate,
       CASE WHEN l.late_arrival_rate >= a.crit OR l.modality_null_rate >= b.crit THEN 'critical'
            WHEN l.late_arrival_rate >= a.warn OR l.modality_null_rate >= b.warn THEN 'warn'
            ELSE 'ok' END AS status
FROM layer2 l, thresholds a, thresholds b
WHERE a.metric = 'late_arrival_rate' AND b.metric = 'modality_null_rate'
ORDER BY l.modality;

-- Задание 2, волна 1: быстрый поиск только по тикетам
SELECT session_id, modality, summary,
       round(array_cosine_similarity(emb, [0.85, 0.1, 0.05, 0.1]::FLOAT[4]), 3) AS score
FROM past_sessions
WHERE modality = 'ticket'
ORDER BY score DESC LIMIT 3;

-- Задание 2, волна 2: тот же запрос по всем modalities
SELECT session_id, modality, summary,
       round(array_cosine_similarity(emb, [0.85, 0.1, 0.05, 0.1]::FLOAT[4]), 3) AS score
FROM past_sessions
ORDER BY score DESC LIMIT 3;

-- Задание 3: можно ли выпускать screen из shadow в canary? Нужно 7 хороших дней подряд
WITH days AS (
    SELECT day,
           (agreement > 0.88 AND p95_s < 5 AND fail_rate < 0.02) AS good,
           day - row_number() OVER (PARTITION BY (agreement > 0.88 AND p95_s < 5 AND fail_rate < 0.02) ORDER BY day) AS grp
    FROM shadow_daily
)
SELECT max(streak) AS best_streak, max(streak) >= 7 AS ready_for_canary
FROM (SELECT grp, count(*) AS streak FROM days WHERE good GROUP BY grp);
