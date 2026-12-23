# -*- coding: utf-8 -*-
"""Лабораторная работа №4, вариант 2.
Методы Ньютона и наискорейшего спуска для системы нелинейных уравнений.
"""
import math
import numpy as np
import matplotlib.pyplot as plt

EPS_DEFAULT = 1e-6
ALPHA = 0.148  # выбран временным скриптом alpha_search.py


def f1(x1, x2):
    return math.sin(x1 - 1) + x2 - 0.5


def f2(x1, x2):
    return math.cos(x1) + 2 * x2 - 2


def F(x):
    return np.array([f1(x[0], x[1]), f2(x[0], x[1])], dtype=float)


def jacobian(x):
    x1 = x[0]
    return np.array([
        [math.cos(x1 - 1), 1.0],
        [-math.sin(x1), 2.0],
    ], dtype=float)


def phi(x):
    values = F(x)
    return float(values @ values)


def gradient_phi(x):
    x1, x2 = x
    return np.array([
        2 * f1(x1, x2) * math.cos(x1 - 1) - 2 * f2(x1, x2) * math.sin(x1),
        2 * f1(x1, x2) + 4 * f2(x1, x2),
    ], dtype=float)


def vector_norm(vector):
    return float(np.linalg.norm(vector))


def print_table(headers, rows):
    """Простая табличная печать без сторонних библиотек."""
    text_rows = [[str(value) for value in row] for row in rows]
    widths = [len(str(header)) for header in headers]
    for row in text_rows:
        for index, value in enumerate(row):
            widths[index] = max(widths[index], len(value))

    def line():
        return "+" + "+".join("-" * (width + 2) for width in widths) + "+"

    def format_row(row):
        return "|" + "|".join(f" {value:<{width}} " for value, width in zip(row, widths)) + "|"

    print(line())
    print(format_row(headers))
    print(line())
    for row in text_rows:
        print(format_row(row))
    print(line())


def newton(x0, eps):
    x = np.array(x0, dtype=float)
    rows = [(0, x.copy(), None)]
    for iteration in range(1, 101):
        correction = np.linalg.solve(jacobian(x), F(x))
        next_x = x - correction
        difference = vector_norm(next_x - x)
        rows.append((iteration, next_x.copy(), difference))
        x = next_x
        if difference < eps:
            return x, rows
    raise RuntimeError("Метод Ньютона не сошелся за 100 итераций")


def steepest_descent(x0, eps, alpha=ALPHA):
    x = np.array(x0, dtype=float)
    rows = [(0, x.copy(), None, phi(x))]
    for iteration in range(1, 100001):
        next_x = x - alpha * gradient_phi(x)
        difference = vector_norm(next_x - x)
        x = next_x
        rows.append((iteration, x.copy(), difference, phi(x)))
        if difference < eps:
            return x, rows
    raise RuntimeError("Метод спуска не сошелся за 100000 итераций")


def plot_functions():
    """График показывает обе точки пересечения, но исследуется только (0,1)x(0,1)."""
    x1 = np.linspace(-2, 4, 1000)
    curve_1 = 0.5 - np.sin(x1 - 1)
    curve_2 = (2 - np.cos(x1)) / 2
    plt.figure(figsize=(9, 5.5))
    plt.plot(x1, curve_1, label=r"$x_2=0.5-\sin(x_1-1)$")
    plt.plot(x1, curve_2, label=r"$x_2=(2-\cos x_1)/2$")
    plt.axvline(0, color="gray", linestyle=":")
    plt.axvline(1, color="gray", linestyle=":", label="границы искомого x₁")
    plt.axhline(0, color="gray", linestyle=":")
    plt.axhline(1, color="gray", linestyle=":", label="границы искомого x₂")
    plt.xlabel("x₁")
    plt.ylabel("x₂")
    plt.title("Графическая локализация корней системы")
    plt.grid(alpha=0.35)
    plt.legend()
    plt.tight_layout()
    plt.show()


def main():
    plot_functions()
    x0 = [float(input("Введите x1 начального приближения: ").replace(",", ".")),
          float(input("Введите x2 начального приближения: ").replace(",", "."))]
    eps = input(f"Введите eps (по умолчанию {EPS_DEFAULT}): ").replace(",", ".")
    eps = float(EPS_DEFAULT if eps is None or eps == '' else eps)

    root_newton, newton_rows = newton(x0, eps)
    root_descent, descent_rows = steepest_descent(x0, eps)

    print("\nМетод Ньютона")
    print_table(["k", "x1", "x2", "||x(k)-x(k-1)||"], [
        [k, f"{x[0]:.{max(6, int(-math.log10(eps)) + 2)}f}",
         f"{x[1]:.{max(6, int(-math.log10(eps)) + 2)}f}",
         "-" if d is None else f"{d:.{max(6, int(-math.log10(eps)) + 2)}e}"]
        for k, x, d in newton_rows
    ])
    print("\nМетод наискорейшего спуска, alpha =", ALPHA)
    print_table(["k", "x1", "x2", "||x(k)-x(k-1)||", "Phi"], [
        [k, f"{x[0]:.{max(6, int(-math.log10(eps)) + 2)}f}",
         f"{x[1]:.{max(6, int(-math.log10(eps)) + 2)}f}",
         "-" if d is None else f"{d:.{max(6, int(-math.log10(eps)) + 2)}e}",
         f"{value:.{max(6, int(-math.log10(eps)) + 2)}e}"]
        for k, x, d, value in descent_rows
    ])
    print(f"\nНьютон: x = ({root_newton[0]:.8f}, {root_newton[1]:.8f})")
    print(f"Спуск:  x = ({root_descent[0]:.8f}, {root_descent[1]:.8f})")


if __name__ == "__main__":
    main()
