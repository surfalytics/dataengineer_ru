SELECT 'abc' LIKE 'b' AS like_b,
       regexp_like('abc', 'b') AS regexp_b,
       regexp_extract_all('abbbbcccb', 'b') AS singles,
       regexp_extract_all('abbbbcccb', 'b+') AS runs,
       regexp_extract('order-2024-15', '(\d+)-(\d+)', 2) AS second_group,
       regexp_replace('abc', '(b)(c)', '$2$1') AS swapped;
