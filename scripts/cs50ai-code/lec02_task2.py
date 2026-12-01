"""Задача 2: сеть из трёх узлов для конвейера данных. Вывод перебором."""
# Сбой источника -> Падение задачи -> Опоздание отчёта
p_outage = {True: 0.1, False: 0.9}
p_fail = {True: {True: 0.7, False: 0.3},      # P(задача упала | сбой источника)
          False: {True: 0.05, False: 0.95}}   # P(задача упала | нет сбоя)
p_late = {True: {True: 0.9, False: 0.1},      # P(отчёт опоздал | задача упала)
          False: {True: 0.1, False: 0.9}}     # P(отчёт опоздал | задача не упала)


def joint(outage, fail, late):
    return p_outage[outage] * p_fail[outage][fail] * p_late[fail][late]


def prob_outage(fail=None, late=None):
    """P(сбой источника | свидетельства). None значит «не наблюдали»."""
    yes = no = 0.0
    for outage in (True, False):
        for f in (True, False):
            for l in (True, False):
                if (fail is not None and f != fail) or (late is not None and l != late):
                    continue
                if outage:
                    yes += joint(outage, f, l)
                else:
                    no += joint(outage, f, l)
    return yes / (yes + no)


print("P(сбой) без свидетельств =", round(prob_outage(), 3))
print("P(сбой | отчёт опоздал) =", round(prob_outage(late=True), 3))
print("P(сбой | задача упала) =", round(prob_outage(fail=True), 3))
print("P(сбой | задача упала, отчёт опоздал) =", round(prob_outage(fail=True, late=True), 3))
