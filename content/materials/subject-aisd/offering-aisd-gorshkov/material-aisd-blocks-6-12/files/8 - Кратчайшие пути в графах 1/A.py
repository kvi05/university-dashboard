"""
На шахматной доске N×N в клетке (x1,y1) стоит голодный шахматный конь. Он хочет попасть в клетку (x2,y2), где растет вкусная шахматная трава. Какое наименьшее количество ходов он должен для этого сделать?
Входные данные

Входной файл INPUT.TXT содержит пять чисел: N, x1, y1, x2, y2 (5 ≤ N ≤ 20, 1 ≤ x1, y1, x2, y2 ≤ N). Левая верхняя клетка доски имеет координаты (1,1), правая нижняя - (N,N).
Выходные данные

В выходной файл OUTPUT.TXT необходимо вывести наименьшее число ходов коня.
Пример
№	INPUT.TXT	OUTPUT.TXT
5
1 1
3 1

2

"""


from collections import deque

n = int(input().strip())
x1, y1 = map(int, input().split())
x2, y2 = map(int, input().split())

start = (x1 - 1, y1 - 1)
target = (x2 - 1, y2 - 1)
distances = [[-1] * n for _ in range(n)]
distances[start[0]][start[1]] = 0
# BFS обходит клетки по числу ходов, поэтому первое посещение дает минимум.
queue = deque([start])
moves = ((-2, -1), (-2, 1), (-1, -2), (-1, 2),
         (1, -2), (1, 2), (2, -1), (2, 1))

while queue:
    x, y = queue.popleft()
    if (x, y) == target:
        break
    for dx, dy in moves:
        nx, ny = x + dx, y + dy
        if 0 <= nx < n and 0 <= ny < n and distances[nx][ny] == -1:
            distances[nx][ny] = distances[x][y] + 1
            queue.append((nx, ny))

print(distances[target[0]][target[1]])
