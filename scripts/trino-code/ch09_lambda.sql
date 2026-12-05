SELECT zip_with(ARRAY[1, 2, 6, 2, 5], ARRAY[3, 4, 2, 5, 7], (x, y) -> x + y) AS sums,
       transform(ARRAY[1, 2, 3], x -> x * x) AS squares,
       filter(ARRAY[5, -1, 3, -2], x -> x > 0) AS positives,
       reduce(ARRAY[1, 2, 3, 4], 0, (s, x) -> s + x, s -> s) AS total,
       any_match(ARRAY[1, 2, 3], x -> x > 2) AS has_big;
