"""
 Дана числовая последовательность, требуется найти длину наибольшей возрастающей подпоследовательности.
Входные данные

В первой строке входного файла INPUT.TXT записано число N - длина последовательности (1 ≤ N ≤ 1000). Во второй строке записана сама последовательность (через пробел). Числа последовательности - целые числа, не превосходящие 10000 по модулю.
Выходные данные

В выходной файл OUTPUT.TXT требуется вывести наибольшую длину возрастающей подпоследовательности.
Пример
№	INPUT.TXT	OUTPUT.TXT
1	6
    3 29 5 5 28 6
    
	3

"""

import sys
from bisect import bisect_left


# Алгоритм: patience sorting.
# Храним минимальный возможный конец подпоследовательности каждой длины.
input_values = list(map(int, sys.stdin.buffer.read().split()))
sequence_length = input_values[0]
numbers = input_values[1:sequence_length + 1]

smallest_tails = []
for number in numbers:
    position = bisect_left(smallest_tails, number)
    if position == len(smallest_tails):
        smallest_tails.append(number)
    else:
        smallest_tails[position] = number

sys.stdout.write(str(len(smallest_tails)))
