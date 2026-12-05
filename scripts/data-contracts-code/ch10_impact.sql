-- @setup
-- Граф зависимостей: от какого актива зависит какой и какая команда владеет зависимым активом
CREATE TABLE lineage AS
SELECT * FROM (VALUES
  ('app.orders',          'raw.orders',           'data-platform'),
  ('raw.orders',          'dwh.fct_orders',       'analytics'),
  ('dwh.fct_orders',      'bi.revenue_dashboard', 'bi'),
  ('dwh.fct_orders',      'ml.pricing_features',  'ml'),
  ('ml.pricing_features', 'ml.pricing_model',     'ml'),
  ('app.users',           'raw.users',            'data-platform'),
  ('raw.users',           'dwh.dim_users',        'analytics')
) t(upstream, downstream, team);
-- Все активы ниже app.orders, с глубиной
CREATE VIEW impact_orders AS
WITH RECURSIVE impact(asset, team, depth) AS (
  SELECT downstream, team, 1 FROM lineage WHERE upstream = 'app.orders'
  UNION ALL
  SELECT l.downstream, l.team, i.depth + 1
  FROM lineage l JOIN impact i ON l.upstream = i.asset
)
SELECT * FROM impact;
-- Заказы после смены логики в приложении: типы колонок те же
CREATE TABLE orders AS
SELECT * FROM (VALUES
  (1, DATE '2026-03-01', 'SPRING',  DATE '2026-03-31'),
  (2, DATE '2026-03-02', NULL,      NULL),
  (3, DATE '2026-04-05', 'SPRING',  DATE '2026-03-31'),
  (4, DATE '2026-04-06', 'WELCOME', DATE '2026-12-31'),
  (5, DATE '2026-04-07', 'SPRING',  DATE '2026-03-31')
) t(order_id, order_date, promo_code, promo_expiry_date);
-- @impact
SELECT depth, asset, team FROM impact_orders ORDER BY depth, asset;
-- @notify
SELECT team, count(*) AS assets, min(depth) AS closest
FROM impact_orders GROUP BY team ORDER BY closest, team;
-- @schema
SELECT column_name, data_type FROM information_schema.columns
WHERE table_name = 'orders' ORDER BY ordinal_position;
-- @drift
SELECT order_id, order_date, promo_code, promo_expiry_date
FROM orders
WHERE promo_code IS NOT NULL AND promo_expiry_date < order_date
ORDER BY order_id;
-- @task1
SELECT asset FROM impact_orders WHERE team = 'ml' ORDER BY depth;
-- @task2
SELECT count(*) AS bad_rows FROM orders
WHERE promo_code IS NOT NULL AND promo_expiry_date < order_date;
