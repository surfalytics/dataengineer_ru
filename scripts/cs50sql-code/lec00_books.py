"""Таблица longlist для лекции 0: наши выдуманные данные о книгах (20 строк).
Файл можно запускать и подключать: from lec00_books import connect."""
import duckdb

SETUP = """
CREATE TABLE longlist (
    title      VARCHAR,
    author     VARCHAR,
    translator VARCHAR,
    publisher  VARCHAR,
    format     VARCHAR,
    pages      INTEGER,
    year       INTEGER,
    rating     DOUBLE,
    votes      INTEGER
);

INSERT INTO longlist VALUES
('The Quiet Orchard',          'Mira Halden',     'Jon Weller', 'Northlight Press', 'hardcover', 312, 2019, 3.89,  8120),
('Love Letters from the Tide', 'Teo Marchetti',   'Ana Petrova','Harbor House',     'paperback', 248, 2019, 4.02, 15240),
('Pyre',                       'Ilse Brandt',     'Jon Weller', 'Northlight Press', 'paperback', 176, 2019, 3.41,  2310),
('Salt and Iron',              'Oskar Lindqvist', NULL,         'Ridge Books',      'hardcover', 420, 2019, 3.77,  5400),
('The Salt Road',              'Lena Okafor',     'Ana Petrova','Harbor House',     'hardcover', 289, 2020, 4.14,  9800),
('Their Last Summer',          'Paulo Reyes',     'Sam Cho',    'Ridge Books',      'paperback', 205, 2020, 3.52,  3100),
('Pure',                       'Hana Sato',       'Mei Lin',    'Lantern Press',    'paperback', 134, 2020, 3.20,  1200),
('Glass Houses',               'Dora Vance',      NULL,         'Northlight Press', 'paperback', 356, 2020, 3.95,  7050),
('The Winter Archive',         'Viktor Hale',     'Sam Cho',    'Lantern Press',    'hardcover', 540, 2021, 4.14, 12300),
('I Still Love the Rain',      'Rosa Duarte',     'Jon Weller', 'Harbor House',     'paperback', 221, 2021, 4.31, 21500),
('They Came by Night',         'Yara Nasser',     'Mei Lin',    'Ridge Books',      'hardcover', 334, 2021, 3.68,  4400),
('Paper Moons',                'Ida Kovac',       'Ana Petrova','Northlight Press', 'paperback', 192, 2021, 3.05,   980),
('The Last Cartographer',      'Felix Armand',    'Sam Cho',    'Lantern Press',    'hardcover', 468, 2022, 4.52, 31000),
('Tidewater',                  'Noor Haddad',     'Mei Lin',    'Harbor House',     'paperback', 150, 2022, 3.84,  6200),
('The Garden of Love',         'Eva Lund',        'Jon Weller', 'Ridge Books',      'paperback', 273, 2022, 4.08, 11700),
('Small Fires',                'Kenji Mori',      'Ana Petrova','Northlight Press', 'paperback',  98, 2022, 3.62,  2750),
('The Lantern Keeper',         'Sofia Ricci',     'Sam Cho',    'Lantern Press',    'hardcover', 391, 2023, 4.20, 18900),
('Ashes of Summer',            'Luka Jovanovic',  'Mei Lin',    'Harbor House',     'paperback', 262, 2023, 3.73,  5100),
('Seven Rivers',               'Amara Diallo',    'Jon Weller', 'Ridge Books',      'hardcover', 305, 2023, 3.99,  8800),
('Moonlight Arithmetic',       'Pia Lindgren',    'Ana Petrova','Northlight Press', 'paperback', 215, 2023, 3.58,  3300);
"""


def connect():
    """Новая база в памяти с готовой таблицей longlist."""
    con = duckdb.connect()
    con.execute(SETUP)
    return con


if __name__ == "__main__":
    con = connect()
    print("Строк в таблице:", con.execute("SELECT COUNT(*) FROM longlist").fetchone()[0])
