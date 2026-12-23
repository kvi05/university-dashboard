# -*- coding: utf-8 -*-
"""
ЛР2. Численные методы решения систем линейных алгебраических уравнений.
Вариант 2.

Пункты:
  1. Метод Гаусса + оценка абсолютной и относительной погрешности решения
     (свободные члены заданы с погрешностью Delta_b = 0.001).
  2. МПИ (в форме Якоби): априорная оценка числа шагов k0, таблица итераций,
     уточненная (апостериорная) оценка погрешности.
  3. Метод релаксации (вариант четный) с таблицей невязок.

Матрица A и вектор b заданы в коде; точность epsilon вводится с клавиатуры
(либо передается аргументом командной строки:  python solution.py 0.001).
"""
import math
import sys

import numpy as np

# ------------------------- Исходные данные (вариант 2) -------------------------
A = np.array([
    [2.591, 0.512, 0.128, 0.195],
    [0.203, 3.469, 0.572, 0.162],
    [0.256, 0.273, 2.994, 0.501],
    [0.381, 0.219, 0.176, 5.903],
])
b = np.array([0.159, 0.280, 0.134, 0.864])
N = len(b)
DELTA_B = 0.001          # предельная абсолютная погрешность свободных членов


# ----------------------------- Нормы и форматирование --------------------------
def vec_norm(x):
    """Кубическая норма вектора: max_i |x_i|."""
    return float(np.max(np.abs(x)))


def mat_norm(M):
    """Кубическая норма матрицы: max по строкам суммы модулей элементов."""
    return float(np.max(np.sum(np.abs(M), axis=1)))


def fmt(x, nd=4):
    return f"{x:.{nd}f}"


def vec_str(x, nd=4):
    return "(" + ", ".join(fmt(v, nd) for v in x) + ")^T"


def read_epsilon():
    """Ввод точности epsilon с клавиатуры (с проверкой корректности)."""
    if len(sys.argv) > 1:                      # для автоматического запуска
        return float(sys.argv[1].replace(",", "."))
    while True:
        s = input("Введите точность epsilon (0 < eps < 1), например 0.001: ")
        s = s.strip().replace(",", ".")
        try:
            eps = float(s)
            if 0 < eps < 1:
                return eps
        except ValueError:
            pass
        print("Ошибка: нужно число из интервала (0; 1). Повторите ввод.")


def digits(eps):
    """Число знаков после запятой при выводе (с запасом +1)."""
    return max(1, int(math.ceil(-math.log10(eps))) + 1)


# --------------------------------- 1. Метод Гаусса -----------------------------
def gauss(A, b):
    """Метод Гаусса. Возвращает решение, историю прямого хода и шаги обратного."""
    U = A.astype(float).copy()
    y = b.astype(float).copy()
    history = []                               # (этап k, копия U, копия y)
    for k in range(N - 1):
        for i in range(k + 1, N):
            m = U[i, k] / U[k, k]
            U[i, k:] = U[i, k:] - m * U[k, k:]
            y[i] = y[i] - m * y[k]
        history.append((k + 1, U.copy(), y.copy()))

    x = np.zeros(N)                            # обратный ход
    back = []
    for k in range(N - 1, -1, -1):
        parts = []
        for j in range(k + 1, N):
            sign = "-" if U[k, j] >= 0 else "+"
            parts.append(f" {sign} ({fmt(abs(U[k, j]))})*x{j + 1}")
        expr = f"{fmt(y[k])}" + "".join(parts)
        x[k] = (y[k] - U[k, k + 1:] @ x[k + 1:]) / U[k, k]
        back.append(f"x{k + 1} = ({expr}) / {fmt(U[k, k])} = {fmt(x[k])}")
    return x, history, back


def gauss_row_strings(step, U, y):
    """Строки системы после этапа прямого хода (как в пособии)."""
    rows = []
    for i in range(step, N):
        parts = [f"{U[i, step]:.4f}*x{step + 1}"]
        for j in range(step + 1, N):
            sign = "-" if U[i, j] < 0 else "+"
            parts.append(f"{sign} {abs(U[i, j]):.4f}*x{j + 1}")
        rows.append(" ".join(parts) + f" = {y[i]:.4f}")
    return rows


def error_estimates(A, b):
    """Оценки погрешности решения по формулам (2.9)-(2.10)."""
    Ainv = np.linalg.inv(A)
    norm_A = mat_norm(A)
    norm_Ainv = mat_norm(Ainv)
    norm_b = vec_norm(b)
    delta_b = DELTA_B
    delta_b_rel = delta_b / norm_b
    delta_x = norm_Ainv * delta_b
    delta_x_rel = norm_A * norm_Ainv * delta_b_rel
    return dict(Ainv=Ainv, norm_A=norm_A, norm_Ainv=norm_Ainv, norm_b=norm_b,
                delta_b=delta_b, delta_b_rel=delta_b_rel,
                delta_x=delta_x, delta_x_rel=delta_x_rel)


# ---------------------- 2. МПИ в форме метода Якоби ---------------------------
def dominance_lines(A):
    """Строки проверки диагонального преобладания (2.17)."""
    lines, ok = [], True
    for i in range(N):
        idx = [j for j in range(N) if j != i]
        s = sum(abs(A[i, j]) for j in idx)
        sum_str = " + ".join(f"{abs(A[i, j]):.3f}" for j in idx)
        lines.append(f"|a{i + 1}{i + 1}| = {A[i, i]:.3f} > {sum_str} = {s:.3f}")
        ok = ok and abs(A[i, i]) > s
    return ok, lines


def to_jacobi_form(A, b):
    """Приведение к виду x = B*x + c: B = -D^{-1}(L+R), c = D^{-1}b."""
    d = np.diag(A).astype(float)
    B = -(A - np.diag(d)) / d[:, None]
    c = b / d
    return B, c


def jacobi_equations(A, b, nd):
    """Строки нормированной системы и системы вида x_i = ... ."""
    d = np.diag(A)
    T = A / d[:, None]
    tb = b / d
    norm_eq, iter_eq = [], []
    for i in range(N):
        parts_n = []
        for j in range(N):
            if j == i:
                continue
            sign = "+" if T[i, j] >= 0 else "-"
            parts_n.append(f" {sign} {abs(T[i, j]):.4f}*x{j + 1}")
        norm_eq.append("x" + str(i + 1) + "".join(parts_n) + f" = {tb[i]:.4f}")
        terms_i = []
        for j in range(N):
            if j == i:
                continue
            sign = "-" if T[i, j] >= 0 else "+"
            terms_i.append(f" {sign} {abs(T[i, j]):.4f}*x{j + 1}")
        iter_eq.append(f"x{i + 1} = {tb[i]:.4f}" + "".join(terms_i))
    return T, tb, norm_eq, iter_eq


def a_priori_k0(q, nc, eps):
    """Априорная оценка числа итераций (2.13)-(2.14)."""
    return int(math.floor(math.log(eps * (1 - q) / nc) / math.log(q))) + 1


def simple_iteration(B, c, k0):
    """k0 итераций МПИ, x^(0) = 0. Возвращает таблицу (k, x^(k), норма разности)."""
    x = np.zeros(N)
    table = [(0, x.copy(), float("nan"))]
    for k in range(1, k0 + 1):
        x_new = B @ x + c
        table.append((k, x_new.copy(), vec_norm(x_new - x)))
        x = x_new
    return x, table


# --------------------------- 3. Метод релаксации ------------------------------
def relaxation(A, b, eps, max_iter=100000):
    """Метод релаксации по невязкам нормированной системы (2.21)-(2.23)."""
    d = np.diag(A).astype(float)
    T = A / d[:, None]                         # tilde_a_ij
    tb = b / d                                 # tilde_b_i
    x = np.zeros(N)
    R = tb.copy()                              # R^(0) = tilde_b (x^(0) = 0)
    history = [(0, x.copy(), R.copy(), -1, 0.0)]
    k = 0
    while vec_norm(R) >= eps and k < max_iter:
        k += 1
        s = int(np.argmax(np.abs(R)))          # максимальная по модулю невязка
        delta = R[s]                           # приращение s-й компоненты
        x[s] += delta
        R = R - T[:, s] * delta                # пересчет невязок (2.23)
        R[s] = 0.0
        history.append((k, x.copy(), R.copy(), s, delta))
    return x, history, T, tb


def relaxation_formulas(T, tb):
    """Строки-невязки R_i нормированной системы."""
    rows = []
    for i in range(N):
        terms = []
        for j in range(N):
            if j == i:
                terms.append(" -x" + str(j + 1))
                continue
            sign = "-" if T[i, j] >= 0 else "+"
            terms.append(f" {sign} {abs(T[i, j]):.4f}*x{j + 1}")
        rows.append(f"R{i + 1} = {tb[i]:.4f}" + "".join(terms))
    return rows


# ------------------------------------ main ------------------------------------
def main():
    eps = read_epsilon()
    nd = digits(eps)
    line = "-" * 78

    print(line)
    print("ЛАБОРАТОРНАЯ РАБОТА N2. РЕШЕНИЕ СЛАУ. ВАРИАНТ 2")
    print(line)
    print("Исходная система A*x = b:")
    for i in range(N):
        terms = "  ".join(f"{A[i, j]:7.3f}*x{j + 1}" for j in range(N))
        print(f"  {terms} = {b[i]:.3f}")
    print(f"\nТочность epsilon = {eps}; знаков после запятой при выводе: {nd}")

    # ---------------- 1. Метод Гаусса ----------------
    print("\n1. МЕТОД ГАУССА")
    x_gauss, history, back = gauss(A, b)
    for step, (k, U, y) in enumerate(history, start=1):
        print(f"\nПосле исключения x{k}:")
        for r in gauss_row_strings(k, U, y):
            print("  " + r)
    print("\nОбратный ход:")
    for s in back:
        print("  " + s)
    print("\nРешение (метод Гаусса): x = " + vec_str(x_gauss))
    print("С округлением до " + str(nd) + " знаков: x = " + vec_str(x_gauss, nd))

    est = error_estimates(A, b)
    print("\nОценка погрешности (Delta_b = 0.001):")
    print("Обратная матрица A^{-1}:")
    for i in range(N):
        print("   " + "  ".join(f"{est['Ainv'][i, j]:8.4f}" for j in range(N)))
    print(f"||A||     = {est['norm_A']:.4f}")
    print(f"||A^-1||  = {est['norm_Ainv']:.4f}")
    print(f"||b||     = {est['norm_b']:.4f}")
    print(f"delta_b = Delta_b/||b|| = {est['delta_b_rel']:.5f}")
    print(f"Delta_x <= ||A^-1||*Delta_b = {est['delta_x']:.6f}")
    print(f"delta_x <= ||A||*||A^-1||*delta_b = {est['delta_x_rel']:.6f}")

    # ---------------- 2. МПИ (Якоби) ----------------
    print("\n2. МЕТОД ПРОСТОЙ ИТЕРАЦИИ (форма Якоби)")
    ok, dom = dominance_lines(A)
    print("Проверка диагонального преобладания (2.17):")
    for s in dom:
        print("  " + s)
    print("Условие сходимости выполнено: " + ("да" if ok else "НЕТ"))

    B, c = to_jacobi_form(A, b)
    T, tb, norm_eq, iter_eq = jacobi_equations(A, b, nd)
    print("\nНормированная система (деление на диагональ):")
    for s in norm_eq:
        print("  " + s)
    print("Система вида x = B*x + c для итераций:")
    for s in iter_eq:
        print("  " + s)
    print("Матрица B:")
    for i in range(N):
        print("   " + "  ".join(f"{B[i, j] + 0.0:8.4f}" for j in range(N)))
    print("c = " + vec_str(c))

    q = mat_norm(B)
    nc = vec_norm(c)
    print(f"||B|| = {q:.4f} < 1  ->  МПИ сходится")
    print(f"||x^(1)-x^(0)|| = ||c|| = {nc:.4f}")
    k0 = a_priori_k0(q, nc, eps)
    print(f"Априорная оценка: {nc:.4f}*{q:.4f}^k/(1-{q:.4f}) < {eps}")
    print(f"k0 = {k0} шагов достаточно для точности {eps}")

    x_mpi, table = simple_iteration(B, c, k0)
    print(f"\nТаблица итераций МПИ (k0 = {k0}):")
    print("  k |" + "".join(f"    x{i + 1}    " for i in range(N)) +
          " | ||x^(k)-x^(k-1)||")
    first_ok = None
    for k, xk, nrm in table:
        ns = "      -    " if k == 0 else f"{nrm:.6f}"
        print(f" {k:2d} |" + "".join(f" {v:9.4f} " for v in xk) + f" | {ns}")
        if k > 0 and nrm < eps and first_ok is None:
            first_ok = k
    print(f"Фактически точность {eps} достигнута на шаге k = {first_ok}")
    appr = q / (1 - q) * table[first_ok][2]
    print(f"Апостериорная оценка (2.15): Delta <= q/(1-q)*||x^({first_ok})-"
          f"x^({first_ok - 1})|| = {q:.4f}/{1 - q:.4f} * "
          f"{table[first_ok][2]:.6f} = {appr:.6f}")
    print("Решение МПИ: x = " + vec_str(x_mpi) +
          "  (округл. " + vec_str(x_mpi, nd) + ")")

    # ---------------- 3. Метод релаксации ----------------
    print("\n3. МЕТОД РЕЛАКСАЦИИ (вариант четный)")
    print("Невязки нормированной системы:")
    x_rel, history_r, T, tb = relaxation(A, b, eps)
    for s in relaxation_formulas(T, tb):
        print("  " + s)
    print(f"\nХод релаксации (окончание: max|R_i| < {eps}):")
    print("  k |" + "".join(f"    x{i + 1}    " for i in range(N)) +
          " | " + "".join(f"    R{i + 1}    " for i in range(N)) + " | шаг")
    for k, xk, Rk, s, delta in history_r:
        rs = "".join(f" {v:9.4f} " for v in Rk)
        step_s = "-" if s < 0 else f"x{s + 1} += {delta:9.4f}"
        print(f" {k:2d} |" + "".join(f" {v:9.4f} " for v in xk) + " | " + rs +
              " | " + step_s)
    print("\nРешение (релаксация): x = " + vec_str(x_rel) +
          "  (округл. " + vec_str(x_rel, nd) + ")")

    print("\nСводка: Гаусс  x = " + vec_str(x_gauss, nd))
    print("        МПИ    x = " + vec_str(x_mpi, nd))
    print("        Релакс x = " + vec_str(x_rel, nd))


if __name__ == "__main__":
    main()
