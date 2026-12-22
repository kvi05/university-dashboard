"""
Дан неориентированный граф. Над ним в заданном порядке производят операции:
cut — удалить ребро, ask — проверить связность двух вершин.
После всех cut ребер нет. Требуется ответить на все ask.
"""


class DisjointSetUnion:
    def __init__(self, size):
        # Каждая вершина сначала является отдельной компонентой.
        self.parent = list(range(size))
        self.group_size = [1] * size

    def find(self, vertex):
        # Сжатие пути ускоряет последующие поиски корня.
        if self.parent[vertex] != vertex:
            self.parent[vertex] = self.find(self.parent[vertex])
        return self.parent[vertex]

    def union(self, first, second):
        first_root = self.find(first)
        second_root = self.find(second)
        if first_root == second_root:
            return

        # Меньшую компоненту присоединяем к большей.
        if self.group_size[first_root] < self.group_size[second_root]:
            first_root, second_root = second_root, first_root
        self.parent[second_root] = first_root
        self.group_size[first_root] += self.group_size[second_root]

    def connected(self, first, second):
        return self.find(first) == self.find(second)


with open("input.txt") as f:
    lines = f.read().splitlines()

vertex_count, edge_count, operation_count = map(int, lines[0].split())
dsu = DisjointSetUnion(vertex_count)

answers = []
# Обратный порядок превращает удаление ребра в добавление ребра.
for line in reversed(lines[edge_count + 1:edge_count + operation_count + 1]):
    operation, first, second = line.split()
    first = int(first) - 1
    second = int(second) - 1

    if operation == "ask":
        answers.append("YES" if dsu.connected(first, second) else "NO")
    else if operation == "cut":
        dsu.union(first, second)

print(*reversed(answers), sep="\n")
