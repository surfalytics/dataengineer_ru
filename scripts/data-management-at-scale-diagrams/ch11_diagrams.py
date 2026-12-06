#!/usr/bin/env python3
"""Chapter 11 (Turning Data into Value) diagrams. Usage: ch11_diagrams.py [name ...]  (no args = all)"""
from excb import N, E, Z, T, run_all

D = {}

# ---------- Figures 11-1..11-3: two consumption paths ----------
D["ch11-consumption-paths"] = dict(items=[
    N("dp", "Data product\nдомена-поставщика", 0, 120, "g", 280, 100),
    N("q", "Хватает ли прямого\nчтения?", 400, 120, "y", 280, 100),
    N("direct", "Прямое чтение:\nданные читаются на лету,\nновых данных нет", 920, 0, "p", 340, 110),
    N("dds", "Domain data store:\nкопии и интегрированные\nданные под задачу", 920, 240, "pu", 340, 110),
    N("new", "Новый data product\nдля других доменов", 1560, 240, "g", 300, 100),
    N("use", "Отчёты, модели,\nрешения", 1560, 0, "q", 300, 100),
], edges=[E("dp", "q"),
          E("q", "direct", "да"), E("q", "dds", "нет"),
          E("direct", "use"), E("dds", "new", "только через\nновый data product"),
          E("dds", "use", dashed=True)])

# ---------- Figure 11-4: DDS and data products, separate or together ----------
D["ch11-dds-blueprints"] = dict(items=[
    T("Домен A: два blueprint", 0, 0, 22, "#1e1e1e"),
    N("a1", "Blueprint 1:\nDDS, только потребление", 0, 60, "pu", 340, 100),
    N("a2", "Blueprint 2:\ncоздание data product", 460, 60, "g", 340, 100),
    T("Плюс: использование отделено от раздачи", 0, 190, 18, "#2f9e44"),
    T("Домен B: один общий blueprint", 0, 300, 22, "#1e1e1e"),
    N("b1", "Один blueprint:\nDDS и создание data product,\nобщие ETL и вычисления", 0, 360, "y", 800, 110),
    T("Минус: копии и новые данные легко спутать, нужна метамодель", 0, 500, 18, "#e03131"),
], edges=[])

# ---------- Self-service vs managed ----------
D["ch11-self-service-managed"] = dict(items=[
    N("ss", "Self-service среда:\nworkspace, временные данные,\nэксперименты, ad hoc", 0, 0, "y", 400, 120),
    N("mg", "Управляемая среда:\nстабильные, автоматизированные\nданные и pipeline", 640, 0, "g", 400, 120),
    N("hand", "Передача инженерам данных:\nпроверенный результат\nстановится pipeline (модель и ETL)", 0, 240, "p", 400, 120),
    N("ok", "Управляемые данные можно\nвыгружать в self-service", 640, 240, "pu", 400, 120),
    T("Обратно данные self-service в управляемую среду напрямую нельзя", 0, 420, 18, "#e03131"),
], edges=[E("ss", "hand", "гипотеза\nподтверждена"), E("hand", "mg", "production"),
          E("mg", "ok", dashed=True), E("ok", "ss", dashed=True)])

# ---------- Figure 11-5: MLOps life cycle ----------
D["ch11-mlops-lifecycle"] = dict(items=[
    N("p1", "1. Запуск проекта", 0, 0, "p", 240, 80),
    N("p2", "2. Эксперименты\nи tracking", 320, 0, "y", 240, 80),
    N("p3", "3. Data engineering", 640, 0, "g", 240, 80),
    N("p4", "4. Operationalization", 960, 0, "pu", 240, 80),
    N("d1", "Цели, критерии успеха,\nрепозиторий по шаблону,\nисточники данных", 0, 160, "q", 260, 110),
    N("d2", "Параметры, метрики, модели\nвоспроизводимость;\nAPI, batches или stream", 320, 160, "q", 260, 110),
    N("d3", "Pipeline переобучения,\ndata drift, feature store,\nотчёт о проблемах данных", 640, 160, "q", 260, 110),
    N("d4", "ML-pipeline: тесты, A/B,\nONNX, каталог моделей,\nstateless runtime", 960, 160, "q", 260, 110),
    N("mon", "Мониторинг и переобучение на свежих данных", 320, 340, "r", 640, 70),
], edges=[E("p1", "p2"), E("p2", "p3"), E("p3", "p4"),
          E("p1", "d1", dashed=True), E("p2", "d2", dashed=True),
          E("p3", "d3", dashed=True), E("p4", "d4", dashed=True),
          E("d4", "mon")])

if __name__ == "__main__":
    run_all(D)
