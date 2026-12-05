-- @setup
-- Реестр data asset: что у нас вообще есть и насколько оно важно
CREATE TABLE assets AS SELECT * FROM (VALUES
  (1, 'orders',               'tier1'),
  (2, 'payments',             'tier1'),
  (3, 'logistics_cost_ledger','tier1'),
  (4, 'visits',               'tier2'),
  (5, 'customers',            'tier2'),
  (6, 'inventory',            'tier2'),
  (7, 'clicks',               'tier3'),
  (8, 'tmp_export',           'tier3')
) t(asset_id, asset, tier);

-- Контракты и их статус. Программа data contracts стартовала 2025-01-06
CREATE TABLE contracts AS SELECT * FROM (VALUES
  (1, 3, DATE '2025-01-20', 'implemented'),
  (2, 1, DATE '2025-03-03', 'implemented'),
  (3, 2, DATE '2025-03-17', 'implemented'),
  (4, 4, DATE '2025-04-07', 'accepted'),
  (5, 5, DATE '2025-04-21', 'drafted'),
  (6, 6, DATE '2025-05-05', 'drafted'),
  (7, 8, DATE '2025-02-10', 'archived')
) t(contract_id, asset_id, drafted_on, status);

-- Алерты проверок контракта: когда сработал, когда решён, ложный ли, ушёл ли на эскалацию
CREATE TABLE alerts AS SELECT * FROM (VALUES
  (1,  3, TIMESTAMP '2025-02-03 09:00', TIMESTAMP '2025-02-03 15:00', false, false),
  (2,  3, TIMESTAMP '2025-02-10 11:00', TIMESTAMP '2025-02-10 12:00', true,  false),
  (3,  1, TIMESTAMP '2025-03-12 08:00', TIMESTAMP '2025-03-12 20:00', false, true),
  (4,  1, TIMESTAMP '2025-03-20 14:00', TIMESTAMP '2025-03-20 17:00', false, false),
  (5,  2, TIMESTAMP '2025-04-02 10:00', TIMESTAMP '2025-04-03 10:00', false, true),
  (6,  2, TIMESTAMP '2025-04-15 16:00', TIMESTAMP '2025-04-15 18:00', true,  false),
  (7,  3, TIMESTAMP '2025-05-06 09:00', TIMESTAMP '2025-05-06 11:00', false, false),
  (8,  1, TIMESTAMP '2025-05-19 13:00', TIMESTAMP '2025-05-19 16:00', false, false),
  (9,  2, TIMESTAMP '2025-06-03 07:00', TIMESTAMP '2025-06-03 08:00', false, false),
  (10, 3, TIMESTAMP '2025-06-17 15:00', TIMESTAMP '2025-06-17 16:00', false, false)
) t(alert_id, asset_id, raised_at, resolved_at, false_positive, escalated);

-- Тикеты об инцидентах по отчёту logistics_cost_ledger: контракт включили в мае
CREATE TABLE tickets AS SELECT * FROM (VALUES
  (DATE '2025-01-01', 15), (DATE '2025-02-01', 13), (DATE '2025-03-01', 14),
  (DATE '2025-04-01', 14), (DATE '2025-05-01', 3),  (DATE '2025-06-01', 1)
) t(month, n_tickets);
-- @funnel
SELECT status, count(*) AS contracts
FROM contracts
GROUP BY status
ORDER BY contracts DESC, status;
-- @coverage
SELECT a.tier,
       count(*) AS assets,
       count(c.asset_id) AS under_contract,
       round(100.0 * count(c.asset_id) / count(*), 0) AS coverage_pct
FROM assets a
LEFT JOIN contracts c ON c.asset_id = a.asset_id AND c.status = 'implemented'
GROUP BY a.tier
ORDER BY a.tier;
-- @first_contract
SELECT min(drafted_on) AS first_contract,
       date_diff('day', DATE '2025-01-06', min(drafted_on)) AS days_to_first_contract
FROM contracts;
-- @alerts
SELECT count(*) AS alerts,
       count(*) FILTER (WHERE NOT false_positive) AS accurate,
       round(100.0 * count(*) FILTER (WHERE NOT false_positive) / count(*), 0) AS accurate_pct,
       round(100.0 * count(*) FILTER (WHERE NOT escalated) / count(*), 0) AS no_escalation_pct,
       round(avg(date_diff('minute', raised_at, resolved_at)) / 60.0, 1) AS mean_hours_to_resolve
FROM alerts;
-- @tickets
SELECT CASE WHEN month < DATE '2025-05-01' THEN '1. до контракта' ELSE '2. с контрактом' END AS period,
       count(*) AS months,
       round(avg(n_tickets), 1) AS tickets_per_month
FROM tickets
GROUP BY period
ORDER BY period;
-- @task1
SELECT a.asset, a.tier, coalesce(c.status, 'нет контракта') AS status
FROM assets a
LEFT JOIN contracts c USING (asset_id)
WHERE a.tier IN ('tier1', 'tier2') AND coalesce(c.status, '') <> 'implemented'
ORDER BY a.tier, a.asset;
-- @task2
SELECT a.asset,
       count(*) AS alerts,
       count(*) FILTER (WHERE x.false_positive) AS false_positives,
       round(avg(date_diff('minute', x.raised_at, x.resolved_at)) / 60.0, 1) AS mean_hours
FROM alerts x
JOIN assets a USING (asset_id)
GROUP BY a.asset
ORDER BY alerts DESC, a.asset;
