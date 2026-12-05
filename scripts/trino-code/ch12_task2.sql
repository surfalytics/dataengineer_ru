SET SESSION join_reordering_strategy = 'NONE';
SET SESSION join_distribution_type = 'PARTITIONED';
EXPLAIN SELECT count(*)
FROM memory.ch12.orders_copy AS o JOIN memory.ch12.customer_copy AS c ON c.custkey = o.custkey;
EXPLAIN SELECT count(*)
FROM memory.ch12.customer_copy AS c JOIN memory.ch12.orders_copy AS o ON c.custkey = o.custkey;
