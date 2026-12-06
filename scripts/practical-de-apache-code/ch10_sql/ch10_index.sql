-- Postgres, база ch10
SET client_min_messages = warning;
CREATE INDEX toy_hnsw ON toy USING hnsw (v vector_cosine_ops);
SELECT indexdef FROM pg_indexes WHERE indexname = 'toy_hnsw';
