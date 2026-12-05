#!/usr/bin/env python3
"""Data Engineering for Multimodal AI: book map (overview page).
Usage: python3 scripts/multimodal-ai-diagrams/ch00_diagrams.py [name ...]  (no args = all)"""
from excb import N, E, Z, T, run_all

D = {}

# Our own diagram: the book has no parts, we group the 12 chapters in four blocks.
D["ch00-book-map"] = dict(items=[
    Z("Основа: что строим", -20, -60, 320, 640),
    Z("Путь данных", 360, -60, 320, 640),
    Z("Production", 740, -60, 320, 640),
    N("c1", "1. Ландшафт данных\nдля мультимодального AI", 0, 20, "p", 280),
    N("c2", "2. Архитектуры данных:\nvector DB, lakehouse, mesh", 0, 160, "p", 280),
    N("c3", "3. Платформы\nи паттерны", 0, 300, "p", 280),
    N("c4", "4. Приём и\nпреобразование данных", 380, 20, "y", 280),
    N("c5", "5. Feature engineering\nи feature store", 380, 160, "y", 280),
    N("c6", "6. Хранение\nи поиск данных", 380, 300, "y", 280),
    N("c7", "7. Потоковая обработка\nи адаптивные системы", 380, 440, "y", 280),
    N("c8", "8. MLOps для мультимодальных\nприложений", 760, 20, "g", 280),
    N("c9", "9. Масштабирование\npipeline в облаке", 760, 160, "g", 280),
    N("c10", "10. Развёртывание\nи serving моделей", 760, 300, "g", 280),
    N("c11", "11. Управление,\nбезопасность, responsible AI", 760, 440, "g", 280),
    N("c12", "12. Сборка сквозной системы: все части вместе на примере StreamKit", 0, 660, "pu", 1040, 90),
], edges=[E("c1", "c2"), E("c2", "c3"), E("c4", "c5"), E("c5", "c6"), E("c6", "c7"),
          E("c8", "c9"), E("c9", "c10"), E("c10", "c11"),
          E("c3", "c12"), E("c7", "c12"), E("c11", "c12")])

if __name__ == "__main__":
    run_all(D)
