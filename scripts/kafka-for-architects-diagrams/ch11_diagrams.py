#!/usr/bin/env python3
"""Chapter 11 (Operating Kafka) diagrams. Usage: ch11_diagrams.py [name ...]  (no args = all)"""
from excb import N, E, Z, T, run_all

D = {}

# ---------- Fig 11.1: стек Prometheus + Grafana + Alertmanager ----------
D["ch11-metrics-stack"] = dict(items=[
    T("Метрики Kafka: от broker до алерта", 0, -60, 24, "#1971c2"),
    Z("Kafka cluster", -30, -20, 360, 540),
    N("b1", "Broker 1", 0, 20, "g", 300, 100),
    N("b2", "Broker 2", 0, 190, "g", 300, 100),
    N("b3", "Broker 3", 0, 360, "g", 300, 100),
    N("x1", "JMX exporter\nпереводит JMX\nв формат Prometheus", 480, 20, "y", 300, 100),
    N("x2", "JMX exporter", 480, 190, "y", 300, 100),
    N("x3", "JMX exporter", 480, 360, "y", 300, 100),
    N("prom", "Prometheus\nсам забирает метрики\nи хранит их как time series", 960, 190, "pu", 320, 110),
    N("graf", "Grafana\nдашборды по запросам PromQL", 1460, 20, "p", 320, 100),
    N("alert", "Alertmanager\nправила: метрика выше порога", 1460, 190, "r", 320, 100),
    N("team", "Команда эксплуатации\nemail, Slack, PagerDuty", 1460, 360, "n", 320, 100),
], edges=[E("b1", "x1", "JMX"), E("b2", "x2", "JMX"), E("b3", "x3", "JMX"),
          E("x1", "prom", "scrape"), E("x2", "prom"), E("x3", "prom"),
          E("prom", "graf"), E("prom", "alert", "алерт"), E("alert", "team")])

# ---------- Таблицы 11.1 и 11.2: два компромисса настройки (наша схема) ----------
D["ch11-tuning-tradeoffs"] = dict(items=[
    T("Два компромисса настройки: улучшая одно, мы ухудшаем другое", 0, -60, 24, "#1971c2"),
    N("lat", "Меньше задержка (latency)", 0, 0, "y", 360, 80),
    N("thr", "Больше пропускная способность (throughput)", 760, 0, "g", 420, 80),
    N("lat_s", "linger.ms=0\nмалый batch.size\nбез compression\nfetch.min.bytes малый", 0, 140, "n", 360, 150),
    N("thr_s", "больше партиций\nбольшой batch.size и linger.ms\ncompression включено\nfetch.min.bytes большой", 760, 140, "n", 420, 150),
    N("dur", "Надёжность данных (durability)", 0, 420, "g", 360, 80),
    N("av", "Доступность (availability)", 760, 420, "y", 420, 80),
    N("dur_s", "acks=all\nmin.insync.replicas высокий\nunclean leader election выключен\nручной offset commit", 0, 560, "n", 360, 150),
    N("av_s", "acks=1 или 0\nmin.insync.replicas низкий\nunclean leader election включён\nбыстрое восстановление", 760, 560, "n", 420, 150),
], edges=[E("lat", "thr", "компромисс", dashed=True, head=False),
          E("lat", "lat_s"), E("thr", "thr_s"),
          E("dur", "av", "компромисс", dashed=True, head=False),
          E("dur", "dur_s"), E("av", "av_s")])

# ---------- Fig 11.2: stretched cluster ----------
D["ch11-stretched-cluster"] = dict(items=[
    T("Stretched cluster: три площадки, реплики партиции в каждой", 0, -60, 24, "#1971c2"),
    Z("region-1 (broker.rack=region-1)", 0, 0, 380, 480),
    Z("region-2 (broker.rack=region-2)", 520, 0, 380, 480),
    Z("region-3 (broker.rack=region-3)", 1040, 0, 380, 480),
    N("c1", "KRaft controller", 40, 60, "pu", 300, 80),
    N("b1", "Broker 1\nреплика T1-0", 40, 190, "g", 300, 90),
    N("b1b", "Broker 2", 40, 330, "g", 300, 80),
    N("c2", "KRaft controller", 560, 60, "pu", 300, 80),
    N("b2", "Broker 3\nреплика T1-0", 560, 190, "g", 300, 90),
    N("b2b", "Broker 4", 560, 330, "g", 300, 80),
    N("c3", "KRaft controller", 1080, 60, "pu", 300, 80),
    N("b3", "Broker 5\nреплика T1-0", 1080, 190, "g", 300, 90),
    N("b3b", "Broker 6", 1080, 330, "g", 300, 80),
    T("Кворум KRaft = большинство controller, поэтому нужны три площадки. RTO = 0, RPO = 0.", 0, 520, 20, "#2f9e44"),
], edges=[E("b1", "b2", "репликация", dashed=True), E("b2", "b3", "репликация", dashed=True)])

# ---------- Fig 11.3 + 11.4: active-passive и active-active ----------
D["ch11-dr-modes"] = dict(items=[
    T("Active-passive: клиенты идут в один кластер, второй ждёт", 0, -60, 24, "#1971c2"),
    N("cl1", "Producers и consumers", 300, 0, "p", 280, 80),
    N("act", "Активный кластер\nрегион 1", 0, 190, "g", 280, 100),
    N("pas", "Пассивный кластер\nрегион 2", 600, 190, "y", 280, 100),
    T("RPO > 0 (асинхронная репликация), RTO > 0 (переключение клиентов)", 0, 330, 20, "#e03131"),
    T("Active-active: оба кластера работают, данные копируются в обе стороны", 0, 440, 24, "#1971c2"),
    N("cl2", "Producers и consumers", 300, 500, "p", 280, 80),
    N("a1", "Активный кластер\nрегион 1", 0, 690, "g", 280, 100),
    N("a2", "Активный кластер\nрегион 2", 600, 690, "g", 280, 100),
    T("RTO = 0 при автоматическом переключении, но RPO > 0 и возможны конфликты записи", 0, 830, 20, "#e03131"),
], edges=[E("cl1", "act"), E("cl1", "pas", "после сбоя", dashed=True),
          E("act", "pas", "async"),
          E("cl2", "a1"), E("cl2", "a2"),
          E("a1", "a2", "async в обе стороны")])

if __name__ == "__main__":
    run_all(D)
