-- Шаг 1. Создаём данные
-- Кадры видео (30 FPS): с 3.0 до 4.6 с кадров нет
CREATE TABLE video_frames AS
SELECT i AS frame_id, round(i / 30.0, 3) AS ts
FROM range(0, 300) t(i)
WHERE NOT (i / 30.0 > 3.0 AND i / 30.0 < 4.6);

-- Целевые метки времени: каждые 0.5 с
CREATE TABLE targets AS
SELECT round(0.5 * k, 1) AS ts FROM range(1, 19) t(k);

-- Журнал экспериментов: тройка data / code / config задаёт эксперимент
CREATE TABLE experiments AS
SELECT * FROM (VALUES
  ('exp-01', 'lbm_dataset_v21', 'mfcc',     true,  0.81),
  ('exp-02', 'lbm_dataset_v22', 'mfcc',     true,  0.83),
  ('exp-03', 'lbm_dataset_v23', 'wav2vec',  true,  0.88),
  ('exp-04', 'lbm_dataset_v23', 'wav2vec',  false, 0.84),
  ('exp-05', 'lbm_dataset_v23', 'mfcc',     false, 0.80)
) AS t(exp_id, dataset_version, audio_encoder, imu_in_fusion, accuracy);

-- Значения drift по окнам; порог у каждой modality свой
CREATE TABLE drift_log AS
SELECT * FROM (VALUES
  (0,'video',0.02,0.25),(1,'video',0.04,0.25),(2,'video',4.52,0.25),(3,'video',0.09,0.25),
  (4,'video',0.10,0.25),(5,'video',0.05,0.25),
  (0,'audio',0.04,0.10),(1,'audio',0.03,0.10),(2,'audio',0.04,0.10),(3,'audio',0.02,0.10),
  (4,'audio',1.05,0.10),(5,'audio',1.11,0.10),(6,'audio',1.07,0.10)
) AS t(win, modality, drift, threshold);

-- Шаг 2. Проверяем: для каких меток нет кадра в допуске ±0.25 с (ждём 2 строки)
SELECT t.ts, round(abs(t.ts - v.ts), 3) AS gap
FROM targets t
CROSS JOIN LATERAL (SELECT ts FROM video_frames ORDER BY abs(t.ts - ts) LIMIT 1) v
WHERE abs(t.ts - v.ts) > 0.25
ORDER BY t.ts;

-- Задание 1. Сколько составных примеров получится из кадров видео?
SELECT count(*) AS examples
FROM targets t
CROSS JOIN LATERAL (SELECT ts FROM video_frames ORDER BY abs(t.ts - ts) LIMIT 1) v
WHERE abs(t.ts - v.ts) <= 0.25;

-- Задание 2. Какой audio encoder лучше и сколько экспериментов его проверяли?
SELECT audio_encoder, count(*) AS runs, round(avg(accuracy), 3) AS avg_accuracy,
       max_by(exp_id, accuracy) AS best_run
FROM experiments
GROUP BY audio_encoder
ORDER BY avg_accuracy DESC;

-- Задание 3. Где drift держится три окна подряд (sustained), а не вспыхнул один раз?
WITH flagged AS (
  SELECT *, drift > threshold AS over FROM drift_log
), run3 AS (
  SELECT modality, win,
         bool_and(over) OVER (PARTITION BY modality ORDER BY win
                              ROWS BETWEEN 2 PRECEDING AND CURRENT ROW) AS sustained,
         count(*) OVER (PARTITION BY modality ORDER BY win
                        ROWS BETWEEN 2 PRECEDING AND CURRENT ROW) AS n
  FROM flagged
)
SELECT modality, min(win) AS trigger_window
FROM run3
WHERE sustained AND n = 3
GROUP BY modality;
