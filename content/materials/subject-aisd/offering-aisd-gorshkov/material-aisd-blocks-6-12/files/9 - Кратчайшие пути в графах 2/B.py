"""
Дан ориентированный невзвешенный граф своей матрицей смежности. Требуется определить: есть ли в нем цикл?

Входные данные:
- Первая строка: N – число вершин (3 ≤ N ≤ 50)
- Далее N строк по N чисел (0 или 1) – матрица смежности
- j-е число в i-й строке = 1 ⇔ есть ребро i → j
- На диагонали гарантированно нули

Выходные данные:
- "Yes" если есть цикл, "No" иначе
"""

def has_cycle_dfs(graph, vertex, state):
    """
    DFS с тремя состояниями:
    0 = не посещена (white)
    1 = в процессе посещения (gray) — в стеке рекурсии
    2 = полностью обработана (black)
    Возвращает True, если найден цикл.
    """
    state[vertex] = 1  # gray
    for neighbor in range(len(graph)):
        if graph[vertex][neighbor] == 1:
            if state[neighbor] == 1:  # back edge → цикл
                return True
            elif state[neighbor] == 0:
                if has_cycle_dfs(graph, neighbor, state):
                    return True
    state[vertex] = 2  # black
    return False


def main():
    with open('input.txt', 'r') as inf:
        n = int(inf.readline())
        graph = [list(map(int, inf.readline().split())) for _ in range(n)]

    state = [0] * n  # 0=white, 1=gray, 2=black
    cycle_found = False

    for v in range(n):
        if state[v] == 0:
            if has_cycle_dfs(graph, v, state):
                cycle_found = True
                break

    with open('output.txt', 'w') as outf:
        outf.write('Yes' if cycle_found else 'No')


if __name__ == '__main__':
    main()
    