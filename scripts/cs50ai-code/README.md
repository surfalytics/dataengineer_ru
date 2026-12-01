# Код конспекта

## Статус примеров

| Лекция | Пример | Файл | Статус |
|---|---|---|---|
| 0 | Цикл поиска на графе, `explored set`, цикл без него | `lec00_graph_search.py` | ok |
| 0 | Поиск в глубину и в ширину на лабиринте | `lec00_maze_blind.py` | ok |
| 0 | BFS, жадный поиск и A* на том же лабиринте | `lec00_maze_informed.py` | ok |
| 0 | Minimax для крестиков-ноликов | `lec00_minimax.py` | ok |
| 0 | Альфа-бета-отсечение на дереве | `lec00_alphabeta.py` | ok |
| 0 | Полный Minimax, альфа-бета и ограниченная глубина | `lec00_depth_limited.py` | ok |
| 0 | Задача 1: пространство состояний головоломки 2x3 | `lec00_task1.py` | ok |
| 0 | Задача 2: A* с весом | `lec00_task2.py` | ok |
| 0 | Задача 3: Minimax для игры ним | `lec00_task3.py` | ok |
| 1 | Связки, таблицы истинности, равносильность | lec01_connectives.py | ok |
| 1 | Проверка моделей: Гарри и дождь | lec01_model_check.py | ok |
| 1 | Инженерия знаний: Clue | lec01_clue.py | ok |
| 1 | Головоломка про факультеты, 16 символов | lec01_puzzle.py | ok |
| 1 | Доказательство как поиск (BFS по базам знаний) | lec01_proof_search.py | ok |
| 1 | CNF и резолюция | lec01_resolution.py | ok |
| 1 | Логика первого порядка на конечном мире | lec01_first_order.py | ok |
| 1 | Практика 1: кто виноват | lec01_task1.py | ok |
| 1 | Практика 2: контрпример | lec01_task2.py | ok |
| 1 | Практика 3: сколько миров осталось | lec01_task3.py | ok |
| 2 | Кубики: миры, условная вероятность, независимость | `lec02_dice.py` | ok |
| 2 | Правило Байеса: облака и дождь | `lec02_bayes.py` | ok |
| 2 | Таблица совместных вероятностей, нормировка, правила | `lec02_joint.py` | ok |
| 2 | Байесовская сеть «встреча»: вывод перебором | `lec02_network.py` | ok |
| 2 | Выборка с отклонением и взвешивание по правдоподобию | `lec02_sampling.py` | ok |
| 2 | Цепь Маркова на погоде | `lec02_markov.py` | ok |
| 2 | Скрытая марковская модель: фильтрация, сглаживание, Viterbi | `lec02_hmm.py` | ok |
| 2 | Практика 1: тест на болезнь | `lec02_task1.py` | ok |
| 2 | Практика 2: сеть для конвейера данных | `lec02_task2.py` | ok |
| 2 | Практика 3: цепь Маркова для статуса сервиса | `lec02_task3.py` | ok |
| 3 | Hill climbing, перезапуски и варианты на задаче больниц | lec03_hospitals.py | ok |
| 3 | Имитация отжига против hill climbing, таблица вероятностей | lec03_annealing.py | ok |
| 3 | Задача коммивояжёра: 10 и 40 городов | lec03_tsp.py | ok |
| 3 | Линейное программирование со scipy | lec03_linprog.py | ok |
| 3 | Согласованность узлов, Revise, AC-3 | lec03_csp_ac3.py | ok |
| 3 | Поиск с возвратом на семи курсах | lec03_backtrack.py | ok |
| 3 | MAC, MRV, степень, LCV: число попыток | lec03_heuristics.py | ok |
| 3 | Практика 1: перезапуски hill climbing | lec03_task1.py | ok |
| 3 | Практика 2: серверы как LP | lec03_task2.py | ok |
| 3 | Практика 3: ночные задания как CSP | lec03_task3.py | ok |
| 4 | Метод ближайших соседей, k = 1, 3, 5 | lec04_knn.py | ok |
| 4 | Правило обучения перцептрона | lec04_perceptron.py | ok |
| 4 | Мягкий порог: логистическая регрессия | lec04_logistic.py | ok |
| 4 | Потери 0-1, L1, L2 | lec04_loss.py | ok |
| 4 | Переобучение и регуляризация | lec04_overfit.py | ok |
| 4 | SVM: зазор и нелинейные данные | lec04_svm.py | ok |
| 4 | Банкноты в scikit-learn: пять моделей | lec04_banknotes.py | ok |
| 4 | Q-learning на сетке | lec04_qgrid.py | ok |
| 4 | Q-learning в игре Nim | lec04_nim.py | ok |
| 4 | k-means с нуля | lec04_kmeans.py | ok |
| 4 | Практика 1: выбор k перекрёстной проверкой | lec04_task1.py | ok |
| 4 | Практика 2: L1 против L2 при выбросе | lec04_task2.py | ok |
| 4 | Практика 3: ε-жадная стратегия на трёх автоматах | lec04_task3.py | ok |
| 5 | Нейрон: OR и AND | lec05_unit.py | ok |
| 5 | Предел одного нейрона: перебор весов для OR, AND, XOR | lec05_perceptron_limit.py | ok |
| 5 | XOR из двух слоёв, веса подобраны руками | lec05_xor_by_hand.py | ok |
| 5 | Функции активации и softmax | lec05_activations.py | ok |
| 5 | Градиентный спуск: один вес и три варианта | lec05_gradient_descent.py | ok |
| 5 | Один шаг обратного распространения на сети 2-2-1 | lec05_backprop_step.py | ok |
| 5 | Сеть со скрытым слоем учит XOR | lec05_xor_network.py | ok |
| 5 | Банкноты, сеть 4-8-1 на numpy (вместо TensorFlow) | lec05_banknotes_numpy.py | ok |
| 5 | Dropout | lec05_dropout.py | ok |
| 5 | Свёртка и max-pooling | lec05_convolution.py | ok |
| 5 | Размеры и параметры свёрточной сети | lec05_cnn_shapes.py | ok |
| 5 | Рекуррентный шаг на numpy | lec05_rnn.py | ok |
| 5 | Практика 1-3 | lec05_task1.py, lec05_task2.py, lec05_task3.py | ok |
| 5 | Код Keras из лекции (банкноты, MNIST) | в тексте | не запускается: нужен TensorFlow |
| 6 | Разборщик контекстно-свободной грамматики | lec06_cfg.py | ok |
| 6 | Токенизация и n-граммы | lec06_ngrams.py | ok |
| 6 | Цепь Маркова для текста | lec06_markov.py | ok |
| 6 | Naive Bayes со сглаживанием и без него | lec06_naive_bayes.py | ok |
| 6 | One-hot, распределённые векторы, аналогия king - man + woman | lec06_vectors.py | ok |
| 6 | skip-gram (идея word2vec) на numpy | lec06_skipgram.py | ok |
| 6 | Encoder на RNN, размер скрытого состояния | lec06_encoder.py | ok |
| 6 | Внимание: оценки, веса, вектор контекста | lec06_attention.py | ok |
| 6 | Самовнимание и позиционное кодирование | lec06_transformer.py | ok |
| 6 | Практика: биграммы | lec06_task1.py | ok |
| 6 | Практика: Naive Bayes spam и ham | lec06_task2.py | ok |
| 6 | Практика: веса внимания | lec06_task3.py | ok |

### Заметки по лекциям

- Лекция 2: Лектор использует библиотеку pomegranate. Мы пишем те же расчёты на чистом Python и `numpy`: так виден механизм.
