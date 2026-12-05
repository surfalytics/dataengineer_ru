"""Адаптивное управление ASR: режим модели по нагрузке за последние секунды."""


def asr_mode(load_history, step_s=0.1):
    """Режим ASR по нагрузке: критический, высокий или нормальный (как в книге)."""
    def sustained(thr, sec):
        n = int(sec / step_s)
        return len(load_history) >= n and all(x > thr for x in load_history[-n:])
    if sustained(0.95, 2.0):
        return "fast + batch нерегулярных"
    if sustained(0.85, 0.5):
        return "fast, без batch"
    return "accurate"


trace = [0.30] * 10 + [0.90] * 10 + [0.97] * 30 + [0.70] * 20      # шаг 100 мс
print("--- ASR: смена режима ---")
prev, hist = None, []
for i, load in enumerate(trace):
    hist.append(load)
    mode = asr_mode(hist)
    if mode != prev:
        print(f"t={i * 0.1:>4.1f} с, нагрузка {load:.2f}: {mode}")
        prev = mode
