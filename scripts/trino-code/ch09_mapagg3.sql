SELECT transform_values(multimap_agg(regionkey, name), (k, v) -> array_sort(v)) AS by_region
FROM tpch.tiny.nation
WHERE regionkey < 2;
