"""Глава 9: ворота готовности между слоями.
1) end-of-window marker: batch ждёт маркер окна. 2) modal contract validator: inference не
стартует без нужных modalities. 3) token budget по классу запроса."""
import tempfile
from pathlib import Path

# 1. Маркеры окон
with tempfile.TemporaryDirectory() as d:
    root = Path(d)
    for w in ("w0900", "w0905", "w0910"):
        (root / w).mkdir()
        (root / w / "part-0.parquet").write_text("data")
    (root / "w0900" / "_END_OF_WINDOW").write_text("")   # маркер есть только у первого окна
    (root / "w0905" / "_END_OF_WINDOW").write_text("")
    ready = [p.name for p in sorted(root.iterdir()) if (p / "_END_OF_WINDOW").exists()]
    waiting = [p.name for p in sorted(root.iterdir()) if not (p / "_END_OF_WINDOW").exists()]
print("Окна, которые batch может читать:", ready)
print("Окна, которые ещё пишутся:      ", waiting)

# 2. Modal contract validator
REQUIRED = {"ct_scan_embedding", "lab_embedding"}

def gate(request_id, available):
    missing = sorted(REQUIRED - set(available))
    if missing:
        return f"{request_id}: отказ, нет данных {missing}"
    return f"{request_id}: передаём в inference engine"

print(gate("q1", ["ct_scan_embedding", "lab_embedding", "notes"]))
print(gate("q2", ["ct_scan_embedding"]))

# 3. Token budget по классу запроса
BUDGET = {"icu_alert": 16, "regulatory": 128, "clinician": 256}
for cls, wanted in [("icu_alert", 60), ("regulatory", 200), ("clinician", 120)]:
    print(f"{cls:10s} просили {wanted:3d} токенов, лимит {BUDGET[cls]:3d}, будет {min(wanted, BUDGET[cls]):3d}")
