#!/usr/bin/env python3
"""Chapter 2 (Kafka cluster data architecture) diagrams. Usage: ch02_diagrams.py [name ...]  (no args = all)"""
from excb import N, E, Z, T, run_all

D = {}

# ---------- Fig 2.1 + 2.2 + 2.3: producer, topic, consumer ----------
D["ch02-cluster-overview"] = dict(items=[
    T("Customer 360: данные идут через кластер Kafka", 0, -60, 24, "#1971c2"),
    Z("Кластер Kafka (несколько broker)", 460, -20, 400, 380),
    N("ps", "ProfileService\n(producer)", 0, 40, "p", 280, 100),
    N("ts", "TransactionService\n(producer)", 0, 200, "p", 280, 100),
    N("t1", "topic Profiles\nпартиции 0, 1, 2", 520, 40, "pu", 280, 100),
    N("t2", "topic Transactions\nпартиции 0, 1, 2", 520, 200, "pu", 280, 100),
    N("c360", "Customer360Service\n(consumer)", 1100, 120, "g", 280, 100),
    N("api", "Клиенты\nчерез API", 1100, 300, "n", 280, 90),
    N("msg", "Сообщение = ключ + значение +\nзаголовки + timestamp", 520, 440, "y", 280, 100),
], edges=[E("ps", "t1", "P: пишет"), E("ts", "t2", "P: пишет"),
          E("t1", "c360", "C: читает"), E("t2", "c360", "C: читает"),
          E("c360", "api")])

# ---------- Fig 2.4, 2.5, 2.7, 2.8: ключ, партиция, экземпляр consumer ----------
D["ch02-key-ordering"] = dict(items=[
    T("Один ключ — одна партиция — один экземпляр consumer", 0, -60, 24, "#1971c2"),
    N("prod", "AccountService\n(producer)\nключ = имя клиента", 0, 120, "p", 280, 120),
    N("p0", "Партиция 0 (offset 0, 1, 2)\nJane 2400 → Alice 1132 → Jane 2348", 480, 0, "pu", 420, 110),
    N("p1", "Партиция 1 (offset 0, 1, 2)\nBen 9678 → Ben 9301 → John 1381", 480, 250, "pu", 420, 110),
    N("i1", "Экземпляр 1\nсервиса-consumer", 1100, 0, "g", 280, 110),
    N("i2", "Экземпляр 2\nсервиса-consumer", 1100, 250, "g", 280, 110),
    T("Порядок гарантирован только внутри партиции, общего порядка в topic нет", 0, 420, 20, "#e03131"),
], edges=[E("prod", "p0", "Jane, Alice"), E("prod", "p1", "Ben, John"),
          E("p0", "i1"), E("p1", "i2")])

# ---------- Fig 2.9 + 2.10: репликация ----------
D["ch02-replication"] = dict(items=[
    T("Topic Profiles, replication factor = 3 (по одной копии на broker)", 0, -60, 24, "#1971c2"),
    N("prod", "Producer\nпишет только\nв leader", 0, 190, "p", 260, 120),
    N("l0", "Партиция 0\nleader на broker 1", 460, 0, "g", 300, 100),
    N("f01", "Партиция 0\nfollower на broker 2", 960, -60, "n", 300, 90),
    N("f02", "Партиция 0\nfollower на broker 3", 960, 60, "n", 300, 90),
    N("l1", "Партиция 1\nleader на broker 2", 460, 380, "g", 300, 100),
    N("f11", "Партиция 1\nfollower на broker 1", 960, 320, "n", 300, 90),
    N("f12", "Партиция 1\nfollower на broker 3", 960, 440, "n", 300, 90),
    T("Followers сами забирают новые данные у leader (асинхронно)", 460, 540, 20, "#495057"),
], edges=[E("prod", "l0"), E("prod", "l1"),
          E("l0", "f01", "копия", dashed=True), E("l0", "f02", "копия", dashed=True),
          E("l1", "f11", "копия", dashed=True), E("l1", "f12", "копия", dashed=True)])

# ---------- Fig 2.16: log compaction ----------
_before = [("ACC-1234", "2400"), ("ACC-9012", "1132"), ("ACC-1234", "2348"), ("ACC-8345", "11234"),
           ("ACC-1447", "2200"), ("ACC-7654", "2566"), ("ACC-9012", "1130"), ("ACC-1234", "2312"),
           ("ACC-1447", "null")]
_kept = {3, 5, 6, 7}
_items = [T("Log compaction: остаётся последнее значение каждого ключа, offset не меняются", 0, -60, 24, "#1971c2"),
          T("До:", 0, 20, 22, "#495057"), T("После:", 0, 260, 22, "#495057")]
_edges = []
for i, (k, v) in enumerate(_before):
    color = "r" if v == "null" else ("g" if i in _kept else "n")
    txt = f"offset {i}\n{k}\n{v}" + ("\ntombstone" if v == "null" else "")
    _items.append(N(f"b{i}", txt, 140 + i * 190, 0, color, 170, 130))
for i in sorted(_kept):
    k, v = _before[i]
    _items.append(N(f"a{i}", f"offset {i}\n{k}\n{v}", 140 + i * 190, 240, "g", 170, 110))
    _edges.append(E(f"b{i}", f"a{i}"))
_items.append(T("Tombstone (значение null) тоже уходит, но только после delete.retention.ms", 140, 400, 20, "#e03131"))
D["ch02-compaction"] = dict(items=_items, edges=_edges)

if __name__ == "__main__":
    run_all(D)
