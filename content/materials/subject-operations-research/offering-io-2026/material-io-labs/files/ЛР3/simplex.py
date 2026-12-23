from fractions import Fraction as F


def fmt(v):
    """Возвращает число в компактном виде: целое или дробь p/q."""
    v = F(v)
    if v.denominator == 1:
        return str(v.numerator)
    return "%d/%d" % (v.numerator, v.denominator)


def var_names(cols):
    """Формирует имена всех столбцов симплекс-таблицы."""
    return ["x%d" % (j + 1) for j in range(cols)]


def print_tableau(title, tab, basis, names, obj_name):
    """Печатает текущую симплекс-таблицу вместе с базисом."""
    print()
    print(title)
    head = "%6s | %7s |" % ("базис", "b") + "".join(" %7s |" % n for n in names)
    print(head)
    print("-" * len(head))
    for i, bname in enumerate(names[t] for t in basis):
        print("%6s | %7s |" % (bname, fmt(tab[i][-1])) + "".join(" %7s |" % fmt(v) for v in tab[i][:-1]))
    print("%6s | %7s |" % (obj_name, fmt(tab[-1][-1])) + "".join(" %7s |" % fmt(v) for v in tab[-1][:-1]))


def pivot(tab, basis, r, s):
    """Выполняет поворот вокруг элемента в строке r и столбце s.

    Нормирует ведущую строку, зануляет ведущий столбец в остальных строках
    и заменяет базисную переменную в строке r.
    """
    tab[r] = [v / tab[r][s] for v in tab[r]]
    for i in range(len(tab)):
        if i != r and tab[i][s] != 0:
            k = tab[i][s]
            tab[i] = [a - k * b for a, b in zip(tab[i], tab[r])]
    basis[r] = s


def optimize(tab, basis, names, obj_name, minimize, phase):
    """Выполняет симплекс-итерации до достижения оптимальности.

    Выбирает входящую переменную по строке цели, выходящую переменную
    по правилу минимального положительного отношения и вызывает pivot.
    """
    it = 0
    while True:
        row = tab[-1]
        if minimize:
            cand = [s for s in range(len(names)) if row[s] > 0]
            if not cand:
                break
            s = max(cand, key=lambda j: (row[j], -j))
        else:
            cand = [s for s in range(len(names)) if row[s] < 0]
            if not cand:
                break
            s = min(cand, key=lambda j: (row[j], j))
        best = None
        for i in range(len(basis)):
            if tab[i][s] > 0:
                key = (tab[i][-1] / tab[i][s], basis[i])
                if best is None or key < best[0]:
                    best = (key, i)
        if best is None:
            raise RuntimeError("Целевая функция не ограничена на допустимой области")
        r = best[1]
        it += 1
        print()
        print("Итерация %d (фаза %d): вводим %s, выводим %s, разрешающий элемент %s"
              % (it, phase, names[s], names[basis[r]], fmt(tab[r][s])))
        pivot(tab, basis, r, s)
        print_tableau("Симплекс-таблица после итерации %d:" % it, tab, basis, names, obj_name)
    print()
    print("Признак оптимальности выполнен (итераций: %d)." % it)


def build(c, A, rel, b):
    """Строит начальную таблицу, базис и список искусственных переменных."""
    m, n = len(A), len(c)
    A = [[F(v) for v in row] for row in A]
    b = [F(v) for v in b]
    c = [F(v) for v in c]
    rel = list(rel)
    for i in range(m):
        if b[i] < 0:
            A[i] = [-v for v in A[i]]
            b[i] = -b[i]
            rel[i] = {"<=": ">=", ">=": "<=", "=": "="}[rel[i]]
    slack, art, cols = {}, {}, n
    for i, r in enumerate(rel):
        if r != "=":
            slack[i] = cols
            cols += 1
    for i, r in enumerate(rel):
        if r in (">=", "="):
            art[i] = cols
            cols += 1
    tab = []
    for i in range(m):
        row = [F(0)] * (cols + 1)
        row[:n] = A[i]
        row[-1] = b[i]
        if rel[i] == "<=":
            row[slack[i]] = F(1)
        elif rel[i] == ">=":
            row[slack[i]] = F(-1)
        if i in art:
            row[art[i]] = F(1)
        tab.append(row)
    basis = [art[i] if i in art else slack[i] for i in range(m)]
    return tab, basis, cols, c, sorted(art.values())


def phase_one(tab, basis, cols, arts):
    """Проводит первую фазу: минимизирует сумму искусственных переменных W."""
    if not arts:
        return
    art_set = set(arts)
    wrow = [F(0)] * (cols + 1)
    for j in art_set:
        wrow[j] = F(-1)
    for i in range(len(basis)):
        if basis[i] in art_set:
            wrow = [a + t for a, t in zip(wrow, tab[i])]
    tab.append(wrow)
    names = var_names(cols)
    print("ФАЗА 1. Минимизируем W - сумму искусственных переменных.")
    print_tableau("Начальная симплекс-таблица:", tab, basis, names, "W")
    optimize(tab, basis, names, "W", minimize=True, phase=1)
    if tab[-1][-1] != 0:
        raise RuntimeError("Допустимых планов нет: W_min = %s > 0" % fmt(tab[-1][-1]))
    print("Фаза 1 завершена: W = 0, начальный опорный план найден.")


def solve(c, A, rel, b, sense):
    """Решает одну задачу ЛП для указанного направления: max или min."""
    print("=" * 74)
    print("F = x1 + x2 -> %s" % sense)
    print("=" * 74)
    tab, basis, cols, c, arts = build(c, A, rel, b)
    phase_one(tab, basis, cols, arts)
    if arts:
        tab.pop()
        keep = [j for j in range(cols) if j not in set(arts)]
        tab = [[row[j] for j in keep] + [row[-1]] for row in tab]
        basis = [keep.index(t) for t in basis]
        cols = len(keep)
    names = var_names(cols)
    frow = [F(0)] * (cols + 1)
    for j in range(len(c)):
        frow[j] = -c[j]
    for i in range(len(basis)):
        if frow[basis[i]] != 0:
            k = frow[basis[i]]
            frow = [a - k * t for a, t in zip(frow, tab[i])]
    tab.append(frow)
    minimize = (sense == "min")
    print()
    print("ФАЗА 2. Оптимизируем F = x1 + x2 (%s) от найденного базиса." % ("минимум" if minimize else "максимум"))
    print_tableau("Начальная симплекс-таблица (фаза 2):", tab, basis, names, "F")
    optimize(tab, basis, names, "F", minimize=minimize, phase=2)
    x = [F(0)] * cols
    for i, t in enumerate(basis):
        x[t] = tab[i][-1]
    fval = sum(cj * xj for cj, xj in zip(c, x))
    if fval != tab[-1][-1]:
        raise AssertionError("Несовпадение значения целевой функции")
    print()
    print("ОТВЕТ (%s): " % ("минимум" if minimize else "максимум")
          + ", ".join("%s = %s" % (names[j], fmt(x[j])) for j in range(len(c)))
          + ";  F = %s" % fmt(fval))
    return x[:len(c)], fval


def main():
    """Запускает решение варианта для максимизации и минимизации F."""
    c = [1, 1]
    A = [[2, 4], [-4, 2], [1, 3]]
    rel = ["<=", "<=", ">="]
    b = [16, 8, 9]
    results = {}
    for sense in ("max", "min"):
        x, f = solve(c, A, rel, b, sense)
        results[sense] = (x, f)
    print()
    print("=" * 74)
    print("ИТОГИ")
    for sense in ("max", "min"):
        x, f = results[sense]
        print("%s: x1 = %s, x2 = %s, F = %s"
              % ("Максимум" if sense == "max" else "Минимум", fmt(x[0]), fmt(x[1]), fmt(f)))


if __name__ == "__main__":
    main()
