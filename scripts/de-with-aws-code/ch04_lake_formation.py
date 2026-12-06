import duckdb

con = duckdb.connect()
con.execute("""
create table csvtoparquet as
select * from (values ('Anna', 34, 7), ('Boris', 41, 3), ('Chen', 29, 11)) t(name, age, favorite_num)
""")
COLUMNS = ["name", "age", "favorite_num"]

iam_tables = {"datalake-user": {"csvtoparquet"}}  # что разрешает IAM-политика
passthrough = {"csvtoparquet": True}              # IAMAllowedPrincipals есть у таблицы
lf_grants = {}                                    # (user, table) -> столбцы, которые скрыты


def athena_select_star(user, table):
    if table not in iam_tables.get(user, set()):
        return "AccessDenied: нет прав в IAM"
    cols = COLUMNS
    if not passthrough[table]:  # слой Lake Formation включён
        if (user, table) not in lf_grants:
            return "AccessDenied: нет прав в Lake Formation"
        cols = [c for c in COLUMNS if c not in lf_grants[(user, table)]]
    return cols, con.sql(f"select {', '.join(cols)} from {table}").fetchall()


print("1. по умолчанию (pass-through):", athena_select_star("datalake-user", "csvtoparquet"))
passthrough["csvtoparquet"] = False  # Revoke для IAMAllowedPrincipals
print("2. после Revoke:", athena_select_star("datalake-user", "csvtoparquet"))
lf_grants[("datalake-user", "csvtoparquet")] = {"favorite_num"}  # Grant SELECT, Exclude columns
print("3. после Grant:", athena_select_star("datalake-user", "csvtoparquet"))
print("4. чужой пользователь:", athena_select_star("other-user", "csvtoparquet"))
