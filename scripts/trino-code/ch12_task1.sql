SHOW STATS FOR (SELECT * FROM tpch.tiny.orders WHERE orderstatus = 'F');
SELECT count(*) AS real_rows FROM tpch.tiny.orders WHERE orderstatus = 'F';
