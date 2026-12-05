SELECT count(*) AS priorities, sum(orders_count) AS orders_total
FROM memory.ch11.orders_summary;
