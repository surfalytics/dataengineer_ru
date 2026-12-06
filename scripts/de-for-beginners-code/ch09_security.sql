CREATE TABLE customers AS
SELECT * FROM (VALUES
  (1, 'John Doe',    '123-45-6789', 'johndoe@email.com',   '9876-5432-1234-5678'),
  (2, 'Jane Smith',  '234-56-7890', 'janesmith@email.com', '8765-4321-5678-1234'),
  (3, 'Ivan Petrov', '345-67-8901', 'ivan.p@mail.com',     '7654-3210-9876-4321')
) t(customer_id, full_name, ssn, email, card_number);

CREATE VIEW customers_masked AS
SELECT customer_id,
       full_name,
       'XXX-XX-' || right(ssn, 4) AS ssn,
       left(email, 1) || '***@' || split_part(email, '@', 2) AS email,
       '****-' || right(card_number, 4) AS card_number,
       left(sha256(email), 12) AS email_hash
FROM customers;

SELECT * FROM customers_masked ORDER BY customer_id;

SELECT m.customer_id
FROM customers_masked m
JOIN customers c USING (customer_id)
WHERE m.ssn = c.ssn OR m.card_number = c.card_number OR m.email = c.email;

CREATE TABLE users AS
SELECT * FROM (VALUES
  ('anna',  'analytics', DATE '2026-12-02'),
  ('oleg',  'analytics', DATE '2026-06-10'),
  ('maxim', 'marketing', DATE '2026-12-01'),
  ('olga',  'audit',     DATE '2026-11-28'),
  ('vera',  'security',  DATE '2026-12-04')
) t(user_name, role, last_login);

CREATE TABLE role_permissions AS
SELECT * FROM (VALUES
  ('analytics', 'cleaned_sales',      'read'),
  ('analytics', 'cleaned_sales',      'write'),
  ('analytics', 'customer_sensitive', 'read'),
  ('marketing', 'cleaned_sales',      'read'),
  ('audit',     'raw_sales',          'read'),
  ('security',  'customer_sensitive', 'read'),
  ('security',  'customer_sensitive', 'write')
) t(role, resource, action);

CREATE TABLE acl_deny AS
SELECT * FROM (VALUES ('analytics', 'customer_sensitive', 'read')) t(role, resource, action);

CREATE VIEW effective_access AS
SELECT u.user_name, u.role, p.resource, p.action
FROM users u
JOIN role_permissions p USING (role)
WHERE NOT EXISTS (
  SELECT 1 FROM acl_deny d
  WHERE d.role = p.role AND d.resource = p.resource AND d.action = p.action
);

SELECT user_name, resource, string_agg(action, ', ' ORDER BY action) AS actions
FROM effective_access
GROUP BY user_name, resource
ORDER BY user_name, resource;

SELECT DISTINCT user_name
FROM effective_access
WHERE resource = 'customer_sensitive' AND action = 'write';

SELECT user_name, role, last_login
FROM users
WHERE last_login < DATE '2026-12-06' - INTERVAL 90 DAY;

CREATE TABLE access_log AS
SELECT * FROM (VALUES
  ('anna',  'cleaned_sales',      TIMESTAMP '2026-12-05 10:15:00'),
  ('maxim', 'cleaned_sales',      TIMESTAMP '2026-12-05 14:40:00'),
  ('anna',  'customer_sensitive', TIMESTAMP '2026-12-05 03:12:00'),
  ('vera',  'customer_sensitive', TIMESTAMP '2026-12-05 09:05:00')
) t(user_name, resource, accessed_at);

SELECT l.user_name, l.resource, l.accessed_at,
       hour(l.accessed_at) NOT BETWEEN 8 AND 19 AS at_night,
       NOT EXISTS (
         SELECT 1 FROM effective_access e
         WHERE e.user_name = l.user_name AND e.resource = l.resource AND e.action = 'read'
       ) AS no_right
FROM access_log l
WHERE at_night OR no_right;
