SELECT nation || ' / ' || region AS location
FROM memory.ch03.nation_region
WHERE nation LIKE 'I%'
ORDER BY location;
