"""Задача 1: тест на болезнь. Правило Байеса и подсчёт по людям."""
prevalence = 0.01      # болеет 1% людей
sensitivity = 0.90     # P(тест положителен | болен)
false_positive = 0.05  # P(тест положителен | здоров)

# 1) правило Байеса. P(тест +) считаем по правилу условия
p_positive = sensitivity * prevalence + false_positive * (1 - prevalence)
p_sick_given_positive = sensitivity * prevalence / p_positive
print("P(тест +) =", round(p_positive, 4))
print("P(болен | тест +) =", round(p_sick_given_positive, 4))

# 2) то же самое «в людях»: берём 10 000 человек
people = 10_000
sick = round(people * prevalence)
healthy = people - sick
true_pos = round(sick * sensitivity)
false_pos = round(healthy * false_positive)
print("больных:", sick, " из них тест +:", true_pos)
print("здоровых:", healthy, " из них тест +:", false_pos)
print("доля больных среди тест + =", round(true_pos / (true_pos + false_pos), 4))
