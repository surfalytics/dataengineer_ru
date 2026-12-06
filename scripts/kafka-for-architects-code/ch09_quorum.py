"""Глава 9: правило 2N+1 для кворума контроллеров. Без Kafka, только арифметика.
Запуск: python3 -I scripts/kafka-for-architects-code/ch09_quorum.py"""

def majority(voters: int) -> int:
    return voters // 2 + 1

print("voters  большинство  переживает отказов")
for voters in (1, 2, 3, 4, 5, 7):
    need = majority(voters)
    print(f"{voters:6}  {need:11}  {voters - need}")

def survives_dc_outage(controllers_per_dc: list[int]) -> bool:
    """Выжил ли кворум, если любой один дата-центр целиком недоступен."""
    total = sum(controllers_per_dc)
    return all(total - lost >= majority(total) for lost in controllers_per_dc)

print()
for layout in ([2, 2], [1, 1, 1], [2, 2, 1], [3, 2]):
    print(f"контроллеры по ЦОД {layout}: кворум переживает потерю любого ЦОД = {survives_dc_outage(layout)}")
