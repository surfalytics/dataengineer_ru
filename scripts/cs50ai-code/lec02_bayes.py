"""Правило Байеса: P(дождь | облака) из P(облака | дождь), на данных лекции."""
p_clouds_given_rain = 0.8   # 80% дождливых дней начинаются с облачного утра
p_rain = 0.1                # 10% дней с дождём днём
p_clouds = 0.4              # 40% дней с облачным утром

p_rain_given_clouds = p_clouds_given_rain * p_rain / p_clouds
print("P(дождь | облака) =", round(p_rain_given_clouds, 3))
print("шанс дождя до облаков:", p_rain, " после облаков:", round(p_rain_given_clouds, 3))
