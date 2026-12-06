#!/usr/bin/env python3
"""Chapter 10 (Organizing a Kafka project) diagrams. Usage: ch10_diagrams.py [name ...]  (no args = all)"""
from excb import N, E, Z, T, run_all

D = {}

# ---------- главная схема: от бизнеса к кластеру и тестам ----------
D["ch10-requirements-flow"] = dict(items=[
    T("Организация проекта: от бизнес-процесса до проверенного кластера", 0, -60, 24, "#1971c2"),
    N("biz", "1. Бизнес-процесс\nworkshop, event storming,\nuser stories", 0, 0, "p", 280, 110),
    N("cat", "2. Каталог событий\nназвание, producer, consumer,\nвладелец, данные", 360, 0, "y", 280, 110),
    N("func", "3. Функциональные\nтребования\nпорядок, ключ, retention", 720, 0, "pu", 280, 110),
    N("nonf", "4. Нефункциональные\nтребования\nразмер, задержка, нагрузка", 1080, 0, "pu", 280, 110),
    N("git", "5. Кластер в Git\ntopic, схемы, ACL,\nпо одному на окружение", 1440, 0, "g", 280, 110),
    N("test", "6. Тесты\nunit, integration,\nperformance", 1260, 240, "n", 300, 110),
], edges=[E("biz", "cat"), E("cat", "func"), E("func", "nonf"), E("nonf", "git"),
          E("git", "test", "проверяем"), E("test", "nonf", "сверка с цифрами", dashed=True)])

# ---------- пример: кредитная заявка и её события ----------
D["ch10-loan-events"] = dict(items=[
    T("Заявка на кредит: сервисы (синие) и события (жёлтые)", 0, -60, 24, "#1971c2"),
    N("portal", "Customer Portal\nService", 0, 0, "p", 260, 90),
    N("e1", "LoanApplication\nSubmitted", 340, 0, "y", 260, 90),
    N("risk", "Risk Service", 680, 0, "p", 260, 90),
    N("e2", "RiskAssessment\nCompleted", 1020, 0, "y", 260, 90),
    N("comp", "Compliance\nService", 1360, 0, "p", 260, 90),
    N("e3", "ComplianceCheck\nCompleted", 1360, 265, "y", 260, 90),
    N("appr", "Loan Approval\nService", 1020, 265, "p", 260, 90),
    N("ok", "LoanApproved", 680, 190, "g", 260, 90),
    N("no", "LoanRejected", 680, 340, "r", 260, 90),
    N("notif", "Notification\nService", 340, 265, "p", 260, 90),
], edges=[E("portal", "e1"), E("e1", "risk"), E("risk", "e2"), E("e2", "comp"),
          E("comp", "e3"), E("e3", "appr"), E("appr", "ok"), E("appr", "no"),
          E("ok", "notif"), E("no", "notif")])

# ---------- GitOps: push, pull request и вариант с Kubernetes ----------
D["ch10-gitops"] = dict(items=[
    T("GitOps для Kafka: Git хранит желаемое состояние", 0, -60, 24, "#1971c2"),
    N("cons", "Команда consumer\nпредлагает изменение", 0, 0, "p", 280, 100),
    N("pr", "Pull request\nизменение схемы\nили конфига topic", 340, 0, "y", 280, 100),
    N("prod", "Команда producer\nревью и merge\n(владелец данных)", 700, 0, "p", 280, 100),
    N("git", "Git\nжелаемое состояние\nв YAML", 1140, 0, "g", 280, 100),
    N("ci", "CI/CD pipeline\nвалидация, план\nизменений, применение", 1140, 230, "pu", 280, 110),
    N("kafka", "Kafka cluster\nтекущее состояние", 1140, 470, "n", 280, 100),
    Z("Вариант: Kafka в Kubernetes", 1580, 150, 360, 460),
    N("argo", "Argo CD или Flux\nпостоянно сверяют\nGit и кластер", 1620, 230, "pu", 280, 110),
    N("oper", "Kubernetes operator\n(Strimzi, CFK)\nменяет ресурсы Kafka", 1620, 470, "pu", 280, 110),
], edges=[E("cons", "pr"), E("pr", "prod"), E("prod", "git", "merge"),
          E("git", "ci", "webhook"), E("ci", "kafka", "применить разницу"),
          E("git", "argo", "pull"), E("argo", "oper"), E("oper", "kafka")])

# ---------- способы тестировать код, который работает с Kafka ----------
D["ch10-test-options"] = dict(items=[
    T("Четыре способа проверить приложение с Kafka", 0, -60, 24, "#1971c2"),
    N("u", "Unit-тест", 0, 0, "p", 340, 70),
    N("emb", "Integration:\nEmbeddedKafka", 400, 0, "g", 340, 70),
    N("tc", "Integration:\nTestcontainers", 800, 0, "g", 340, 70),
    N("ded", "Integration:\nвыделенный кластер", 1200, 0, "r", 340, 70),
    N("u1", "Mock вместо producer\nи consumer, сети нет.\nKafka Streams: TopologyTestDriver", 0, 150, "n", 340, 120),
    N("e1", "broker в памяти процесса\n(spring-kafka), живёт\nтолько во время теста", 400, 150, "n", 340, 120),
    N("t1", "Настоящий Kafka\nв контейнере Docker\nна время теста", 800, 150, "n", 340, 120),
    N("d1", "Общий кластер:\nbroker, controller,\nSchema Registry", 1200, 150, "n", 340, 120),
    N("u2", "Быстро и изолированно.\nНе видит сериализацию\nи настройки topic", 0, 350, "n", 340, 120),
    N("e2", "Чистое состояние,\nкод не меняется.\nТолько Spring", 400, 350, "n", 340, 120),
    N("t2", "Реальные TLS, ACL, схемы,\nтранзакции. Нужен Docker,\nтесты медленнее", 800, 350, "n", 340, 120),
    N("d2", "Конфликты имён и offset,\nгрязное состояние,\nнестабильное время", 1200, 350, "n", 340, 120),
], edges=[E("u", "u1"), E("emb", "e1"), E("tc", "t1"), E("ded", "d1"),
          E("u1", "u2"), E("e1", "e2"), E("t1", "t2"), E("d1", "d2")])

if __name__ == "__main__":
    run_all(D)
