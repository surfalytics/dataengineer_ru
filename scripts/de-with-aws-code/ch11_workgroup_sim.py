# Модель workgroup: лимит на запрос, повторное использование результата, алерты на группу
PRICE_PER_TB = 5.0

class Workgroup:
    def __init__(self, name, per_query_gb=None, alerts=()):
        self.name, self.per_query_gb = name, per_query_gb
        self.alerts = sorted(alerts)          # [(ТБ за день, действие)]
        self.cache, self.scanned_gb, self.state = {}, 0.0, "ENABLED"

    def run(self, sql, scan_gb, minute, reuse_minutes=0):
        if self.state == "DISABLED":
            return "отклонён: workgroup DISABLED"
        if reuse_minutes and sql in self.cache and minute - self.cache[sql] <= reuse_minutes:
            return "результат из кэша, $0.00"
        billed, status = scan_gb, "выполнен"
        if self.per_query_gb and scan_gb > self.per_query_gb:
            billed, status = self.per_query_gb, "отменён по лимиту"
        else:
            self.cache[sql] = minute
        self.scanned_gb += billed
        note = ""
        for tb, action in list(self.alerts):
            if self.scanned_gb >= tb * 1000:
                self.alerts.remove((tb, action))
                note += f" | порог {tb} ТБ: {action}"
                if "DISABLED" in action:
                    self.state = "DISABLED"
        return f"{status}, оплачено {billed:.0f} ГБ = ${billed / 1000 * PRICE_PER_TB:.2f}{note}"

sandbox = Workgroup("sandbox", per_query_gb=100)
print(sandbox.run("SELECT * FROM sales", 60, minute=0))
print(sandbox.run("SELECT * FROM sales", 60, minute=30, reuse_minutes=60))
print(sandbox.run("SELECT * FROM sales JOIN clicks", 250, minute=31))

team = Workgroup("team", alerts=[(3, "SNS: письмо админу"), (5, "Lambda: STATE = DISABLED")])
for i in range(1, 7):
    print(f"запрос {i}:", team.run(f"q{i}", 1100, minute=i))
