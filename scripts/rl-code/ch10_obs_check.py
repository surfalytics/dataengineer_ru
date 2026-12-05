"""Глава 10: «unit-тест для данных» на входе агента и журнал с trajectory_id."""
import numpy as np

# Схема наблюдения CartPole: (имя, минимум, максимум). Границы взяты с запасом.
SCHEMA = [("позиция тележки", -4.8, 4.8), ("скорость тележки", -10.0, 10.0),
          ("угол шеста", -0.42, 0.42), ("скорость шеста", -10.0, 10.0)]
LOG = []


def validate(obs):
    """Возвращает список проблем. Пустой список — наблюдение годится."""
    obs = np.asarray(obs)
    if obs.shape != (4,):
        return [f"форма {obs.shape}, ожидали (4,)"]
    if not np.isfinite(obs).all():
        return ["есть NaN или inf"]
    return [f"{name}: {v:.2f} вне [{lo}, {hi}]" for v, (name, lo, hi) in zip(obs, SCHEMA) if not lo <= v <= hi]


def serve(trajectory_id, step, obs):
    problems = validate(obs)
    LOG.append(f"traj={trajectory_id} step={step} shape={np.shape(obs)} ok={not problems}" + (f" {problems}" if problems else ""))
    return None if problems else 1  # вместо настоящей политики: действие 1


serve("traj-001", 0, [0.01, 0.0, 0.02, 0.0])
serve("traj-001", 1, [0.01, 0.1, 0.02, -0.1])
serve("traj-002", 0, [0.0, 0.0, 0.0])
serve("traj-002", 1, [np.nan, 0.0, 0.0, 0.0])
serve("traj-003", 0, [6.0, 0.0, 0.0, 0.0])
print("\n".join(LOG))
