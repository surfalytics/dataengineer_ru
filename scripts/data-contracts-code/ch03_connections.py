"""Глава 3: число возможных связей в организации и охват уведомления с data contract."""


def pairs(n):
    """Сколько пар людей можно составить из n сотрудников."""
    return n * (n - 1) // 2


for n in (10, 20, 150, 160):
    print(f"{n:>3} человек: {pairs(n):>6} возможных связей")

print()
print("рост с 10 до 20:   +", pairs(20) - pairs(10))
print("рост со 150 до 160: +", pairs(160) - pairs(150))
print("во сколько раз больше:", round((pairs(160) - pairs(150)) / (pairs(20) - pairs(10)), 1))

# Без контракта пишут всем, кто может быть затронут. С контрактом: владелец + consumer из реестра.
people, owner, registered_consumers = 150, 1, 3
print()
print("без контракта сообщение уходит до", people - 1, "человек")
print("с контрактом:", owner + registered_consumers, "человека")
