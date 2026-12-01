# Метод опорных векторов: граница с максимальным зазором и нелинейные данные
import numpy as np
from sklearn.datasets import make_blobs, make_circles
from sklearn.linear_model import Perceptron
from sklearn.svm import SVC

X, y = make_blobs(n_samples=40, centers=[(0, 0), (4, 4)], cluster_std=0.9, random_state=1)


def closest_distance(model):
    # расстояние от границы до ближайшей точки
    w, b = model.coef_[0], model.intercept_[0]
    return float(np.min(np.abs(X @ w + b)) / np.linalg.norm(w))


perceptron = Perceptron(random_state=0).fit(X, y)
svm = SVC(kernel="linear", C=1e6).fit(X, y)   # очень большой C: почти жёсткий зазор
print("перцептрон: точность", perceptron.score(X, y), "зазор", round(closest_distance(perceptron), 2))
print("SVM:        точность", svm.score(X, y), "зазор", round(closest_distance(svm), 2))
print("опорных векторов у SVM:", len(svm.support_vectors_), "из", len(X))

# данные, которые нельзя разделить прямой: маленький круг внутри большого
Xc, yc = make_circles(n_samples=200, noise=0.08, factor=0.3, random_state=0)
for kernel in ("linear", "rbf"):
    acc = SVC(kernel=kernel).fit(Xc, yc).score(Xc, yc)
    print(f"круги, ядро {kernel}: точность {acc:.2f}")
