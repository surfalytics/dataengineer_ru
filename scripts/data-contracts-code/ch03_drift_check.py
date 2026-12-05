"""Глава 3: проверка дрейфа данных по порогам из контракта (DuckDB + YAML)."""
import duckdb
import yaml

CONTRACT = yaml.safe_load("""
dataset: monthly_user_metrics
owner: team-app
drift:
  eu_share:   {max_step: 0.10, max_from_baseline: 0.15}
  median_age: {max_step: 1.0,  max_from_baseline: 2.0}
  avg_basket: {max_step: 5.0,  max_from_baseline: 10.0}
""")

con = duckdb.connect()
# 12 месяцев. eu_share: резкий скачок после 6-го месяца (как GDPR).
# median_age: медленный рост (как у аудитории Roblox). avg_basket: стабилен.
con.execute("""
CREATE TABLE monthly_user_metrics AS
SELECT m AS month,
       CASE WHEN m <= 6 THEN 0.30 ELSE 0.02 END AS eu_share,
       round(10.0 + 0.4 * m, 1) AS median_age,
       52.0 + (m % 3) AS avg_basket
FROM generate_series(1, 12) t(m)
""")
rows = con.execute("SELECT * FROM monthly_user_metrics ORDER BY month").fetchall()
names = [d[0] for d in con.description]

print(f"контракт {CONTRACT['dataset']} (владелец {CONTRACT['owner']})")
for i, metric in enumerate(names[1:], start=1):
    rule = CONTRACT["drift"][metric]
    base = rows[0][i]
    alerts = []
    for prev, cur in zip(rows, rows[1:]):
        step = abs(cur[i] - prev[i])
        if step > rule["max_step"]:
            alerts.append(f"месяц {cur[0]}: скачок {prev[i]} -> {cur[i]} (порог {rule['max_step']})")
            break
    for cur in rows:
        if abs(cur[i] - base) > rule["max_from_baseline"]:
            alerts.append(f"месяц {cur[0]}: ушло от базы {base} на {round(abs(cur[i] - base), 1)} "
                          f"(порог {rule['max_from_baseline']})")
            break
    print(f"{metric}: {'OK' if not alerts else 'ДРЕЙФ'}")
    for a in alerts:
        print("  -", a)
