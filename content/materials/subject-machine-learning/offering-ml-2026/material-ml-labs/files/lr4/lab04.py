# -*- coding: utf-8 -*-
"""Лабораторная работа №4. Основы нейронных сетей (набор данных Adult).

Обучает Perceptron и MLPClassifier из scikit-learn, проверяет точность на
тестовой выборке и проводит эксперименты с learning rate, регуляризацией
(alpha) и функцией оптимизации (solver). Результаты сохраняются в графики
(plots/) и текстовый отчёт (report.txt).
"""
import os
import time
import warnings

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import Perceptron
from sklearn.metrics import accuracy_score, classification_report
from sklearn.model_selection import train_test_split
from sklearn.neural_network import MLPClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

warnings.filterwarnings("ignore")

BASE = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE, "adult")
PLOTS_DIR = os.path.join(BASE, "plots")
os.makedirs(PLOTS_DIR, exist_ok=True)

COLUMNS = [
    "age", "workclass", "fnlwgt", "education", "education-num",
    "marital-status", "occupation", "relationship", "race", "sex",
    "capital-gain", "capital-loss", "hours-per-week", "native-country",
    "income",
]
NUMERIC = [c for c in COLUMNS[:-1] if c not in
           ("workclass", "education", "marital-status", "occupation",
            "relationship", "race", "sex", "native-country")]
CATEGORICAL = ["workclass", "education", "marital-status", "occupation",
               "relationship", "race", "sex", "native-country"]

report_lines = []


def log(line=""):
    print(line)
    report_lines.append(str(line))


def load_data():
    train = pd.read_csv(os.path.join(DATA_DIR, "adult.data"), header=None,
                        names=COLUMNS, skipinitialspace=True,
                        na_values=["?"])
    test = pd.read_csv(os.path.join(DATA_DIR, "adult.test"), header=None,
                       names=COLUMNS, skipinitialspace=True, skiprows=1,
                       na_values=["?"])
    for df in (train, test):
        df["income"] = df["income"].str.strip().str.rstrip(".")
    return train, test


def make_preprocessor():
    return ColumnTransformer([
        ("num", Pipeline([
            ("imputer", SimpleImputer(strategy="median")),
            ("scaler", StandardScaler()),
        ]), NUMERIC),
        ("cat", Pipeline([
            ("imputer", SimpleImputer(strategy="most_frequent")),
            ("onehot", OneHotEncoder(handle_unknown="ignore")),
        ]), CATEGORICAL),
    ])


def evaluate(model, X_train, y_train, X_test, y_test, name, params=""):
    start = time.time()
    model.fit(X_train, y_train)
    fit_time = time.time() - start
    train_acc = accuracy_score(y_train, model.predict(X_train))
    test_acc = accuracy_score(y_test, model.predict(X_test))
    log(f"{name} {params}")
    log(f"  train accuracy: {train_acc:.4f} | test accuracy: {test_acc:.4f} "
        f"| fit time: {fit_time:.1f}s")
    return train_acc, test_acc, fit_time


def plot_results(title, xlabel, results, filename, log_x=False):
    labels = [str(k) for k, _ in results]
    values = [v for _, v in results]
    plt.figure(figsize=(8, 5))
    plt.plot(range(len(values)), values, "o-")
    plt.xticks(range(len(labels)), labels, rotation=45)
    if log_x:
        plt.xscale("log")
    plt.xlabel(xlabel)
    plt.ylabel("Точность на тестовой выборке")
    plt.title(title)
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    path = os.path.join(PLOTS_DIR, filename)
    plt.savefig(path, dpi=120)
    plt.close()
    log(f"  график сохранён: plots/{filename}")


def main():
    train, test = load_data()
    log(f"Обучающая выборка: {train.shape}, тестовая: {test.shape}")
    log(f"Классы: {sorted(train['income'].unique())}")

    # 1. Разделение: adult уже содержит train/test; из train выделяем
    #    валидационную часть (training / validation / test).
    train_df, val_df = train_test_split(
        train, test_size=0.2, random_state=42, stratify=train["income"])
    log(f"training: {len(train_df)}, validation: {len(val_df)}, "
        f"test: {len(test)}")

    X_train, y_train = train_df[COLUMNS[:-1]], train_df["income"]
    X_val, y_val = val_df[COLUMNS[:-1]], val_df["income"]
    X_test, y_test = test[COLUMNS[:-1]], test["income"]

    # 2. Масштабирование признаков (StandardScaler для числовых) внутри
    #    пайплайна, чтобы избежать утечки данных.
    pre = make_preprocessor()
    X_train_p = pre.fit_transform(X_train)
    X_val_p = pre.transform(X_val)
    X_test_p = pre.transform(X_test)
    log(f"После препроцессинга: {X_train_p.shape[1]} признаков "
        f"(масштабирование StandardScaler + OneHot)")

    # 3-4. Базовые модели
    log("\n=== Базовые модели ===")
    perceptron = Perceptron(max_iter=100, tol=1e-3, random_state=42)
    evaluate(perceptron, X_train_p, y_train, X_test_p, y_test, "Perceptron")
    log(classification_report(y_test, perceptron.predict(X_test_p)))

    mlp = MLPClassifier(hidden_layer_sizes=(64, 32), max_iter=50,
                        random_state=42)
    evaluate(mlp, X_train_p, y_train, X_test_p, y_test, "MLPClassifier")
    log(classification_report(y_test, mlp.predict(X_test_p)))

    # 5. Эксперименты
    log("\n=== Эксперимент 1: коэффициент обучения (MLP, solver=sgd) ===")
    lr_results = []
    for lr in [1e-4, 1e-3, 1e-2, 1e-1, 1.0]:
        m = MLPClassifier(hidden_layer_sizes=(64, 32), solver="sgd",
                          learning_rate_init=lr, max_iter=50,
                          random_state=42)
        _, acc, _ = evaluate(m, X_train_p, y_train, X_val_p, y_val,
                             "MLP(sgd)", f"learning_rate_init={lr}")
        lr_results.append((lr, acc))
    plot_results("Влияние learning rate (MLP, sgd)", "learning rate",
                 lr_results, "mlp_learning_rate.png")

    log("\n=== Эксперимент 2: параметр регуляризации alpha (MLP) ===")
    alpha_results = []
    for a in [1e-5, 1e-4, 1e-3, 1e-2, 1e-1]:
        m = MLPClassifier(hidden_layer_sizes=(64, 32), alpha=a,
                          max_iter=50, random_state=42)
        _, acc, _ = evaluate(m, X_train_p, y_train, X_val_p, y_val,
                             "MLP", f"alpha={a}")
        alpha_results.append((a, acc))
    plot_results("Влияние регуляризации alpha (MLP)", "alpha",
                 alpha_results, "mlp_alpha.png")

    log("\n=== Эксперимент 3: функция оптимизации (solver) ===")
    solver_results = []
    for s in ["lbfgs", "sgd", "adam"]:
        m = MLPClassifier(hidden_layer_sizes=(64, 32), solver=s,
                          max_iter=50, random_state=42)
        _, acc, t = evaluate(m, X_train_p, y_train, X_val_p, y_val,
                             "MLP", f"solver={s}")
        solver_results.append((s, acc))
    plot_results("Влияние solver (MLP)", "solver", solver_results,
                 "mlp_solver.png")

    log("\n=== Эксперимент 4: Perceptron — learning rate (eta0) и alpha ===")
    perc_eta = []
    for eta in [1e-4, 1e-3, 1e-2, 1e-1, 1.0]:
        p = Perceptron(eta0=eta, max_iter=100, tol=1e-3, random_state=42)
        _, acc, _ = evaluate(p, X_train_p, y_train, X_val_p, y_val,
                             "Perceptron", f"eta0={eta}")
        perc_eta.append((eta, acc))
    plot_results("Влияние eta0 (Perceptron)", "eta0", perc_eta,
                 "perceptron_eta.png")

    perc_alpha = []
    for a in [1e-5, 1e-4, 1e-3, 1e-2, 1e-1]:
        p = Perceptron(alpha=a, max_iter=100, tol=1e-3, random_state=42)
        _, acc, _ = evaluate(p, X_train_p, y_train, X_val_p, y_val,
                             "Perceptron", f"alpha={a}")
        perc_alpha.append((a, acc))
    plot_results("Влияние alpha (Perceptron)", "alpha", perc_alpha,
                 "perceptron_alpha.png")

    # Лучшая конфигурация на валидации -> финальная оценка на тесте
    best_lr = max(lr_results, key=lambda x: x[1])[0]
    best_alpha = max(alpha_results, key=lambda x: x[1])[0]
    best_solver = max(solver_results, key=lambda x: x[1])[0]
    log("\n=== Лучшая конфигурация (по валидации) на тестовой выборке ===")
    log(f"best: solver={best_solver}, learning_rate_init={best_lr}, "
        f"alpha={best_alpha}")
    best = MLPClassifier(hidden_layer_sizes=(64, 32), solver=best_solver,
                          learning_rate_init=best_lr, alpha=best_alpha,
                          max_iter=100, random_state=42)
    evaluate(best, X_train_p, y_train, X_test_p, y_test,
             "MLP(best)", "final")
    log(classification_report(y_test, best.predict(X_test_p)))

    with open(os.path.join(BASE, "report.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(report_lines))
    log("\nОтчёт сохранён: report.txt")


if __name__ == "__main__":
    main()
