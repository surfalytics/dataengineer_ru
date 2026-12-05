-- @setup
-- Сделки, которые пакетная загрузка скопировала из CRM в staging. Целевая таблица deals пока пустая
CREATE TABLE staging_deals AS SELECT * FROM (VALUES
  (1, 'won',  12000.0, 'ann@example.com', DATE '2025-06-01'),
  (2, 'new',   5000.0, 'bob@example.com', NULL),
  (3, 'lost',   800.0, NULL,              DATE '2025-06-10'),
  (4, 'WON',   -300.0, 'ann@example.com', DATE '2025-06-12'),
  (5, 'won',  70000.0, 'cid@example.com', DATE '2027-01-01'),
  (5, 'new',    100.0, 'bob@example.com', NULL)
) t(deal_id, stage, amount_usd, owner_email, closed_at);
CREATE TABLE deals AS SELECT * FROM staging_deals WHERE false;
CREATE TABLE quarantine_deals AS SELECT * FROM staging_deals WHERE false;
-- @rules
-- Правила контракта: одна строка на нарушение
CREATE VIEW violations AS
SELECT 'stage вне списка' AS rule, deal_id FROM staging_deals WHERE stage NOT IN ('new', 'won', 'lost')
UNION ALL SELECT 'amount_usd меньше 0', deal_id FROM staging_deals WHERE amount_usd < 0
UNION ALL SELECT 'closed_at в будущем', deal_id FROM staging_deals WHERE closed_at > DATE '2025-06-30'
UNION ALL SELECT 'дубль deal_id', deal_id FROM staging_deals GROUP BY deal_id HAVING count(*) > 1;
-- @report
SELECT rule, list(deal_id ORDER BY deal_id) AS deal_ids FROM violations GROUP BY rule ORDER BY rule;
-- @gate
INSERT INTO quarantine_deals SELECT * FROM staging_deals WHERE deal_id IN (SELECT deal_id FROM violations);
INSERT INTO deals SELECT * FROM staging_deals WHERE deal_id NOT IN (SELECT deal_id FROM violations);
SELECT (SELECT count(*) FROM deals) AS in_deals, (SELECT count(*) FROM quarantine_deals) AS in_quarantine;
-- @task1
SELECT round(count(*) FILTER (WHERE owner_email IS NULL) / count(*), 2) AS null_share FROM staging_deals;
-- @task2
SELECT CASE WHEN count(*) = 0 THEN 'PROMOTE' ELSE 'BLOCK' END AS decision FROM violations;
