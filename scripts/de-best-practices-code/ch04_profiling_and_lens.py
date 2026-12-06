"""Глава 4: профилирование поставки и «линза» над неизменяемым raw.

Данные POS-файлов магазинов генерируются прямо в коде.
Нужны duckdb и pandas (см. requirements.txt).
"""
import duckdb

con = duckdb.connect()

# Зона raw: четыре дня продаж. Здесь три проблемы, как в примере авторов:
# 2 марта файл пришёл дважды (сбой FTP), 3 марта нет магазина S4 (отключили питание),
# 4 марта у S4 сумма выросла в 100 раз (залипшая клавиша).
con.execute("""
CREATE TABLE raw_pos (sales_date DATE, store VARCHAR, amount DOUBLE, loaded_at TIMESTAMP)
""")
con.execute("""
INSERT INTO raw_pos VALUES
 ('2024-03-01','S1',1000,'2024-03-02 01:00'), ('2024-03-01','S2', 800,'2024-03-02 01:00'),
 ('2024-03-01','S3', 900,'2024-03-02 01:00'), ('2024-03-01','S4', 700,'2024-03-02 01:00'),
 ('2024-03-02','S1',1050,'2024-03-03 01:00'), ('2024-03-02','S2', 820,'2024-03-03 01:00'),
 ('2024-03-02','S3', 880,'2024-03-03 01:00'), ('2024-03-02','S4', 710,'2024-03-03 01:00'),
 ('2024-03-02','S1',1050,'2024-03-03 04:00'), ('2024-03-02','S2', 820,'2024-03-03 04:00'),
 ('2024-03-02','S3', 880,'2024-03-03 04:00'), ('2024-03-02','S4', 710,'2024-03-03 04:00'),
 ('2024-03-03','S1',1020,'2024-03-04 01:00'), ('2024-03-03','S2', 790,'2024-03-04 01:00'),
 ('2024-03-03','S3', 910,'2024-03-04 01:00'),
 ('2024-03-04','S1',1010,'2024-03-05 01:00'), ('2024-03-04','S2', 805,'2024-03-05 01:00'),
 ('2024-03-04','S3', 895,'2024-03-05 01:00'), ('2024-03-04','S4',70000,'2024-03-05 01:00')
""")

# Проверки профиля. Каждая отвечает на вопрос из книги.
print("1. Дубли (файл пришёл дважды):")
for row in con.execute("""
    SELECT sales_date, store, count(*) AS n FROM raw_pos
    GROUP BY sales_date, store HAVING count(*) > 1 ORDER BY sales_date, store
""").fetchall():
    print("  ", row[0], row[1], "загрузок:", row[2])

print("2. Неполные поставки (ждём 4 магазина):")
for row in con.execute("""
    SELECT sales_date, count(DISTINCT store) AS stores FROM raw_pos
    GROUP BY sales_date HAVING count(DISTINCT store) < 4 ORDER BY sales_date
""").fetchall():
    print("  ", row[0], "магазинов:", row[1])

print("3. Нарушение тренда (сумма больше 10 медиан магазина):")
for row in con.execute("""
    WITH med AS (SELECT store, median(amount) AS m FROM raw_pos GROUP BY store)
    SELECT r.sales_date, r.store, r.amount, med.m FROM raw_pos r JOIN med USING (store)
    WHERE r.amount > 10 * med.m ORDER BY r.sales_date, r.store
""").fetchall():
    print("  ", row[0], row[1], "сумма:", row[2], "медиана:", row[3])

# «Линза»: исправления живут в представлении, raw не меняется.
con.execute("""
CREATE VIEW sales_lens AS
SELECT sales_date, store, amount FROM raw_pos
QUALIFY row_number() OVER (PARTITION BY sales_date, store ORDER BY loaded_at) = 1
   AND amount < 10000
""")
raw_total = con.execute("SELECT sum(amount) FROM raw_pos").fetchone()[0]
lens_total = con.execute("SELECT sum(amount) FROM sales_lens").fetchone()[0]
print("Строк в raw:", con.execute("SELECT count(*) FROM raw_pos").fetchone()[0],
      "| в линзе:", con.execute("SELECT count(*) FROM sales_lens").fetchone()[0])
print("Итог по raw:", raw_total, "| итог по линзе:", lens_total)

# Убрали линзу: исходные данные на месте.
con.execute("DROP VIEW sales_lens")
print("После удаления линзы в raw строк:", con.execute("SELECT count(*) FROM raw_pos").fetchone()[0])


def classify(old, new, limit=0.10):
    """Исправление (correction) или пересчёт (restatement) по порогу контракта."""
    change = abs(new - old) / old
    return "restatement" if change > limit else "correction"


print("Изменение 4%:", classify(1000, 1040))
print("Изменение 25%:", classify(1000, 1250))
