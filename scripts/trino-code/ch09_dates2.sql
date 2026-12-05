SELECT from_iso8601_timestamp('2019-03-17T21:05:19-05:00') AS with_offset,
       from_iso8601_timestamp('2019-W10') AS week_10,
       from_iso8601_date('2019-03-17') AS day_only,
       to_unixtime(TIMESTAMP '2019-03-17 21:05:19 UTC') AS unix_time;
