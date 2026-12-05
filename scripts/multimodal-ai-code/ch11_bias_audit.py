"""Аудит смещения: ошибки детектора дефектов по цвету упаковки (данные синтетические)."""
import numpy as np
import pandas as pd

rng = np.random.default_rng(11)
share = {"red": 0.70, "blue": 0.25, "green": 0.05}  # доля цвета в обучающих снимках
miss = {"red": 0.05, "blue": 0.08, "green": 0.30}  # шанс пропустить дефект
false_alarm = {"red": 0.04, "blue": 0.05, "green": 0.15}  # шанс ложной тревоги
n = 4000
color = rng.choice(list(share), n, p=list(share.values()))
defect = rng.random(n) < 0.10
roll = rng.random(n)
pred = np.where(defect, roll > pd.Series(color).map(miss).to_numpy(), roll < pd.Series(color).map(false_alarm).to_numpy())
df = pd.DataFrame({"color": color, "defect": defect, "pred": pred})

rows = []
for c, g in df.groupby("color"):
    rows.append({"color": c, "n": len(g),
                 "FN_rate": (~g.pred & g.defect).sum() / g.defect.sum(),
                 "FP_rate": (g.pred & ~g.defect).sum() / (~g.defect).sum()})
report = pd.DataFrame(rows).round(3)
report["flag"] = np.where(report.FN_rate - report.FN_rate.min() > 0.10, "СМЕЩЕНИЕ", "ok")
print(report.to_string(index=False))
