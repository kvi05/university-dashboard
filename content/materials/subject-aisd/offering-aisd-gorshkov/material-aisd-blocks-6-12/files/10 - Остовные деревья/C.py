"""


В неориентированный взвешенный граф добавляют ребра. Напишите программу, которая в некоторые моменты находит сумму весов ребер в компоненте связности.
Входные данные

В первой строке записано два числа n и m (1≤n,m≤106) - количество вершин в графе и количество производимых добавлений и запросов. Далее следует m строк с описанием добавления или запроса. Каждая строка состоит из двух или четырех чисел. Первое из чисел обозначает код операции. Если первое число 1, то за ним следует еще три числа x, y, w. Это означает, что в граф добавляется ребро из вершины x в вершину y веса w. (1≤x<y≤n, 1≤w≤103). Кратные ребра допустимы. Если первое число 2, то за ним следует ровно одно число x. Это означает, что необходимо ответить на вопрос, какова сумма ребер в компоненте связности, которой принадлежит вершина x (1≤x≤n).
Выходные данные

Для каждой операции с кодом 2 выведите ответ на поставленную задачу. Ответ на каждый запрос выводите на отдельной строке.

"""


import sys


class DisjointSetUnion:
    def __init__(self, size):
        self.parent = list(range(size))
        self.group_size = [1] * size
        self.component_weight = [0] * size

    def find(self, vertex):
        if self.parent[vertex] != vertex:
            self.parent[vertex] = self.find(self.parent[vertex])
        return self.parent[vertex]

    def union(self, first, second, weight):
        first_root = self.find(first)
        second_root = self.find(second)

        if first_root == second_root:
            self.component_weight[first_root] += weight
            return

        if self.group_size[first_root] < self.group_size[second_root]:
            first_root, second_root = second_root, first_root

        self.parent[second_root] = first_root
        self.group_size[first_root] += self.group_size[second_root]
        self.component_weight[first_root] = (
            self.component_weight[first_root]
            + self.component_weight[second_root]
            + weight
        )


input_data = sys.stdin.buffer.read()
if not input_data:
    with open("input.txt", "rb") as input_file:
        input_data = input_file.read()

values = iter(map(int, input_data.split()))
vertex_count = next(values)
operation_count = next(values)
dsu = DisjointSetUnion(vertex_count)
answers = []

for _ in range(operation_count):
    operation = next(values)
    if operation == 1:
        first = next(values) - 1
        second = next(values) - 1
        weight = next(values)
        dsu.union(first, second, weight)
    else:
        vertex = next(values) - 1
        answers.append(str(dsu.component_weight[dsu.find(vertex)]))

print(*answers, sep="\n")