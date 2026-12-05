-- @setup_matrix
-- Критерии и их веса (1-10): чем важнее критерий для успеха пилота, тем выше вес
CREATE TABLE weights AS
SELECT * FROM (VALUES
  ('business_criticality', 10), ('engagement', 7), ('low_volatility', 2),
  ('simple_dependencies', 4), ('ease', 4), ('fixable_quality', 6), ('visibility', 7)
) t(criterion, weight);
-- Оценки кандидатов (1-5): чем выше, тем лучше подходит для пилота
CREATE TABLE scores AS
SELECT * FROM (VALUES
  ('shipping_cost_ledger', 4, 4, 3, 5, 5, 4, 3),
  ('dealer_forecast',      5, 3, 2, 3, 2, 4, 5),
  ('carrier_metrics',      4, 4, 4, 4, 3, 2, 3),
  ('parts_inventory',      5, 2, 2, 3, 2, 1, 4),
  ('machine_logs',         2, 2, 4, 2, 3, 5, 1)
) t(product, business_criticality, engagement, low_volatility,
    simple_dependencies, ease, fixable_quality, visibility);
-- @rank
SELECT product, sum(s.score * w.weight) AS total
FROM (UNPIVOT scores ON COLUMNS(* EXCLUDE product) INTO NAME criterion VALUE score) s
JOIN weights w USING (criterion)
GROUP BY product
ORDER BY total DESC, product;
-- @setup_stakeholders
-- Участники цепочки: влияние и интерес (1-5)
CREATE TABLE stakeholders AS
SELECT * FROM (VALUES
  ('Руководитель логистики', 5, 5),
  ('Финансы', 4, 4),
  ('Вице-президент цепочки поставок', 5, 2),
  ('Команда аналитики', 2, 5),
  ('Software engineers', 3, 2),
  ('Бухгалтерия поставщиков', 1, 1)
) t(stakeholder, influence, interest);
-- Риски: вероятность и влияние (1-5)
CREATE TABLE risks AS
SELECT * FROM (VALUES
  ('Разработчики не выделят время на пилот', 4, 5),
  ('Нужен драйвер для самописной ERP', 4, 2),
  ('Лидер финансов боится потерять роль', 2, 5),
  ('Смена владельца источника в середине пилота', 1, 2)
) t(risk, probability, impact);
-- @quadrants
SELECT stakeholder,
  CASE WHEN influence >= 3 AND interest >= 3 THEN 'чемпион: обновлять и решать вместе'
       WHEN influence >= 3 THEN 'влиятельный, но не вовлечён: редкие обновления'
       WHEN interest >= 3 THEN 'вовлечён, но слабое влияние: держать в курсе'
       ELSE 'минимум внимания: короткий статус раз в месяц' END AS что_делать
FROM stakeholders
ORDER BY influence DESC, interest DESC, stakeholder;
-- @risk_plan
SELECT risk,
  CASE WHEN probability >= 3 AND impact >= 3 THEN 'план снижения до предложения'
       WHEN probability >= 3 THEN 'небольшие защиты'
       WHEN impact >= 3 THEN 'план «если-то» и ранние сигналы'
       ELSE 'список наблюдения' END AS план
FROM risks
ORDER BY probability * impact DESC, risk;
-- @setup_survey
-- Опрос: убеждены ли руководители, что статус-кво недопустим
CREATE TABLE managers AS
SELECT i AS manager_id, i IN (1, 2, 3, 5, 6, 8, 9, 11) AS convinced
FROM range(1, 13) t(i);
-- @urgency
SELECT count(*) AS managers,
       count(*) FILTER (WHERE convinced) AS convinced,
       round(100.0 * count(*) FILTER (WHERE convinced) / count(*), 1) AS share_pct,
       CASE WHEN count(*) FILTER (WHERE convinced) >= 0.75 * count(*)
            THEN 'порог 75% достигнут' ELSE 'порог 75% не достигнут' END AS verdict
FROM managers;
-- @urgency_need
SELECT ceil(0.75 * count(*))::INTEGER - count(*) FILTER (WHERE convinced) AS need_more
FROM managers;
-- @sensitivity
WITH w AS (
  SELECT criterion, CASE WHEN criterion = 'visibility' THEN 10 ELSE weight END AS weight FROM weights
)
SELECT product, sum(s.score * w.weight) AS total
FROM (UNPIVOT scores ON COLUMNS(* EXCLUDE product) INTO NAME criterion VALUE score) s
JOIN w USING (criterion)
GROUP BY product
ORDER BY total DESC, product;
