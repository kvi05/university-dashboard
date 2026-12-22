"""
Фермер решил на своем квадратном участке земли вспахать пашню квадратной формы максимальной площади, т.к. он посчитал, что именно квадратная форма пашни наиболее удобна для обработки. Но на его участке присутствуют деревья и хозяйственные постройки, которые он никуда не хочет переносить, а так же иные места, не пригодные для пашни. Для удобства он составил квадратную карту местности N×N в форме матрицы и пометил нулями непригодные для пашни зоны, в остальные зоны он поставил единицу.

Необходимо помочь фермеру определить максимальную площадь пашни.
Входные данные

В первой строке входного файла INPUT.TXT записано единственное натуральное число N (1 ≤ N ≤ 1000) – длина стороны квадратного участка фермы. Далее, следует N строк, в каждой из которых находится последовательность (без пробелов) нулей и единиц, описывающих ферму.
Выходные данные

В выходной файл OUTPUT.TXT необходимо вывести максимально возможную площадь пашни.
Пример
№	INPUT.TXT	OUTPUT.TXT
1	7
    1101101
    1111110
    1011100
    0011100
    1000010
    1100111
    1001110
    
	9

"""

import sys
from pathlib import Path


# Алгоритм: динамическое программирование для наибольшего квадрата из единиц.
# В каждой клетке храним сторону квадрата, заканчивающегося в этой клетке.
input_data = sys.stdin.buffer.read()
if not input_data:
    input_file = Path("INPUT.TXT")
    input_data = input_file.read_bytes() if input_file.exists() else b""

tokens = input_data.split()
if tokens:
    grid_size = int(tokens[0])
    land_map = [token.decode() for token in tokens[1:grid_size + 1]]

    square_sides = [[0] * grid_size for _ in range(grid_size)]
    largest_square_side = 0
    for row in range(grid_size):
        for column in range(grid_size):
            if land_map[row][column] == "1":
                if row == 0 or column == 0:
                    square_sides[row][column] = 1
                else:
                    square_sides[row][column] = 1 + min(
                        square_sides[row - 1][column],
                        square_sides[row][column - 1],
                        square_sides[row - 1][column - 1],
                    )
                largest_square_side = max(
                    largest_square_side,
                    square_sides[row][column],
                )

    sys.stdout.write(str(largest_square_side * largest_square_side))
