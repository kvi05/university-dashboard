"""
 Дан ориентированный граф, в котором могут быть кратные ребра и петли. Каждое ребро имеет вес, выражающийся целым числом (возможно, отрицательным). Гарантируется, что циклы отрицательного веса отсутствуют.

Требуется посчитать длины кратчайших путей от вершины номер 1 до всех остальных вершин.
Входные данные

В первой строке входного файла INPUT.TXT записаны целые числа N и M - количество вершин и количество ребер графа (1 ≤ N ≤ 100, 0 ≤ M ≤ 10000). В каждой из последующих M строк записана тройка чисел, описывающих ребра: начало ребра, конец ребра и вес (вес - целое число от -100 до 100).
Выходные данные

В выходной файл OUTPUT.TXT выведите N чисел - расстояния от вершины номер 1 до всех вершин графа. Если пути до соответствующей вершины не существует, вместо длины пути выведите число 30000.
Пример
№	INPUT.TXT	OUTPUT.TXT
4 5
1 2 10
2 3 10
1 3 100
3 1 -10
2 3 1

0 10 11 30000

"""


n, m = map(int, input().split())
edges = []
for _ in range(m):
    start, finish, weight = map(int, input().split())
    edges.append((start - 1, finish - 1, weight))

distances = [None] * n
distances[0] = 0
# Белламана форда допускает отрицательные веса ребер.
for _ in range(n - 1):
    changed = False
    for start, finish, weight in edges:
        if distances[start] is not None:
            candidate = distances[start] + weight
            if distances[finish] is None or candidate < distances[finish]:
                distances[finish] = candidate
                changed = True
    if not changed:
        break

# Недостижимым вершинам соответствует заданный в условии маркер 30000.
print(*(distance if distance is not None else 30000 for distance in distances))
