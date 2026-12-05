import duckdb
import yaml

# Контракт на таблицу ставок. Правило volume ловит смысл, а не тип колонки
CONTRACT = yaml.safe_load("""
dataset: auction_bids
owner: team-auto-bid
rules:
  max_bids_per_user_per_auction: 20
  allowed_bid_source: [manual, auto]
""")

con = duckdb.connect()
# До auto-bid: люди ставят вручную, 1-3 ставки на аукцион
con.execute("""
CREATE TABLE bids_manual AS
SELECT a AS auction_id, u AS user_id, 'manual' AS bid_source
FROM range(1, 4) x(a), range(1, 6) y(u), range(1, 4) z(k)
WHERE k <= 1 + (a + u) % 3
""")
# После auto-bid: каждый автоматический счёт снижает цену шаг за шагом (по 60 ставок)
con.execute("""
CREATE TABLE bids_auto AS
SELECT a AS auction_id, u AS user_id, 'auto' AS bid_source
FROM range(1, 4) x(a), range(1, 6) y(u), range(1, 61) z(k)
""")


def check(table):
    rule = CONTRACT["rules"]["max_bids_per_user_per_auction"]
    allowed = ", ".join(f"'{v}'" for v in CONTRACT["rules"]["allowed_bid_source"])
    peak = con.execute(
        f"SELECT max(n) FROM (SELECT count(*) AS n FROM {table} GROUP BY auction_id, user_id)").fetchone()[0]
    bad_source = con.execute(f"SELECT count(*) FROM {table} WHERE bid_source NOT IN ({allowed})").fetchone()[0]
    total = con.execute(f"SELECT count(*) FROM {table}").fetchone()[0]
    problems = []
    if peak > rule:
        problems.append(f"максимум ставок от одного пользователя на аукцион: {peak}, лимит {rule}")
    if bad_source:
        problems.append(f"{bad_source} строк с неизвестным источником ставки")
    return total, problems


for table in ["bids_manual", "bids_auto"]:
    total, problems = check(table)
    print(f"{table}: {total} ставок, {'OK' if not problems else 'НАРУШЕНИЯ'}")
    for p in problems:
        print("  -", p)
