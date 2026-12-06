"""Глава 17: цена Glue job при 10 DPU по умолчанию и при нужных 2 DPU.
Цена за DPU-час условная: проверьте текущую на странице цен AWS.
Допущение: малой job хватает 2 DPU при том же времени работы."""
PRICE_DPU_HOUR = 0.44   # $, условно


def job_cost(dpus, minutes, runs_per_day, days=30):
    return dpus * (minutes / 60) * PRICE_DPU_HOUR * runs_per_day * days


default = job_cost(10, 6, 24)
tuned = job_cost(2, 6, 24)
print(f"10 DPU (по умолчанию): ${default:,.2f} в месяц")
print(f"2 DPU (хватает для малой job): ${tuned:,.2f} в месяц")
print(f"Разница: ${default - tuned:,.2f} ({100 * (default - tuned) / default:.0f}%)")
