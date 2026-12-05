SELECT x, y, x AND y AS x_and_y, x OR y AS x_or_y, NOT x AS not_x
FROM (VALUES
  (TRUE, TRUE), (TRUE, FALSE), (TRUE, NULL),
  (FALSE, TRUE), (FALSE, FALSE), (FALSE, NULL),
  (NULL, TRUE), (NULL, FALSE), (NULL, NULL)
) AS t(x, y);
