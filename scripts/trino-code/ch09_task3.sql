SELECT coalesce(element_at(split_to_map(query_string, '&', '='), 'device'), 'unknown') AS device,
       count(*) AS clicks
FROM memory.ch09.clicks
GROUP BY 1
ORDER BY 1;
