CREATE SCHEMA IF NOT EXISTS memory.ch09;
DROP TABLE IF EXISTS memory.ch09.permissions;
CREATE TABLE memory.ch09.permissions AS
SELECT * FROM (VALUES
  ('matt',   ARRAY[ARRAY['WebService_ReadWrite', 'Storage_ReadWrite'], ARRAY['Billing_Read']]),
  ('martin', ARRAY[ARRAY['WebService_ReadWrite', 'Storage_ReadWrite'], ARRAY['Billing_ReadWrite', 'Audit_Read']])
) AS t(username, roles);

SELECT username, t.role_set
FROM memory.ch09.permissions
CROSS JOIN UNNEST(roles) AS t(role_set)
ORDER BY username;
