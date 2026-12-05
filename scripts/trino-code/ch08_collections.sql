SELECT
  ARRAY['apples', 'oranges', 'pears'] AS fruits,
  MAP(ARRAY['a', 'b', 'c'], ARRAY[1, 2, 3]) AS m,
  ROW(1, 2, 3) AS r;
