CREATE SCHEMA IF NOT EXISTS memory.ch07;
DROP TABLE IF EXISTS memory.ch07.team;
CREATE TABLE memory.ch07.team AS
SELECT * FROM (VALUES
    ('1-URGENT', 'Команда A'),
    ('2-HIGH', 'Команда A'),
    ('3-MEDIUM', 'Команда B'),
    ('4-NOT SPECIFIED', 'Команда B'),
    ('5-LOW', 'Команда B')
) AS t (priority, team);
