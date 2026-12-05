"""Глава 7: мониторы drift и ворота безопасного переобучения. Запуск: python3 -I ch07_drift_monitor.py"""
import numpy as np

rng = np.random.default_rng(11)

# 1. Input drift: влажность почвы (VWC). Датчик начал врать после обновления прошивки.
base = rng.normal(0.42, 0.08, 2000)
week1 = rng.normal(0.43, 0.08, 500)
week2 = rng.normal(0.71, 0.08, 500)


def ks(a, b):  # самая большая разница между двумя эмпирическими распределениями
    grid = np.sort(np.concatenate([a, b]))
    return float(np.max(np.abs(np.searchsorted(np.sort(a), grid, side="right") / len(a)
                               - np.searchsorted(np.sort(b), grid, side="right") / len(b))))


for name, cur in (("неделя 1", week1), ("неделя 2", week2)):
    z = (cur.mean() - base.mean()) / base.std()
    alarm = abs(z) > 2 or ks(base, cur) > 0.2
    print(f"input drift, {name}: среднее {cur.mean():.2f}, z={z:+.1f}, KS={ks(base, cur):.2f} -> {'ТРЕВОГА' if alarm else 'ок'}")

# 2. Cross-modal drift: NDVI должен расти вместе с влажностью. Связь слабеет.
vwc = rng.uniform(0.2, 0.8, 600)
signal = (vwc - vwc.mean()) / vwc.std()
for i, noise_w in enumerate((0.7, 0.9, 1.7), 1):
    ndvi = signal[(i-1)*200:i*200] + rng.normal(0, noise_w, 200)
    r = np.corrcoef(vwc[(i-1)*200:i*200], ndvi)[0, 1]
    print(f"cross-modal, интервал {i}: r={r:.2f} -> {'ТРЕВОГА' if r < 0.6 else 'ок'}")

# 3. Latency-induced drift: доля записей с align_gap больше 500 мс
for name, scale in (("до прошивки", 90), ("после прошивки", 260)):
    gaps = rng.exponential(scale, 5000)
    tail = float((gaps > 500).mean())
    print(f"align_gap, {name}: хвост >500 мс = {tail:.1%} -> {'ТРЕВОГА' if tail > 0.10 else 'ок'}")

# 4. Semantic drift: доля решений, которые оператор отменил (30 дней)
overrides = {"Farm_007": 0.010, "Farm_012": 0.012, "Farm_024": 0.032, "Farm_041": 0.028}
print("override rate:", ", ".join(f"{k} {v:.1%}" + (" ТРЕВОГА" if v > 0.025 else "") for k, v in overrides.items()))


# 5. Ворота переобучения: шум или сигнал, потом shadow, потом promote или rollback
def retrain_gate(alarms_in_row, shadow_f1, prod_f1, min_alarms=3):
    if alarms_in_row < min_alarms:
        return "шум: пишем в лог, ничего не делаем"
    if shadow_f1 > prod_f1:
        return "сигнал: shadow лучше production, promote"
    return "сигнал: shadow не лучше, rollback и причина в лог"


for args in ((1, 0.0, 0.81), (4, 0.84, 0.81), (4, 0.79, 0.81)):
    print(f"ворота{args}: {retrain_gate(*args)}")
