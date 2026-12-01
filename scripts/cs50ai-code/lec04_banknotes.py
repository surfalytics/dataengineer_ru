# Как в лекции: одна и та же программа, а модель меняем одной строкой
from sklearn import svm
from sklearn.datasets import make_classification
from sklearn.linear_model import Perceptron
from sklearn.model_selection import cross_val_score, train_test_split
from sklearn.naive_bayes import GaussianNB
from sklearn.neighbors import KNeighborsClassifier

# 1372 строки и 4 признака, как в наборе UCI Banknote Authentication; данные сгенерированы
X, y = make_classification(n_samples=1372, n_features=4, n_informative=4,
                           n_redundant=0, n_clusters_per_class=1, class_sep=1.5, random_state=0)
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.5, random_state=0)

models = {
    "Perceptron": Perceptron(random_state=0),
    "SVC": svm.SVC(),
    "KNN, k=1": KNeighborsClassifier(n_neighbors=1),
    "KNN, k=3": KNeighborsClassifier(n_neighbors=3),
    "GaussianNB": GaussianNB(),
}
print(f"{'модель':<12} {'верно':>6} {'ошибок':>7} {'точность':>9} {'5 блоков':>9}")
for name, model in models.items():
    model.fit(X_train, y_train)
    predictions = model.predict(X_test)
    correct = int((predictions == y_test).sum())
    wrong = len(y_test) - correct
    cv = cross_val_score(model, X, y, cv=5).mean()   # перекрёстная проверка по 5 блокам
    print(f"{name:<12} {correct:>6} {wrong:>7} {100 * correct / len(y_test):>8.2f}% {cv:>9.3f}")
