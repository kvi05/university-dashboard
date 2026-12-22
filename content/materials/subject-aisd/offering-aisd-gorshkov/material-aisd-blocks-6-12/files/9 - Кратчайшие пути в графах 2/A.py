"""
 Вам дано описание дорожной сети страны. Ваша задача – найти среднюю длину кратчайшего пути между двумя городами. Средней длиной называется отношение суммы по всем парам городов (a, b) длин кратчайших путей la,b из города a в город b к числу таких пар. Здесь a и b – различные натуральные числа в диапазоне от 1 до N, где N – общее число городов в стране. Следует учитывать только такие пары городов, между которыми есть кратчайший путь.

Входные данные

Сеть дорог задана во входном файле следующим образом: первая строка содержит числа N и K (1≤N≤100,1≤K≤N(N−1)), где К – количество дорог. Каждая из следующих K строк содержит описание дороги с односторонним движением – три целых числа ai, bi и li (1≤ai,bi≤N, 1≤li≤1000). Это означает, что имеется дорога длины li, которая ведет из города ai в город bi.

Выходные данные

Вы должны вывести в выходной файл единственное вещественное число – среднее расстояние между городами. Расстояние должно быть выведено с 6 знаками после десятичной точки.

Примеры
Входные данные

6 4
1 2 7
3 4 8
4 5 1
4 3 100

Выходные данные

25.000000

"""

import heapq
import sys


def calculate_distances(graph, start_vertex):
    """Находит кратчайшие расстояния от start_vertex до остальных вершин алгоритмом Дейкстры."""
    distances = [float('inf')] * len(graph)
    distances[start_vertex] = 0
    priority_queue = [(0, start_vertex)]

    while priority_queue:
        current_distance, current_vertex = heapq.heappop(priority_queue)
        if current_distance != distances[current_vertex]:
            continue

        for neighbor, edge_weight in graph[current_vertex]:
            candidate_distance = current_distance + edge_weight
            if candidate_distance < distances[neighbor]:
                distances[neighbor] = candidate_distance
                heapq.heappush(priority_queue, (candidate_distance, neighbor))

    return distances


data = list(map(int, sys.stdin.buffer.read().split()))
vertex_count, edge_count = data[:2]
graph = [[] for _ in range(vertex_count)]

index = 2
for _ in range(edge_count):
    source, destination, weight = data[index:index + 3]
    graph[source - 1].append((destination - 1, weight))
    index += 3

total_distance = 0
reachable_pairs = 0
for source in range(vertex_count):
    distances = calculate_distances(graph, source)
    for destination, distance in enumerate(distances):
        if destination != source and distance != float('inf'):
            total_distance += distance
            reachable_pairs += 1

print(f'{total_distance / reachable_pairs:.6f}')
