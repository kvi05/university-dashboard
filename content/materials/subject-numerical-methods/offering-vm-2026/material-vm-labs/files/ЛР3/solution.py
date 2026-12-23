# -*- coding: utf-8 -*-
"""
ЛР3. Численные методы решения нелинейных уравнений. Вариант 2.

Уравнение: f(x) = cos(x) - exp(-x) + 0.5 = 0.

Пункты задания:
  1. локализация корня графическим способом (график выводится на экран);
  2. метод простых итераций (в работе eps = 0.001);
  3. метод Ньютона (в работе eps = 1e-6);
  4. метод Стеффенсена - метод по варианту 2 (в работе eps = 1e-6).

Функция и ее производные заданы внутри программы. Точность eps и границы
отрезка локализации x0, x1 вводятся с клавиатуры (либо аргументами командной
строки для автоматического прогона:  python solution.py <eps> <x0> <x1>).
На экран выводятся: график f(x), таблицы итераций (k, x_k, f(x_k),
|x_k - x_(k-1)|) и приближенные значения корня.
"""
import math
import os
import sys

import matplotlib.pyplot as plt
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
AUTOMATED = len(sys.argv) >= 4     # прогон с аргументами: график сохраняется в файл


# ------------------------- Исходные данные (вариант 2) -------------------------
def f(x):
    """Исходная функция f(x) = cos(x) - exp(-x) + 0.5."""
    return np.cos(x) - np.exp(-x) + 0.5


def df1(x):
    """Первая производная f'(x) = -sin(x) + exp(-x)."""
    return -np.sin(x) + np.exp(-x)


def df2(x):
    """Вторая производная f''(x) = -cos(x) - exp(-x)."""
    return -np.cos(x) - np.exp(-x)


# ----------------------------- Ввод исходных данных ----------------------------
def read_float(prompt):
    while True:
        try:
            return float(input(prompt).strip().replace(",", "."))
        except ValueError:
            print("Некорректный ввод. Введите число (разделитель - точка).")


def read_epsilon():
    while True:
        try:
            eps = float(input("Введите точность вычислений (0 < eps < 1): ")
                        .strip().replace(",", "."))
            if 0 < eps < 1:
                return eps
        except ValueError:
            pass
        print("Некорректный ввод точности. Нужно десятичное число из (0; 1).")


def read_interval():
    x0 = read_float("Введите левую границу отрезка x0 = ")
    x1 = read_float("Введите правую границу отрезка x1 = ")
    while f(x0) * f(x1) >= 0:
        print(f"f(x0)*f(x1) = {f(x0) * f(x1):.4f} >= 0 - условие Больцано-Коши "
              "не выполнено. Повторите ввод.")
        x0 = read_float("Введите левую границу отрезка x0 = ")
        x1 = read_float("Введите правую границу отрезка x1 = ")
    return x0, x1


def read_args():
    """eps, x0, x1 из аргументов командной строки либо с клавиатуры."""
    if AUTOMATED:
        eps = float(sys.argv[1].replace(",", "."))
        x0 = float(sys.argv[2].replace(",", "."))
        x1 = float(sys.argv[3].replace(",", "."))
        return eps, x0, x1
    x0, x1 = read_interval()
    return read_epsilon(), x0, x1


def digits(eps):
    """Число знаков после запятой при выводе (точность + 1 запасная)."""
    return max(1, int(abs(math.log10(eps))) + 1)


# ---------------------- Локализация корня (график функции) ---------------------
def plot_function(save_path=None):
    xs = np.linspace(-3, 3, 200)
    plt.figure(figsize=(7, 4))
    plt.plot(xs, f(xs), linewidth=1.5)
    plt.axhline(0, color="black", linewidth=0.8)
    plt.axvline(0, color="black", linewidth=0.8)
    plt.xlabel("x")
    plt.ylabel("f(x)")
    plt.title("Локализация корня: f(x) = cos(x) - exp(-x) + 0.5")
    plt.grid(True)
    if save_path or AUTOMATED:
        path = save_path or os.path.join(HERE, "grafik.png")
        plt.savefig(path, dpi=150, bbox_inches="tight")
        plt.close()
        print(f"График f(x) сохранен в файл: {path}")
    else:
        plt.show()


# ------------------------------- Методы ---------------------------------------
def mpi(x0, x1, eps, max_iter=500):
    """Метод простых итераций: phi(x) = x - f(x)/t, |t| >= Q/2.

    Q = max|f'| на [x0; x1] ищется сканированием с шагом 0.01,
    знак t совпадает со знаком f' на отрезке.
    Возвращает (корень, таблица, Q, t, q).
    """
    a, b = min(x0, x1), max(x0, x1)
    xs = np.linspace(a, b, int(round((b - a) / 0.01)) + 1)
    d = df1(xs)
    q_big = float(np.max(np.abs(d)))                 # Q = max|f'|
    t = math.copysign(math.ceil(q_big / 2), float(d[0]))
    q = float(np.max(np.abs(1 - d / t)))             # q = max|phi'|
    table = [(0, float(x0), float(f(x0)), None)]
    x = float(x0)
    for k in range(1, max_iter + 1):
        x_new = x - f(x) / t
        dx = abs(x_new - x)
        table.append((k, x_new, float(f(x_new)), dx))
        x = x_new
        if dx <= eps:
            break
    return x, table, q_big, t, q


def newton_step(x):
    """Один шаг метода Ньютона (3.3)."""
    return x - f(x) / df1(x)


def steffensen_step(x):
    """Один шаг метода Стеффенсена (3.8) - метод по варианту 2."""
    fv = float(f(x))
    return x - fv * fv / (float(f(x + fv)) - fv)


def newton_start(x0, x1):
    """Конец отрезка с f(x)*f''(x) > 0 (условие сходимости метода Ньютона)."""
    if float(f(x0)) * float(df2(x0)) > 0:
        return float(x0)
    if float(f(x1)) * float(df2(x1)) > 0:
        return float(x1)
    return float(x0)         # условие не выполнено на обоих концах


def one_point_method(step, x0, eps, max_iter=200):
    """Итерационный метод с одним начальным приближением.

    Возвращает (корень, таблица [(k, x_k, f(x_k), |x_k - x_(k-1)|)]).
    """
    table = [(0, float(x0), float(f(x0)), None)]
    x = float(x0)
    for k in range(1, max_iter + 1):
        x_new = float(step(x))
        dx = abs(x_new - x)
        table.append((k, x_new, float(f(x_new)), dx))
        x = x_new
        if dx <= eps:
            break
    return x, table


# ------------------------------- Вывод ----------------------------------------
def print_table(table, nd):
    print("  k |    x_k      |   f(x_k)    | |x_k - x_(k-1)|")
    for k, x, fx, dx in table:
        dxs = "      -      " if dx is None else f"{dx:.{nd}f}"
        print(f" {k:2d} | {x: .{nd}f} | {fx: .{nd}f} | {dxs}")


def main():
    eps, x0, x1 = read_args()
    nd = digits(eps)
    a, b = min(x0, x1), max(x0, x1)
    line = "-" * 78

    print(line)
    print("ЛАБОРАТОРНАЯ РАБОТА N3. НЕЛИНЕЙНЫЕ УРАВНЕНИЯ. ВАРИАНТ 2")
    print("f(x) = cos(x) - exp(-x) + 0.5 = 0")
    print(line)
    print(f"Точность epsilon = {eps}; знаков после запятой при выводе: {nd}")
    print(f"Отрезок локализации: [{a}; {b}]")
    print(f"f({a}) = {float(f(a)):.4f}, f({b}) = {float(f(b)):.4f}, "
          f"f(a)*f(b) = {float(f(a)) * float(f(b)):.4f} < 0")
    plot_function()

    # ---------------- 1. Метод простой итерации ----------------
    print("\n1. МЕТОД ПРОСТОЙ ИТЕРАЦИИ")
    x_mpi, tbl, q_big, t, q = mpi(a, b, eps)
    print(f"Q = max|f'(x)| = {q_big:.4f} на [{a}; {b}]; "
          f"t = {t:.0f} (знак f'), |t| = {abs(t):.0f} >= Q/2 = {q_big / 2:.4f}")
    print(f"phi(x) = x - f(x)/{t:.0f},  "
          f"phi'(x) = 1 - f'(x)/{t:.0f},  q = max|phi'| = {q:.4f} " +
          ("< 1  ->  МПИ сходится" if q < 1 else ">= 1  ->  МПИ РАСХОДИТСЯ"))
    print_table(tbl, nd)
    k_last = tbl[-1][0]
    print(f"|x({k_last}) - x({k_last - 1})| = {tbl[-1][3]:.{nd}f} <= {eps}")
    print(f"Решение (МПИ): x = {x_mpi:.{nd}f}  (округл. {x_mpi:.{nd - 1}f})")

    # ---------------- 2. Метод Ньютона ----------------
    print("\n2. МЕТОД НЬЮТОНА")
    x_start = newton_start(a, b)
    print(f"f(a)*f''(a) = {float(f(a)) * float(df2(a)):.4f}, "
          f"f(b)*f''(b) = {float(f(b)) * float(df2(b)):.4f}  ->  "
          f"начальное приближение x0 = {x_start}")
    print("x_k = x_(k-1) - f(x_(k-1)) / f'(x_(k-1))")
    x_new, tbl_n = one_point_method(newton_step, x_start, eps)
    print_table(tbl_n, nd)
    k_last = tbl_n[-1][0]
    print(f"|x({k_last}) - x({k_last - 1})| = {tbl_n[-1][3]:.{nd}f} <= {eps}")
    print(f"Решение (Ньютон): x = {x_new:.{nd}f}  (округл. {x_new:.{nd - 1}f})")

    # ---------------- 3. Метод Стеффенсена (по варианту 2) ----------------
    print("\n3. МЕТОД СТЕФФЕНСЕНА (метод по варианту 2)")
    print("x_k = x_(k-1) - [f(x_(k-1))]^2 / "
          "(f(x_(k-1) + f(x_(k-1))) - f(x_(k-1)))")
    x_st, tbl_s = one_point_method(steffensen_step, x_start, eps)
    print_table(tbl_s, nd)
    k_last = tbl_s[-1][0]
    print(f"|x({k_last}) - x({k_last - 1})| = {tbl_s[-1][3]:.{nd}f} <= {eps}")
    print(f"Решение (Стеффенсен): x = {x_st:.{nd}f}  "
          f"(округл. {x_st:.{nd - 1}f})")

    print(line)
    print(f"Сводка: МПИ (eps={eps})        x = {x_mpi:.{nd - 1}f}")
    print(f"        Ньютон (eps={eps})     x = {x_new:.{nd - 1}f}")
    print(f"        Стеффенсен (eps={eps}) x = {x_st:.{nd - 1}f}")


if __name__ == "__main__":
    main()
