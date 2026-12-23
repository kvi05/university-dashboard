# -*- coding: utf-8 -*-
"""Временная программа: расчет всех данных для отчета ЛР5 (вариант 2), вывод в JSON."""
import json
import numpy as np

X = [0.284, 0.883, 1.384, 1.856, 2.644]
Y = [-3.856, -3.953, -5.112, -7.632, -8.011]
N = len(X)

data = {"x": X, "y": Y}

# --- Базисные полиномы Лагранжа: знаменатели и коэффициенты c_k = y_k / denom_k ---
denoms = []
for i in range(N):
    d = 1.0
    for j in range(N):
        if i != j:
            d *= X[i] - X[j]
    denoms.append(d)
data["lagrange_denoms"] = denoms
data["lagrange_coeffs"] = [Y[i] / denoms[i] for i in range(N)]  # c_k = y_k * p_k-коэф

# --- Полином Лагранжа в стандартной форме (коэффициенты по степеням x) ---
def poly_mul(a, b):
    r = [0.0] * (len(a) + len(b) - 1)
    for i, ai in enumerate(a):
        for j, bj in enumerate(b):
            r[i + j] += ai * bj
    return r

def poly_from_roots(roots):
    p = [1.0]
    for r in roots:
        p = poly_mul(p, [-r, 1.0])
    return p

L_std = [0.0] * N
for i in range(N):
    roots = [X[j] for j in range(N) if j != i]
    p = poly_from_roots(roots)
    c = Y[i] / denoms[i]
    for k, pk in enumerate(p):
        L_std[k] += c * pk
data["lagrange_std"] = L_std

# --- Таблица конечных разностей ---
finite = [[None] * N for _ in range(N)]
for i in range(N):
    finite[i][0] = Y[i]
for j in range(1, N):
    for i in range(N - j):
        finite[i][j] = finite[i + 1][j - 1] - finite[i][j - 1]
data["finite_diffs"] = finite

# --- Таблица разделенных разностей ---
div = [[None] * N for _ in range(N)]
for i in range(N):
    div[i][0] = Y[i]
for j in range(1, N):
    for i in range(N - j):
        div[i][j] = (div[i + 1][j - 1] - div[i][j - 1]) / (X[i + j] - X[i])
data["divided_diffs"] = div
data["newton_coeffs"] = div[0]  # f(x0), f(x0,x1), ...

# --- Полином Ньютона в стандартной форме ---
N_std = [0.0] * N
prod = [1.0]
for k in range(N):
    c = div[0][k]
    for d, pd in enumerate(prod):
        N_std[d] += c * pd
    if k < N - 1:
        prod = poly_mul(prod, [-X[k], 1.0])
data["newton_std"] = N_std

# --- Линейный сплайн ---
lin = []
for i in range(N - 1):
    a = (Y[i + 1] - Y[i]) / (X[i + 1] - X[i])
    b = Y[i] - a * X[i]
    lin.append({"a": a, "b": b, "x_l": X[i], "x_r": X[i + 1]})
data["linear_spline"] = lin

# --- Квадратичный сплайн (звенья по парам узлов: [x0,x2], [x2,x4]) ---
quad = []
for m in range(N // 2):
    i0, i1, i2 = 2 * m, 2 * m + 1, 2 * m + 2
    A = np.array([[X[i0] ** 2, X[i0], 1.0],
                  [X[i1] ** 2, X[i1], 1.0],
                  [X[i2] ** 2, X[i2], 1.0]])
    sol = np.linalg.solve(A, [Y[i0], Y[i1], Y[i2]])
    quad.append({"a": float(sol[0]), "b": float(sol[1]), "c": float(sol[2]),
                 "x_l": X[i0], "x_r": X[i2]})
data["quadratic_spline"] = quad

# --- Значения в точке x* = x1 + x2 ---
x_star = X[1] + X[2]
data["x_star"] = x_star

def eval_poly_std(coeffs, x):
    return sum(c * x ** k for k, c in enumerate(coeffs))

data["L_at_xstar"] = eval_poly_std(L_std, x_star)
data["N_at_xstar"] = eval_poly_std(N_std, x_star)

# линейный сплайн в x*
def eval_lin(x):
    for s in lin:
        if s["x_l"] <= x <= s["x_r"]:
            return s["a"] * x + s["b"]
    return None

data["lin_at_xstar"] = eval_lin(x_star)

# квадратичный сплайн в x*
def eval_quad(x):
    for s in quad:
        if s["x_l"] <= x <= s["x_r"]:
            return s["a"] * x * x + s["b"] * x + s["c"]
    return None

data["quad_at_xstar"] = eval_quad(x_star)

# --- Проверка совпадения L и N в узлах ---
data["check_nodes_L"] = [eval_poly_std(L_std, xi) for xi in X]
data["check_nodes_N"] = [eval_poly_std(N_std, xi) for xi in X]

with open("calc_data.json", "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False, indent=2)

# Печать для контроля
print("x* = x1 + x2 =", x_star)
print("L(x*) =", data["L_at_xstar"])
print("N(x*) =", data["N_at_xstar"])
print("lin(x*) =", data["lin_at_xstar"])
print("quad(x*) =", data["quad_at_xstar"])
print("L std coeffs:", [round(c, 6) for c in L_std])
print("N std coeffs:", [round(c, 6) for c in N_std])
print("Lagrange coeffs:", [round(c, 6) for c in data["lagrange_coeffs"]])
print("Newton coeffs:", [round(c, 6) for c in data["newton_coeffs"]])
print("Finite diffs table:")
for row in finite:
    print(["%.4f" % v if v is not None else "" for v in row])
print("Divided diffs table:")
for row in div:
    print(["%.4f" % v if v is not None else "" for v in row])
print("Linear spline:", [(round(s["a"], 4), round(s["b"], 4)) for s in lin])
print("Quadratic spline:", [(round(s["a"], 4), round(s["b"], 4), round(s["c"], 4)) for s in quad])
print("Check L at nodes:", [round(v, 6) for v in data["check_nodes_L"]])
print("Check N at nodes:", [round(v, 6) for v in data["check_nodes_N"]])
