"""
Дан ориентированный взвешенный граф. Найдите кратчайший путь от одной заданной вершины до другой.
Входные данные

В первой строке содержатся три числа: N, S и F (1≤N≤100, 1≤S, F≤N), где N – количество вершин графа, S – начальная вершина, а F – конечная. В следующих N строках вводится по N чисел, не превосходящих 100, – матрица смежности графа, где -1 означает отсутствие ребра между вершинами, а любое неотрицательное число – присутствие ребра данного веса. На главной диагонали матрицы записаны нули.
Выходные данные

Требуется вывести последовательно все вершины одного (любого) из кратчайших путей, или одно число -1, если пути между указанными вершинами не существует. В ответе примера указано количество вершин, а не сам путь. Ваша программа должна выдавать именно путь.
Примеры
Входные данные

3 2 1
0 1 1
4 0 1
2 1 0

Выходные данные

3
"""


import heapq

n, start, finish = map(int, input().split())
start -= 1
finish -= 1
matrix = [list(map(int, input().split())) for _ in range(n)]
distances = [float("inf")] * n
distances[start] = 0
previous = [-1] * n
# Все веса неотрицательны, поэтому используем алгоритм Дейкстры.
heap = [(0, start)]

while heap:
    distance, vertex = heapq.heappop(heap)
    if distance != distances[vertex]:
        continue
    if vertex == finish:
        break
    for neighbor, weight in enumerate(matrix[vertex]):
        if weight == -1:
            continue
        candidate = distance + weight
        if candidate < distances[neighbor]:
            distances[neighbor] = candidate
            previous[neighbor] = vertex
            heapq.heappush(heap, (candidate, neighbor))

if distances[finish] == float("inf"):
    print(-1)
else:
    # По массиву предков восстанавливаем путь от финиша к старту.
    path = []
    vertex = finish
    while vertex != -1:
        path.append(vertex + 1)
        if vertex == start:
            break
        vertex = previous[vertex]
    print(*reversed(path))

