"""
 В арифметическом выражении разрешается использовать число 1, операции сложения, умножения и скобки. Какое наименьшее количество единиц нужно использовать, чтобы получить заданное натуральное число N?
Входные данные

Входной файл INPUT.TXT содержит натуральное число N (N ≤ 5000).
Выходные данные

В выходной файл OUTPUT.TXT выведите искомое число единиц.
Пример
№	INPUT.TXT	OUTPUT.TXT
1	7

	6
Пояснение к примеру

(1 + 1 + 1) * (1 + 1) + 1 = 7 
"""

import sys
from pathlib import Path


# Алгоритм: динамическое программирование по разбиению на сумму и произведение.
# Проверяем разложения суммы и пары делителей каждого числа.
input_data = sys.stdin.buffer.read()
if not input_data:
    input_file = Path("INPUT.TXT")
    input_data = input_file.read_bytes() if input_file.exists() else b""

target_number = int(input_data.strip())

min_ones = list(range(target_number + 1))
for number in range(2, target_number + 1):
    for addend in range(1, number // 2 + 1):
        min_ones[number] = min(
            min_ones[number],
            min_ones[addend] + min_ones[number - addend],
        )

    for factor in range(2, int(number**0.5) + 1):
        if number % factor == 0:
            min_ones[number] = min(
                min_ones[number],
                min_ones[factor] + min_ones[number // factor],
            )

sys.stdout.write(str(min_ones[target_number]))
