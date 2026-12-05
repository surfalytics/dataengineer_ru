CREATE TABLE kyc_docs AS
SELECT * FROM (VALUES
  ('d1', 'Laura Russo',    'id',      'EU', 0.98, [0.9, 0.1, 0.1, 0.0]::FLOAT[4]),
  ('d2', 'Laura Russo',    'tax',     'EU', 0.95, [0.1, 0.9, 0.2, 0.1]::FLOAT[4]),
  ('d3', 'Laura Russo',    'utility', 'EU', 0.91, [0.1, 0.1, 0.9, 0.1]::FLOAT[4]),
  ('d4', 'James Williams', 'tax',     'US', 0.93, [0.2, 0.9, 0.1, 0.1]::FLOAT[4]),
  ('d5', 'James Williams', 'id',      'US', 0.97, [0.9, 0.0, 0.1, 0.1]::FLOAT[4]),
  ('d6', 'Laura Russo',    'bank',    'EU', 0.40, [0.1, 0.2, 0.2, 0.9]::FLOAT[4])
) t(doc_id, person, doc_type, jurisdiction, confidence, embedding);

CREATE TABLE events AS
SELECT * FROM (VALUES
  ('e1', 's-1', TIMESTAMP '2025-10-01 10:01:12', 'document',  NULL::DOUBLE),
  ('e2', 's-1', TIMESTAMP '2025-10-01 10:01:14', 'biometric', 0.62),
  ('e3', 's-1', TIMESTAMP '2025-10-01 10:01:40', 'biometric', 0.88),
  ('e4', 's-1', TIMESTAMP '2025-10-01 10:02:04', 'aml',       0.35),
  ('e2', 's-1', TIMESTAMP '2025-10-01 10:01:14', 'biometric', 0.62)
) t(event_id, session_id, event_time, kind, value);

SELECT count(*) AS docs, count(embedding) AS with_embedding FROM kyc_docs;

SELECT doc_id, doc_type,
       round(array_cosine_similarity(embedding, [0.1, 0.9, 0.2, 0.1]::FLOAT[4]), 3) AS sim
FROM kyc_docs
WHERE person = 'Laura Russo' AND confidence >= 0.5
ORDER BY sim DESC
LIMIT 2;

SELECT session_id,
       arg_max(value, event_time) FILTER (WHERE kind = 'biometric') AS bio_confidence,
       max(value) FILTER (WHERE kind = 'aml') AS aml_score,
       count(DISTINCT event_id) AS events
FROM events
GROUP BY session_id;

WITH ranked AS (
  SELECT * FROM (VALUES ('s1', 8, 0.246), ('s6', 6, 0.186), ('s2', 8, 0.150), ('s3', 9, 0.020)) t(id, words, score)
), cum AS (
  SELECT *, sum(words) OVER (ORDER BY score DESC) AS running_words FROM ranked
)
SELECT id, words, running_words FROM cum WHERE running_words <= 20 ORDER BY score DESC;
