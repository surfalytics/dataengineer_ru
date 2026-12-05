-- Реестр consumer: кто использует какой data asset и насколько это важно
CREATE TABLE consumers AS
SELECT * FROM (VALUES
  ('orders', 'weekly-cfo-report',  'production'),
  ('orders', 'recommendations-ml', 'production'),
  ('orders', 'finance-dashboard',  'production'),
  ('orders', 'analyst-notebook-1', 'exploration'),
  ('orders', 'analyst-notebook-2', 'exploration'),
  ('orders', 'old-test-query',     'exploration'),
  ('visits', 'weekly-cfo-report',  'production'),
  ('visits', 'analyst-notebook-1', 'exploration')
) t(asset, consumer, tier);

-- Команда приложения хочет переименовать orders.status. Кого предупредить?
SELECT consumer, tier,
       CASE tier WHEN 'production' THEN 'предупредить до выкатки'
                 ELSE 'в общую сводку' END AS action
FROM consumers
WHERE asset = 'orders'
ORDER BY tier DESC, consumer;

-- Сколько всего consumer и скольких надо предупреждать лично
SELECT asset, count(*) AS all_consumers,
       count(*) FILTER (WHERE tier = 'production') AS to_notify
FROM consumers
GROUP BY asset
ORDER BY asset;
