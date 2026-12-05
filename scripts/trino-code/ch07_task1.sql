SELECT t.team, count(*) AS orders, CAST(round(sum(o.totalprice)) AS bigint) AS revenue
FROM tpch.tiny.orders AS o
JOIN memory.ch07.team AS t ON o.orderpriority = t.priority
GROUP BY t.team
ORDER BY t.team;
