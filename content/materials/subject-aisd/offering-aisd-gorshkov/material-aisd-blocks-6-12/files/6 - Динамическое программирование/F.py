"""
Наступила тёплая погода, и Макс собрался повесить на балконе верёвку, чтобы на ней можно было сушить бельё после стирки.

Балкон Макса имеет длину W. У Макса есть N верёвок, i-я из которых имеет длину Ai. Макс может при необходимости связывать некоторые из имеющихся верёвок вместе, но не хочет их резать.

Помогите Максу узнать, получится ли у него связать бельевую верёвку, имеющую длину ровно W. Если это возможно, подскажите ему, какие из имеющихся верёвок нужно связывать.

Входные данные

Первая строка содержит целые числа W и N (1 ≤ W ≤ 105, 1 ≤ N ≤ 1000) — соответственно длину балкона и количество имеющихся верёвок.

Вторая строка содержит N целых чисел Ai (1 ≤ Ai ≤ 1000) — длины каждой из верёвок.

Выходные данные

Если из имеющихся верёвок можно связать верёвку длины W, в первой строке выведите целое число K — количество верёвок, которые нужно связать.

Во второй строке выведите K целых чисел — номера верёвок, которые нужно связать. Верёвки нумеруются от 1 до N в порядке описания во входных данных.

Если возможных ответов несколько, выведите любой.

Если верёвку длины W получить невозможно, выведите одно число -1.

Примеры

Входные данные

13 4
6 5 3 2

Выходные данные

3
4 2 1 

Входные данные

18 4
6 5 3 2

Выходные данные

-1
"""

import sys


# Алгоритм: динамическое программирование для задачи о сумме подмножеств.
# Запоминаем предыдущую достижимую сумму и индекс последней использованной верёвки.
input_values = list(map(int, sys.stdin.buffer.read().split()))
if input_values:
    target_length = input_values[0]
    rope_count = input_values[1]
    rope_lengths = input_values[2:2 + rope_count]

    reachable_length = [False] * (target_length + 1)
    previous_length = [-1] * (target_length + 1)
    last_rope_used = [-1] * (target_length + 1)
    reachable_length[0] = True

    for rope_index, rope_length in enumerate(rope_lengths):
        for current_length in range(target_length, rope_length - 1, -1):
            previous_sum = current_length - rope_length
            if not reachable_length[current_length] and reachable_length[previous_sum]:
                reachable_length[current_length] = True
                previous_length[current_length] = previous_sum
                last_rope_used[current_length] = rope_index

    if not reachable_length[target_length]:
        sys.stdout.write("-1")
    else:
        selected_ropes = []
        current_length = target_length
        while current_length != 0:
            rope_index = last_rope_used[current_length]
            selected_ropes.append(rope_index + 1)
            current_length = previous_length[current_length]

        sys.stdout.write(
            str(len(selected_ropes))
            + "\n"
            + " ".join(map(str, selected_ropes))
        )
