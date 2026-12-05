CREATE SCHEMA IF NOT EXISTS memory.ch13;
DROP TABLE IF EXISTS memory.ch13.deployments;
CREATE TABLE memory.ch13.deployments AS
SELECT * FROM (VALUES
  ('Facebook',           1000,  30000, 10000, 300),
  ('LinkedIn',           1000, 200000,   500, NULL),
  ('Lyft',               1500, 100000,   400,   20),
  ('Netflix',            NULL,   NULL,   300,  100),
  ('FINRA',               200,   NULL,   120,    4),
  ('Arm Treasure Data',  3500, 600000,  NULL, NULL),
  ('Twitter',            NULL,  20000,  2000, NULL)
) AS t (company, users, queries_per_day, nodes, data_pb);
