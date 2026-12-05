SELECT name FROM tpch.tiny.region ORDER BY name;

SELECT name FROM tpch.tiny.region
WHERE name LIKE 'A%'
ORDER BY name DESC;

SELECT nation.name || ' / ' || region.name AS location
FROM tpch.tiny.nation
JOIN tpch.tiny.region ON nation.regionkey = region.regionkey
WHERE region.name = 'AFRICA'
ORDER BY location;

SELECT cast(round(avg(totalprice)) AS integer) AS average_price
FROM tpch.tiny.orders;
