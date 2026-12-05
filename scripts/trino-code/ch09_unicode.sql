SELECT codepoint(u&'\00F1') AS code,
       u&'\00F1' = u&'\006E\0303' AS raw_equal,
       normalize(u&'\00F1') = normalize(u&'\006E\0303') AS nfc_equal,
       u&'\2168' = 'IX' AS roman_equal,
       normalize(u&'\2168', NFKC) = 'IX' AS nfkc_equal;
