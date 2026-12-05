SELECT count(DISTINCT custkey) AS exact_customers,
       approx_distinct(custkey) AS approx_customers
FROM tpch.tiny.orders;
