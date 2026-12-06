# Smoke test: странные входы до выпуска. Одна и та же проверка для двух версий модели
import math

def fragile_score(features):          # нормирует на максимум: на нулях и пустом входе падает
    top = max(features)
    return 1 / (1 + math.exp(-sum(f / top for f in features)))

def robust_score(features):           # та же идея, но с защитой
    if not features:
        raise ValueError("пустой вход")
    top = max(abs(f) for f in features) or 1.0
    z = max(-30.0, min(30.0, sum(f / top for f in features)))
    return 1 / (1 + math.exp(-z))

cases = {"все нули": [0.0, 0.0, 0.0], "огромные": [1e308] * 3,
         "крошечные": [1e-308] * 3, "пустой вход": []}

for model in (fragile_score, robust_score):
    print(model.__name__)
    for name, x in cases.items():
        try:
            p = model(x)
            ok = math.isfinite(p) and 0 <= p <= 1
            print(f"  {name:<12} {'ok' if ok else 'ПЛОХОЙ ОТВЕТ'} ({p:.3f})")
        except Exception as e:
            print(f"  {name:<12} падение: {type(e).__name__}: {e}")
