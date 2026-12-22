"""
 Требуется вычислить количество N-значных чисел в системе счисления с основанием K, таких что их запись не содержит двух подряд идущих нулей.
Входные данные

Во входном файле INPUT.TXT записаны два натуральных числа N и K в десятичной системе счисления (2 ≤ K ≤ 10; 2 ≤ N; 4 ≤ N+K ≤ 18).
Выходные данные

В выходной файл OUTPUT.TXT необходимо вывести целое число в десятичной записи – ответ на задачу.
Примеры
№	INPUT.TXT	OUTPUT.TXT
1	2 10

	90

2	4 2

	5

3	6 3

	328

"""

import sys
from pathlib import Path


# Алгоритм: динамическое программирование с двумя состояниями по последней цифре.
# Первый разряд не нулевой, поэтому в начальном состоянии считаем только цифры 1..K-1.
input_data = sys.stdin.buffer.read()
if not input_data:
    input_file = Path("INPUT.TXT")
    input_data = input_file.read_bytes() if input_file.exists() else b""

digit_count, base = map(int, input_data.split())
count_ending_in_zero = 0
count_ending_in_nonzero = base - 1

for _ in range(2, digit_count + 1):
    next_count_ending_in_zero = count_ending_in_nonzero
    next_count_ending_in_nonzero = (
        count_ending_in_zero + count_ending_in_nonzero
    ) * (base - 1)
    count_ending_in_zero = next_count_ending_in_zero
    count_ending_in_nonzero = next_count_ending_in_nonzero

sys.stdout.write(str(count_ending_in_zero + count_ending_in_nonzero))
