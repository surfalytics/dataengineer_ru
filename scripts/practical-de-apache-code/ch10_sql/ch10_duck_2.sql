SELECT count(*) AS отзывов, min(len(v)) AS мин_размерность, max(len(v)) AS макс_размерность FROM reviews;
