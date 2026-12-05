# Код конспекта

## Статус примеров

| Глава | Пример | Файл | Статус |
|---|---|---|---|
| 1 | Модель Рескорлы — Вагнера: шаг обновления и блокировка | ch01_rescorla_wagner.py | ok |
| 1 | Цикл «агент — среда» на CartPole, случайная политика и правило | ch01_agent_loop.py | ok |
| 1 | Две рекламы: A/B-тест против epsilon-greedy | ch01_bandit.py | ok |
| 1 | Решения заданий практики | ch01_practice.py | ok |
| 2 | Бандит: ε-greedy, softmax с остыванием, UCB | ch02_bandit.py | ok |
| 2 | Склад: матрицы переходов и три политики | ch02_inventory.py | ok |
| 2 | Пять клеток: Монте-Карло для V, Q и управление | ch02_monte_carlo.py | ok |
| 2 | Value iteration: лёд, пять клеток, склад с ценой заказа | ch02_value_iteration.py | ok |
| 2 | Решения заданий практики | ch02_practice1.py, ch02_practice2.py, ch02_practice3.py | ok |
| 3 | «Утёс»: Q-learning, SARSA, Double Q-learning | ch03_cliff.py | ok |
| 3 | n-шаговый SARSA и SARSA(λ) на «утёсе» | ch03_nstep_lambda.py | ok |
| 3 | Решения заданий практики и числовой пример TD | ch03_practice.py | ok |
| 4 | DQN на CartPole: нейросеть, experience replay, целевая сеть (torch) | ch04_dqn_cartpole.py | ok |
| 4 | Табличный Q-learning на CartPole после ручной дискретизации | ch04_tabular_cartpole.py | ok |
| 4 | Зачем нужен experience replay: корреляция соседних шагов | ch04_replay_correlation.py | ok |
| 4 | Среднее и распределение, prioritized replay, dueling на числах | ch04_tricks.py | ok |
| 4 | Решения заданий практики | ch04_practice.py | ok |
| 5 | Градиент `ln π` для softmax-политики: формула, конечные разности, autograd | ch05_softmax_gradient.py | ok |
| 5 | Baseline снижает разброс градиента (два действия, положительные вознаграждения) | ch05_variance.py | ok |
| 5 | REINFORCE, baseline и 1-step actor-critic на CartPole (numpy, 3 запуска) | ch05_reinforce_cartpole.py | ok |
| 5 | Решения заданий практики | ch05_practice.py | ok |
| 6 | Importance sampling на костях | ch06_importance_sampling.py | ok |
| 6 | KL divergence и обрезанная цель PPO | ch06_kl_clip.py | ok |
| 6 | Переоценка и минимум из двух критиков | ch06_overestimation.py | ok |
| 6 | PPO на модели сервопривода, две скорости обучения | ch06_ppo_servo.py | ok |
| 6 | DDPG и TD3 на Pendulum, три запуска | ch06_td3.py | ok (около 30 секунд) |
| 6 | Решения заданий практики | ch06_practice.py | ok |
| 7 | Энтропия, softmax с температурой, мягкая ценность | ch07_entropy.py | ok |
| 7 | Q-learning с epsilon-greedy против soft Q-learning на сетке 7x7 | ch07_soft_grid.py | ok |
| 7 | Автоподбор температуры SAC (уравнение 7-7) | ch07_auto_temperature.py | ok |
| 7 | Задание 1: энтропия политики | ch07_task1.py | ok |
| 7 | Задание 2: температура и доля лучшего действия | ch07_task2.py | ok |
| 7 | Задание 3: масштаб вознаграждений и температура | ch07_task3.py | ok |
| 7 | SAC на Donkey Car, трафик (VISSIM) | — | не запускается: нужны Unity-симулятор, камера и пакеты stable-baselines; только пересказ |
| 8 | T-развилка: политика с памятью и без, belief state по Байесу | ch08_tjunction.py | ok |
| 8 | TD-гистерезис в игре «лазание» (два независимых агента) | ch08_hysteresis.py | ok |
| 8 | Обратное RL на сетке 3x3 | ch08_irl.py | ok |
| 8 | Решение задания 1 (belief при точности 0,6) | ch08_practice.py | ok |
| 9 | Линейная аппроксимация с разными базисами | ch09_basis.py | ok |
| 9 | Редкое вознаграждение против подсказки по расстоянию | ch09_shaping.py | ok |
| 9 | Шумный телевизор и random distillation | ch09_rnd.py | ok |
| 9 | Задание 1: binning для CartPole | ch09_task1.py | ok |
| 9 | Задание 2: softmax и temperature | ch09_task2.py | ok |
| 9 | Задание 3: top-k в большом пространстве действий | ch09_task3.py | ok |
| 10 | Seed во всех генераторах, два одинаковых запуска | ch10_seed_everything.py | ok |
| 10 | Мини-DQN на CartPole: одинаковый seed дважды и забытый генератор | ch10_seeds.py | ok |
| 10 | Regret и сравнение двух алгоритмов по числу запусков (Welch, перестановки, пилот) | ch10_regret_welch.py | ok |
| 10 | Safe RL: штраф за обрыв против фильтра безопасных действий | ch10_safe_filter.py | ok |
| 10 | «Unit-тест для данных» и журнал с trajectory_id | ch10_obs_check.py | ok |
| 10 | Решения заданий практики 1-3 | ch10_practice1.py, ch10_practice2.py, ch10_practice3.py | ok |
| 11 | MountainCar: случайная политика против правила раскачки | ch11_mountaincar.py | ok |
| 11 | Нормализация наблюдений CartPole (Велфорд) | ch11_normalize.py | ok |
| 11 | Сетка 10x10: редкое и сглаженное вознаграждение, 5 seed | ch11_gridworld.py | ok |
