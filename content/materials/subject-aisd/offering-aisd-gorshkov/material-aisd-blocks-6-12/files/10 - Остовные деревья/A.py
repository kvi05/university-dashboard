"""
Дан связный неориентированный граф без петель и кратных ребер. Разрешается удалять из него ребра. Требуется получить дерево. 
"""

def dfs(vertex):
    """Обходит компоненту связности и отмечает ребра остовного дерева."""
    visited[vertex] = True
    for neighbor, edge_index in graph[vertex]:
        if visited[neighbor]:
            continue
        tree_edges[edge_index] = True
        dfs(neighbor)


def add_edge(first, second, edge_index):
    graph[first].append((second, edge_index))
    graph[second].append((first, edge_index))


vertex_count, edge_count = map(int, input().split())
edges = []
graph = [[] for _ in range(vertex_count)]

for _ in range(edge_count):
    first, second = (vertex - 1 for vertex in map(int, input().split()))
    edges.append((first, second))
    edge_index = len(edges) - 1
    add_edge(first, second, edge_index)

tree_edges = [False] * edge_count
visited = [False] * vertex_count

dfs(0)

for edge_index, is_tree_edge in enumerate(tree_edges):
    if is_tree_edge:
        first, second = edges[edge_index]
        print(first + 1, second + 1)
