SELECT 'Emily' || ' Grace' AS full_name,
       upper('lower') AS up,
       lpad('A', 4, '#') AS padded,
       strpos('trino.io', '.io') AS pos,
       substr('trino.io', 1, 5) AS part,
       replace('555.555.5555', '.', '-') AS phone,
       split('2017,2018,2019', ',') AS years;
