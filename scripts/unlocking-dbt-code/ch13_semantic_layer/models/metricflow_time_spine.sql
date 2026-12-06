-- Таблица всех дат: нужна для метрик по времени
select cast(d as date) as date_day
from generate_series(date '2023-01-01', date '2025-12-31', interval 1 day) t(d)
