-- Каталог метаданных: уровень секретности и владелец каждого столбца
CREATE TABLE catalog AS
SELECT * FROM (VALUES
  ('customers', 'customer_id',  'private',      'sales'),
  ('customers', 'city',         'private',      'sales'),
  ('customers', 'email',        'restricted',   'sales'),
  ('customers', 'phone',        'restricted',   NULL),
  ('products',  'product_name', 'public',       'marketing'),
  ('orders',    'amount',       'confidential', 'finance')
) t(table_name, column_name, classification, owner);

-- Порядок уровней: чем больше число, тем секретнее
CREATE TABLE levels AS
SELECT * FROM (VALUES
  ('public', 1), ('private', 2), ('confidential', 3), ('restricted', 4)
) t(classification, level);

-- Роль видит всё до своего максимального уровня
CREATE TABLE roles AS
SELECT * FROM (VALUES
  ('analyst', 'private'), ('finance', 'confidential'), ('dpo', 'restricted')
) t(role, max_class);
-- ### check1
SELECT table_name, column_name FROM catalog WHERE owner IS NULL;
-- ### fix
UPDATE catalog SET owner = 'sales' WHERE column_name = 'phone';
-- ### check2
SELECT count(*) AS columns_without_owner FROM catalog WHERE owner IS NULL;
-- ### task1
SELECT c.table_name, c.column_name, c.classification
FROM catalog c
JOIN levels l ON l.classification = c.classification
WHERE l.level <= (
  SELECT lv.level
  FROM roles r JOIN levels lv ON lv.classification = r.max_class
  WHERE r.role = 'analyst')
ORDER BY c.table_name, c.column_name;
-- ### task2a
CREATE TABLE pii_events AS
SELECT i AS event_id,
       'user' || i || '@example.com' AS email,
       DATE '2026-12-01' - CAST(i * 7 AS INTEGER) AS created_at
FROM range(1, 8) t(i);
-- ### task2b
SELECT event_id, created_at FROM pii_events
WHERE created_at < DATE '2026-12-01' - 30
ORDER BY event_id;
-- ### task2c
DELETE FROM pii_events WHERE created_at < DATE '2026-12-01' - 30;
-- ### task2d
SELECT count(*) AS rows_left, min(created_at) AS oldest FROM pii_events;
-- ### task3a
CREATE TABLE lineage AS
SELECT * FROM (VALUES
  ('crm.customers',  'stg_customers'),
  ('shop.orders',    'stg_orders'),
  ('stg_customers',  'dim_customer'),
  ('stg_orders',     'fct_orders'),
  ('dim_customer',   'report_revenue'),
  ('fct_orders',     'report_revenue'),
  ('fct_orders',     'report_churn')
) t(source, target);
-- ### task3b
WITH RECURSIVE downstream(node, depth) AS (
  SELECT 'shop.orders', 0
  UNION ALL
  SELECT l.target, d.depth + 1
  FROM lineage l JOIN downstream d ON l.source = d.node
)
SELECT node, depth FROM downstream ORDER BY depth, node;
