"""
Даны два слова A и B. Определите длину их наибольшей общей подпоследовательности.

Входные данные

Первая строка содержит слово A (1 ≤ |A| ≤ 1000), состоящее из строчных латинских букв.

Вторая строка содержит слово B (1 ≤ |B| ≤ 1000), состоящее из строчных латинских букв.

Выходные данные

Выведите одно целое число — длину наибольшей общей подпоследовательности слов A и B.

Примеры

Входные данные

algorithm
logarithm

Выходные данные

7

Входные данные

information
interference

Выходные данные

5

Входные данные

java
python

Выходные данные

0
"""

import sys


# Алгоритм: динамическое программирование для наибольшей общей подпоследовательности.
# Пересчитываем строку таблицы за раз.
lines = sys.stdin.buffer.read().splitlines()
first_word = lines[0].strip()
second_word = lines[1].strip()

previous_row = [0] * (len(second_word) + 1)
for first_character in first_word:
    current_row = [0] * (len(second_word) + 1)
    for column, second_character in enumerate(second_word, 1):
        if first_character == second_character:
            current_row[column] = previous_row[column - 1] + 1
        else:
            current_row[column] = max(
                previous_row[column],
                current_row[column - 1],
            )
    previous_row = current_row

sys.stdout.write(str(previous_row[-1]))
