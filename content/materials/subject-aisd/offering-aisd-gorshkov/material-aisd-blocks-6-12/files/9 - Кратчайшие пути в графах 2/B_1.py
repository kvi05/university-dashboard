"""
 В ориентированном взвешенном графе вершины пронумерованы числами от 1 до N. Если i < j, то существует ребро из вершины i в вершину j, вес которого определяется по формуле:

    w(i,j) = (179∙i+719∙j) mod 1000 – 500

Определите вес кратчайшего пути, ведущего из вершины 1 в вершину N.
Входные данные

Входной файл INPUT.TXT содержит целое число N (2 ≤ N ≤ 104).
Выходные данные

В выходной файл OUTPUT.TXT выведите единственное целое число – вес кратчайшего пути из вершины 1 в вершину N в описанном графе.
Примеры
№	INPUT.TXT	OUTPUT.TXT
1:
  2
  117

2:
  3
  -164
"""


n = int(input())
infinity = 10**18
distances = [infinity] * (n + 1)
distances[1] = 0

size = 1
while size < 1000:
    size *= 2
tree = [infinity] * (2 * size)


def update(residue, value):
    # Для остатка храним минимум dist[i] + (179*i mod 1000).
    position = size + residue
    if value >= tree[position]:
        return
    tree[position] = value
    position //= 2
    while position:
        tree[position] = min(tree[2 * position], tree[2 * position + 1])
        position //= 2


def range_min(left, right):
    # Минимум на полуинтервале остатков сегментного дерева.
    result = infinity
    left += size
    right += size
    while left < right:
        if left & 1:
            result = min(result, tree[left])
            left += 1
        if right & 1:
            right -= 1
            result = min(result, tree[right])
        left //= 2
        right //= 2
    return result


first_residue = (179 * 1) % 1000
update(first_residue, first_residue)
# Вершины идут по возрастанию, поэтому все ребра ведут только вперед:
# расстояние до каждой вершины вычисляется из уже обработанных вершин.
for vertex in range(2, n + 1):
    residue = (719 * vertex) % 1000
    # Разбиваем остатки по модулю на случаи без перехода через 1000 и с ним.
    split = 1000 - residue
    best = range_min(0, split) + residue
    wrapped = range_min(split, 1000)
    if wrapped != infinity:
        best = min(best, wrapped + residue - 1000)
    distances[vertex] = best - 500
    source_residue = (179 * vertex) % 1000
    update(source_residue, distances[vertex] + source_residue)

print(distances[n])
