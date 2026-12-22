"""
Дан ориентированный полный граф, рёбрам которого приписаны некоторые веса (длины). Веса могут быть и положительные, и отрицательные, и нулевые. Нас интересует минимум длин всех возможных путей между всеми парами различных вершин этого графа. Нужно будет выяснить, существует ли этот минимум, и, если существует, вычислить его и вывести. (Минимума не существует в том случае, если в графе можно найти путь отрицательной длины, сколь угодно большой по модулю).

Входные данные

В первой строке задано число вершин n ( 1 ≤ n ≤ 200 ). Далее идёт матрица смежности графа, то есть n строк, в каждой из которых записано n чисел. j -ое число в i -ой строке матрицы смежности задает длину ребра, ведущего из i -й вершину в j -ую. Длины могут принимать любые целые значения, не превышающие по модулю 10 6 . Гарантируется, что на главной диагонали матрицы стоят нули.

Выходные данные

Если пути не существует выведите «No path». Иначе в первой строке выведите длину пути и количество вершин на пути. Во второй строке выведите путь в порядке обхода. Если правильных ответов несколько — выведите любой.

Примеры
Входные данные

3
0 -7 3
-2 0 10
2 215 0

Выходные данные

No path

Входные данные

3
0 -7 3
7 0 10
-2 215 0

Выходные данные

-9 3
3 1 2 

"""


import sys


values = list(map(int, sys.stdin.buffer.read().split()))
n = values[0]
distances = [values[1 + row * n:1 + (row + 1) * n] for row in range(n)]
next_vertex = [list(range(n)) for _ in range(n)]

# Флойд—Уоршелл находит кратчайшие расстояния между всеми парами вершин.
for middle in range(n):
    middle_distances = distances[middle]
    for start in range(n):
        start_distances = distances[start]
        start_to_middle = start_distances[middle]
        start_next = next_vertex[start]
        first_step = start_next[middle]
        for finish in range(n):
            candidate = start_to_middle + middle_distances[finish]
            if candidate < start_distances[finish]:
                start_distances[finish] = candidate
                start_next[finish] = first_step

if any(distances[vertex][vertex] < 0 for vertex in range(n)):
    # Отрицательный цикл позволяет уменьшать длину пути без ограничений.
    print("No path")
else:
    best = None
    best_pair = None
    for start in range(n):
        for finish in range(n):
            if start != finish and (best is None or distances[start][finish] < best):
                best = distances[start][finish]
                best_pair = (start, finish)

    if best_pair is None:
        print("No path")
    else:
        start, finish = best_pair
        # next_vertex хранит следующий шаг для восстановления кратчайшего пути.
        path = [start]
        while start != finish:
            start = next_vertex[start][finish]
            path.append(start)
        print(best, len(path))
        print(*(vertex + 1 for vertex in path))

