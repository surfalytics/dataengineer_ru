SELECT json_array_length(JSON '[1, 2, 3]') AS len,
       json_array_contains(JSON '[1, 2, 3]', 1) AS has_one,
       is_json_scalar(JSON '"abc"') AS is_scalar,
       json_extract_scalar(JSON '{"user": {"id": 42, "device": "mobile"}}', '$.user.device') AS device;
