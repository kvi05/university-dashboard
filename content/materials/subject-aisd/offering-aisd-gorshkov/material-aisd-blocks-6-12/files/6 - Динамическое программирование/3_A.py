"""
На столе лежит кучка из N спичек. Двое играют в такую игру. За один ход разрешается взять из кучки одну, две или три спички, так чтобы оставшееся количество спичек не было простым числом (Например, можно оставить в кучке 1 или 4 спички, но нельзя оставить 2 или 3). Выигрывает тот, кто забирает последнюю спичку. Требуется определить, кто из игроков имеет выигрышную стратегию.
Входные данные

Вводится одно число N (1<=N<=10000).
Выходные данные

Выведите число 1, если выигрышую стратегию имеет начинающий игрок, или число 2, если выигрышную стратегию имеет второй игрок.
Примеры
Входные данные

1

Выходные данные

1
"""

import sys


# Алгоритм: решето Эратосфена для простых чисел и динамическое программирование игры.
# Позиция выигрышная, если есть разрешенный ход в проигрышную позицию.
match_count = int(sys.stdin.buffer.read())
is_prime = [True] * (match_count + 1)
is_prime[0] = False
if match_count >= 1:
    is_prime[1] = False

for candidate in range(2, int(match_count**0.5) + 1):
    if is_prime[candidate]:
        for composite in range(candidate * candidate, match_count + 1, candidate):
            is_prime[composite] = False

is_winning_position = [False] * (match_count + 1)
for remaining_matches in range(match_count + 1):
    for matches_to_take in range(1, 4):
        if matches_to_take > remaining_matches:
            continue
        remaining_after_move = remaining_matches - matches_to_take
        if (
            not is_prime[remaining_after_move]
            and not is_winning_position[remaining_after_move]
        ):
            is_winning_position[remaining_matches] = True
            break

sys.stdout.write("1" if is_winning_position[match_count] else "2")
