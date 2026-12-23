C = [
    [2, 6, 3, 4, 8],
    [1, 5, 6, 9, 7],
    [3, 4, 1, 6, 10],
]
A = [40, 30, 35]
B = [20, 34, 16, 10, 25]


def balance_check():
    diff = sum(A) - sum(B)
    if diff > 0:
        for row in C:
            row.append(0)
        B.append(diff)
        print(f"Задача открытая: добавлен фиктивный потребитель с потребностью {diff}")
    elif diff < 0:
        C.append([0] * len(B))
        A.append(-diff)
        print(f"Задача открытая: добавлен фиктивный поставщик с запасом {-diff}")
    else:
        print("Задача закрытая (сбалансированная): sum(A) = sum(B) =", sum(A))
    print()


def total_cost(plan):
    return sum(C[i][j] * plan[i][j] for i in range(len(A)) for j in range(len(B)))


def print_plan(plan, basis, title):
    print(title)
    print("        " + "".join(f"B{j + 1}({B[j]})".rjust(9) for j in range(len(B))))
    for i, row in enumerate(plan):
        cells = "".join(
            (f"{row[j]}*" if (i, j) in basis else f"{row[j]} ").rjust(9)
            for j in range(len(B))
        )
        print(f"A{i + 1}({A[i]}) {cells}")
    print(f"Z = {total_cost(plan)}")
    print()


def northwest_corner():
    plan = [[0] * len(B) for _ in range(len(A))]
    basis = set()
    supply, demand = A[:], B[:]
    i = j = 0
    while i < len(A) and j < len(B):
        q = min(supply[i], demand[j])
        plan[i][j] = q
        basis.add((i, j))
        supply[i] -= q
        demand[j] -= q
        if supply[i] == 0 and demand[j] == 0:
            if i < len(A) - 1:
                i += 1
                continue
            break
        if supply[i] == 0:
            i += 1
        else:
            j += 1
    return plan, basis


def fix_degeneracy(basis):
    parent = list(range(len(A) + len(B)))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for i, j in basis:
        parent[find(i)] = find(len(A) + j)
    for i in range(len(A)):
        for j in range(len(B)):
            if len(basis) == len(A) + len(B) - 1:
                break
            if (i, j) not in basis and find(i) != find(len(A) + j):
                basis.add((i, j))
                parent[find(i)] = find(len(A) + j)


def potentials(basis):
    u = [None] * len(A)
    v = [None] * len(B)
    u[0] = 0
    changed = True
    while changed:
        changed = False
        for i, j in basis:
            if u[i] is not None and v[j] is None:
                v[j] = C[i][j] - u[i]
                changed = True
            elif v[j] is not None and u[i] is None:
                u[i] = C[i][j] - v[j]
                changed = True
    return u, v


def find_cycle(entering, basis):
    adj = {}
    for i, j in basis:
        adj.setdefault(("r", i), []).append(("c", j))
        adj.setdefault(("c", j), []).append(("r", i))
    start, goal = ("r", entering[0]), ("c", entering[1])
    stack = [(start, [start])]
    while stack:
        node, path = stack.pop()
        if node == goal:
            return path
        for nxt in adj.get(node, []):
            if nxt not in path:
                stack.append((nxt, path + [nxt]))
    return None


def optimize(plan, basis, label):
    iteration = 0
    while True:
        iteration += 1
        u, v = potentials(basis)
        print(f"Итерация {iteration} ({label})")
        print(f"Потенциалы: u = {u}, v = {v}")
        deltas = {}
        best = None
        for i in range(len(A)):
            for j in range(len(B)):
                if (i, j) in basis:
                    continue
                d = C[i][j] - u[i] - v[j]
                deltas[(i, j)] = d
                if d < 0 and (best is None or d < deltas[best]):
                    best = (i, j)
        print("Оценки свободных клеток s(i,j) = c(i,j) - u(i) - v(j):")
        for (i, j), d in sorted(deltas.items()):
            mark = "  <-- вводим" if (i, j) == best else ""
            print(f"  ({i + 1},{j + 1}): {d:+d}{mark}")
        if best is None:
            print("Все оценки >= 0 => план оптимален")
            print()
            return plan, basis
        path = find_cycle(best, basis)
        cycle = [(path[-1], path[0])] + [
            (path[k], path[k + 1]) for k in range(len(path) - 1)
        ]
        cells = []
        for k, (n1, n2) in enumerate(cycle):
            if n1[0] == "r":
                cell = (n1[1], n2[1])
            else:
                cell = (n2[1], n1[1])
            cells.append((cell, "+" if k % 2 == 0 else "-"))
        minus = [cell for cell, s in cells if s == "-"]
        theta = min(plan[i][j] for i, j in minus)
        leaving = next(cell for cell in minus if plan[cell[0]][cell[1]] == theta)
        print(
            "Цикл: "
            + ", ".join(
                f"({i + 1},{j + 1}){s}" for (i, j), s in cells
            )
            + f";  theta = {theta}; выводим ({leaving[0] + 1},{leaving[1] + 1})"
        )
        for (i, j), s in cells:
            plan[i][j] += theta if s == "+" else -theta
        basis.add(best)
        basis.remove(leaving)
        print_plan(plan, basis, f"Новый план (итерация {iteration}, {label}):")


def main():
    balance_check()
    plan, basis = northwest_corner()
    fix_degeneracy(basis)
    print("Метод северо-западного угла")
    print_plan(plan, basis, "Опорный план:")
    optimize(plan, basis, "СЗУ")

    print("ОТВЕТ")
    print_plan(plan, basis, "Оптимальный план перевозок:")


if __name__ == "__main__":
    main()
