SELECT ST_Contains(ST_GeometryFromText('POLYGON ((0 0, 0 10, 10 10, 10 0, 0 0))'), ST_Point(5, 5)) AS inside,
       ST_Area(ST_GeometryFromText('POLYGON ((0 0, 0 10, 10 10, 10 0, 0 0))')) AS area,
       round(ST_Distance(to_spherical_geography(ST_Point(-122.33, 47.61)),
                         to_spherical_geography(ST_Point(-122.68, 45.52))) / 1000) AS km_seattle_portland;
