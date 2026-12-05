SELECT orderpriority,
       orders_count,
       CAST(round(100.0 * total_price / sum(total_price) OVER (), 1) AS double) AS share_pct
FROM memory.ch11.orders_summary
ORDER BY share_pct DESC, orderpriority;
