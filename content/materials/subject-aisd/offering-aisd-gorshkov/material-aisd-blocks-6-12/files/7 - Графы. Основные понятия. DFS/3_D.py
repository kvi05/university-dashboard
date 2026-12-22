"""
Дан ориентированный простой граф, содержащий N вершин и M рёбер. Вершины графа нумеруются от 0 до N - 1.

Определите количество компонент сильной связности этого графа.

Входные данные

Первая строка содержит целые числа N и M (1 ≤ N ≤ 103, 0 ≤ M ≤ 104) — соответственно число вершин и рёбер графа.

Следующие M строк описывают рёбра графа и содержат пары целых чисел Ai, Bi (0 ≤ Ai, Bi ≤ N - 1) — номера начальной и конечной вершин i-го ребра.

Выходные данные

Выведите одно целое число — количество компонент сильной связности графа.

Примеры

Входные данные

7 10
0 1
0 3
1 2
1 4
2 0
3 4
4 5
4 6
5 6
6 3

Выходные данные

2

Входные данные

5 5
2 3
4 2
2 1
0 1
3 4

Выходные данные

3

Входные данные

5 7
3 0
4 3
1 4
0 1
2 1
2 4
4 2

Выходные данные

1

"""


from collections import deque

n, m = map(int, input().split())
graph = [[] for _ in range(n)]
reverse_graph = [[] for _ in range(n)]
for _ in range(m):
    u, v = map(int, input().split())
    graph[u].append(v)
    reverse_graph[v].append(u)

visited = [False] * n
order = []

for vertex in range(n):
    if not visited[vertex]:
        # DFS
        visited[vertex] = True
        stack = deque([(vertex, iter(graph[vertex]))])
        while stack:
            current, neighbors = stack[-1]
            try:
                neighbor = next(neighbors)
            except StopIteration:
                stack.pop()
                order.append(current)
                continue
            if not visited[neighbor]:
                visited[neighbor] = True
                stack.append((neighbor, iter(graph[neighbor])))

visited = [False] * n
components = 0

for vertex in reversed(order):
    if not visited[vertex]:
        # DFS
        components += 1
        visited[vertex] = True
        stack = deque([vertex])
        while stack:
            current = stack.pop()
            for neighbor in reverse_graph[current]:
                if not visited[neighbor]:
                    visited[neighbor] = True
                    stack.append(neighbor)

print(components)

