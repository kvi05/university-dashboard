"""

Напомним, что граф называется транзитивным, если всегда из того, что вершины u и v соединены ребром и вершины v и w соединены ребром следует, что вершины u и w соединены ребром.

Проверьте, что заданный неориентированный граф является транзитивным.
Входные данные

Сначала вводятся числа n ( 1≤n≤100 ) – количество вершин в графе и m ( 1≤m≤n(n−1)/2 ) – количество ребер. Затем следует m пар чисел – ребра графа.
Выходные данные

Выведите  «YES», если граф является транзитивным, и «NO» в противном случае.
Примеры
Входные данные

5 1
2 5

Выходные данные

YES

"""


n, m = map(int, input().split())
adjacency = [set() for _ in range(n)]

for _ in range(m):
    u, v = map(int, input().split())
    u -= 1
    v -= 1
    adjacency[u].add(v)
    adjacency[v].add(u)

transitive = True
# Граф транзитивен тогда и только тогда, когда соседи каждой вершины образуют треугольник.
for middle in range(n):
    neighbors = list(adjacency[middle])
    for i in range(len(neighbors)):
        for j in range(i + 1, len(neighbors)):
            if neighbors[j] not in adjacency[neighbors[i]]:
                transitive = False
                break
        if not transitive:
            break
    if not transitive:
        break

print("YES" if transitive else "NO")
