# -*- coding: utf-8 -*-
"""Временная программа: генерация графиков для отчета ЛР5 (вариант 2)."""
import json
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

with open("calc_data.json", encoding="utf-8") as f:
    d = json.load(f)

X = np.array(d["x"])
Y = np.array(d["y"])
x_star = d["x_star"]

plt.rcParams.update({
    "font.size": 12,
    "axes.grid": True,
    "grid.alpha": 0.3,
    "figure.figsize": (8, 5),
    "figure.dpi": 150,
})

def eval_poly_std(coeffs, x):
    return sum(c * x ** k for k, c in enumerate(coeffs))

L_std = d["lagrange_std"]
N_std = d["newton_std"]
lin = d["linear_spline"]
quad = d["quadratic_spline"]

def eval_lin(x):
    for s in lin:
        if s["x_l"] <= x <= s["x_r"]:
            return s["a"] * x + s["b"]
    return np.nan

def eval_quad(x):
    for s in quad:
        if s["x_l"] <= x <= s["x_r"]:
            return s["a"] * x * x + s["b"] * x + s["c"]
    return np.nan

xs = np.linspace(X.min(), X.max(), 1000)

# 1. Точки исходной функции
fig, ax = plt.subplots()
ax.scatter(X, Y, color="red", zorder=5, s=60, label="Узлы интерполяции")
for xi, yi in zip(X, Y):
    ax.annotate(f"({xi:g}; {yi:g})", (xi, yi), textcoords="offset points",
                xytext=(8, 6), fontsize=10)
ax.set_xlabel("x")
ax.set_ylabel("y")
ax.set_title("Исходные данные (точки табличной функции)")
ax.legend()
fig.tight_layout()
fig.savefig("fig1_points.png")
plt.close(fig)

# 2. Полином Лагранжа
fig, ax = plt.subplots()
ax.plot(xs, [eval_poly_std(L_std, t) for t in xs], "b-", label="L₄(x)")
ax.scatter(X, Y, color="red", zorder=5, s=60, label="Узлы интерполяции")
ax.axvline(x_star, color="gray", ls="--", lw=1)
ax.plot([x_star], [d["L_at_xstar"]], "g*", ms=14, zorder=6,
        label=f"L₄(x*) = {d['L_at_xstar']:.4f}")
ax.set_xlabel("x")
ax.set_ylabel("y")
ax.set_title("Интерполяционный полином Лагранжа L₄(x)")
ax.legend()
fig.tight_layout()
fig.savefig("fig2_lagrange.png")
plt.close(fig)

# 3. Полином Ньютона
fig, ax = plt.subplots()
ax.plot(xs, [eval_poly_std(N_std, t) for t in xs], "b-", label="N₄(x)")
ax.scatter(X, Y, color="red", zorder=5, s=60, label="Узлы интерполяции")
ax.axvline(x_star, color="gray", ls="--", lw=1)
ax.plot([x_star], [d["N_at_xstar"]], "g*", ms=14, zorder=6,
        label=f"N₄(x*) = {d['N_at_xstar']:.4f}")
ax.set_xlabel("x")
ax.set_ylabel("y")
ax.set_title("Интерполяционный полином Ньютона N₄(x)")
ax.legend()
fig.tight_layout()
fig.savefig("fig3_newton.png")
plt.close(fig)

# 4. Линейный сплайн
fig, ax = plt.subplots()
ax.plot(xs, [eval_lin(t) for t in xs], "b-", label="φ₁(x)")
ax.scatter(X, Y, color="red", zorder=5, s=60, label="Узлы интерполяции")
ax.axvline(x_star, color="gray", ls="--", lw=1)
ax.plot([x_star], [d["lin_at_xstar"]], "g*", ms=14, zorder=6,
        label=f"φ₁(x*) = {d['lin_at_xstar']:.4f}")
ax.set_xlabel("x")
ax.set_ylabel("y")
ax.set_title("Линейный сплайн φ₁(x)")
ax.legend()
fig.tight_layout()
fig.savefig("fig4_linear_spline.png")
plt.close(fig)

# 5. Квадратичный сплайн
fig, ax = plt.subplots()
ax.plot(xs, [eval_quad(t) for t in xs], "b-", label="φ₂(x)")
ax.scatter(X, Y, color="red", zorder=5, s=60, label="Узлы интерполяции")
ax.axvline(x_star, color="gray", ls="--", lw=1)
ax.plot([x_star], [d["quad_at_xstar"]], "g*", ms=14, zorder=6,
        label=f"φ₂(x*) = {d['quad_at_xstar']:.4f}")
ax.set_xlabel("x")
ax.set_ylabel("y")
ax.set_title("Квадратичный сплайн φ₂(x)")
ax.legend()
fig.tight_layout()
fig.savefig("fig5_quadratic_spline.png")
plt.close(fig)

# 6. Сводный график всех методов
fig, ax = plt.subplots(figsize=(10, 6))
ax.plot(xs, [eval_poly_std(L_std, t) for t in xs], label="L₄(x), N₄(x)")
ax.plot(xs, [eval_lin(t) for t in xs], label="φ₁(x) — линейный сплайн")
ax.plot(xs, [eval_quad(t) for t in xs], label="φ₂(x) — квадратичный сплайн")
ax.scatter(X, Y, color="red", zorder=5, s=60, label="Узлы интерполяции")
ax.set_xlabel("x")
ax.set_ylabel("y")
ax.set_title("Сравнение всех интерполянтов")
ax.legend()
fig.tight_layout()
fig.savefig("fig6_all.png")
plt.close(fig)

print("Графики сохранены: fig1..fig6")
