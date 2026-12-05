SHOW SESSION LIKE 'join_reordering%';
SET SESSION join_reordering_strategy = 'ELIMINATE_CROSS_JOINS';
SHOW SESSION LIKE 'join_reordering%';
SHOW SESSION LIKE 'push_%aggregation%';
