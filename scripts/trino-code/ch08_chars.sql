CREATE SCHEMA IF NOT EXISTS memory.ch08;
SELECT length(cast('hello world' AS char(100))) AS char_len;
SELECT cast('hello world' AS char(15)) || '~' AS padded;
SELECT cast('hello world' AS char(5)) AS cut;
SELECT length(cast('hello world' AS varchar(15))) AS varchar_len;
SELECT cast('hello world' AS char(15)) = cast('hello world' AS char(14)) AS char_eq;
DROP TABLE IF EXISTS memory.ch08.varchars;
CREATE TABLE memory.ch08.varchars (col varchar(5));
INSERT INTO memory.ch08.varchars VALUES ('1234');
