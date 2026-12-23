# Лабораторная работа №3. Линейная регрессия.
# Датасет UJIIndoorLoc: предсказание координат (долгота, широта) по WiFi-отпечатку.

import csv
import os

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from sklearn.linear_model import LinearRegression, Ridge
from sklearn.preprocessing import PolynomialFeatures, StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.metrics import mean_squared_error, r2_score

BASE = os.path.dirname(os.path.abspath(__file__))
TRAIN_CSV = os.path.join(BASE, "trainingData.csv")
VAL_CSV = os.path.join(BASE, "validationData.csv")
OUT_DIR = BASE

SEED = 42


# ---------------------------------------------------------------- 1. Загрузка
def load_csv(path):
    """Читает CSV вручную (без pandas)."""
    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.reader(f)
        header = next(reader)
        rows = [[float(v) for v in row] for row in reader]
    return header, np.array(rows)

def prepare(path):
    """X — 520 WAP-признаков (100 = WAP не найден -> 0),
    y — [долгота, широта]."""
    header, data = load_csv(path)
    X = data[:, :520].copy()
    X[X == 100] = 0.0  # нет сигнала
    y = data[:, 520:522]  # Longitude, Latitude
    return X, y


def score(model, X, y):
    """R2 и RMSE по каждому из выходов (долгота, широта)."""
    pred = model.predict(X)
    r2 = [r2_score(y[:, i], pred[:, i]) for i in range(y.shape[1])]
    rmse = [np.sqrt(mean_squared_error(y[:, i], pred[:, i])) for i in range(y.shape[1])]
    return r2, rmse


def report(name, r2, rmse):
    print(f"{name}:")
    print(f"  Longitude: R2 = {r2[0]:.4f}, RMSE = {rmse[0]:.2f}")
    print(f"  Latitude : R2 = {r2[1]:.4f}, RMSE = {rmse[1]:.2f}")


# ------------------------------------------------- 2-3. Линейная регрессия
def task_linear(X_train, X_test, y_train, y_test):
    print("\n=== Линейная регрессия (без регуляризации) ===")
    model = Pipeline([
        ("scaler", StandardScaler()),
        ("lr", LinearRegression()),
    ])
    model.fit(X_train, y_train)
    report("Train", *score(model, X_train, y_train))
    report("Test ", *score(model, X_test, y_test))
    return model


# ------------------------------------------------------- 4. Полиномиальная
def task_polynomial(X_train, X_test, y_train, y_test):
    print("\n=== Полиномиальная регрессия ===")
    # Полином степени d на всех 520 признаках даёт слишком много признаков,
    # поэтому для полиномиального эксперимента отбираем WAPы с наибольшей
    # дисперсией сигнала (наиболее информативные).
    var = X_train.var(axis=0)
    top = np.argsort(var)[-20:]
    Xt, Xs = X_train[:, top], X_test[:, top]

    degrees = [1, 2, 3]
    train_r2, test_r2 = [], []
    for d in degrees:
        model = Pipeline([
            ("poly", PolynomialFeatures(degree=d, include_bias=False)),
            ("lr", LinearRegression()),
        ])
        model.fit(Xt, y_train)
        r2_tr, _ = score(model, Xt, y_train)
        r2_te, _ = score(model, Xs, y_test)
        train_r2.append(np.mean(r2_tr))
        test_r2.append(np.mean(r2_te))
        print(f"degree={d}: train R2 = {np.mean(r2_tr):.4f}, test R2 = {np.mean(r2_te):.4f}")

    plt.figure()
    plt.plot(degrees, train_r2, "o-", label="train")
    plt.plot(degrees, test_r2, "s-", label="test")
    plt.xlabel("Степень полинома")
    plt.ylabel("R2 (среднее по Longitude/Latitude)")
    plt.title("Точность от степени полиномиальной функции")
    plt.legend()
    plt.grid(True)
    path = os.path.join(OUT_DIR, "poly_degree.png")
    plt.savefig(path, dpi=120)
    plt.close()
    print(f"График сохранён: {path}")


# ------------------------------------------------------- 5. Регуляризация
def task_ridge(X_train, X_test, y_train, y_test):
    print("\n=== Ridge-регуляризация ===")
    alphas = np.logspace(-1, 6, 13)
    train_r2, test_r2 = [], []
    best = (None, -np.inf)
    for a in alphas:
        model = Pipeline([
            ("scaler", StandardScaler()),
            ("ridge", Ridge(alpha=a)),
        ])
        model.fit(X_train, y_train)
        r2_tr, _ = score(model, X_train, y_train)
        r2_te, _ = score(model, X_test, y_test)
        train_r2.append(np.mean(r2_tr))
        test_r2.append(np.mean(r2_te))
        if np.mean(r2_te) > best[1]:
            best = (a, np.mean(r2_te))
        print(f"alpha={a:.4g}: train R2 = {np.mean(r2_tr):.4f}, test R2 = {np.mean(r2_te):.4f}")

    print(f"Лучший alpha = {best[0]:.4g} (test R2 = {best[1]:.4f})")

    plt.figure()
    plt.semilogx(alphas, train_r2, "o-", label="train")
    plt.semilogx(alphas, test_r2, "s-", label="test")
    plt.xlabel("Коэффициент регуляризации alpha")
    plt.ylabel("R2 (среднее по Longitude/Latitude)")
    plt.title("Точность от коэффициента регуляризации (Ridge)")
    plt.legend()
    plt.grid(True)
    path = os.path.join(OUT_DIR, "ridge_alpha.png")
    plt.savefig(path, dpi=120)
    plt.close()
    print(f"График сохранён: {path}")


def main():
    X_train, y_train = prepare(TRAIN_CSV)
    X_test, y_test = prepare(VAL_CSV)
    print(f"trainingData: {X_train.shape[0]} записей, validationData: {X_test.shape[0]} записей")

    task_linear(X_train, X_test, y_train, y_test)
    task_polynomial(X_train, X_test, y_train, y_test)
    task_ridge(X_train, X_test, y_train, y_test)


if __name__ == "__main__":
    main()
