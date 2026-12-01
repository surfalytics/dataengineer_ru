# Переобучение и регуляризация: полином подгоняем под 10 шумных точек
import numpy as np

rng = np.random.default_rng(0)
true = lambda x: 2 * x + 1                        # настоящая зависимость: прямая
x_train = np.linspace(0, 1, 10)
y_train = true(x_train) + rng.normal(0, 0.3, 10)  # обучающие данные с шумом
x_test = np.linspace(0, 1, 200)
y_test = true(x_test) + rng.normal(0, 0.3, 200)   # новые данные из того же источника


def features(x, degree):
    return np.vander(x, degree + 1, increasing=True)  # столбцы 1, x, x^2, ...


def fit(degree, lam):
    # минимум: сумма квадратов ошибок + lam * сумма квадратов весов
    X = features(x_train, degree)
    X_pen = np.vstack([X, np.sqrt(lam) * np.eye(degree + 1)])
    y_pen = np.concatenate([y_train, np.zeros(degree + 1)])
    return np.linalg.lstsq(X_pen, y_pen, rcond=None)[0]


def mse(w, x, y):
    return float(np.mean((features(x, len(w) - 1) @ w - y) ** 2))


print("степень  lambda  ошибка на обучении  ошибка на новых данных")
for degree, lam in [(1, 0), (9, 0), (9, 1e-4), (9, 1e-2), (9, 1)]:
    w = fit(degree, lam)
    print(f"{degree:>7}  {lam:<6}  {mse(w, x_train, y_train):>18.4f}  {mse(w, x_test, y_test):>22.4f}")
