SELECT username, permission
FROM memory.ch09.permissions
CROSS JOIN UNNEST(roles) AS t1(role_set)
CROSS JOIN UNNEST(role_set) AS t2(permission)
WHERE permission = 'Audit_Read';
