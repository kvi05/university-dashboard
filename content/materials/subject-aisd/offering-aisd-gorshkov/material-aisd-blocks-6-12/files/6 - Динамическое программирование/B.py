"""
Исполнитель «Калькулятор» имеет три команды:

    Прибавить 1;
    Умножить на 2;
    Умножить на 3. 

Определите, какое минимальное количество команд необходимо, чтобы из числа 1 получить число N.

Входные данные

Ввод содержит целое число N (1 ≤ N ≤ 106).

Выходные данные

Выведите одно целое число — количество команд, выполнение которых приводит к получению числа N из числа 1.

Примеры

Входные данные

1

Выходные данные

0

Входные данные

10

Выходные данные

3

Входные данные

100

Выходные данные

7
"""

import sys


# Алгоритм: динамическое программирование от 1 до N.
# Для каждого числа сравниваем переходы от предыдущего числа и его делителей.
def minimum_commands(target_number):
    min_commands = [0] * (target_number + 1)
    for number in range(2, target_number + 1):
        min_commands[number] = min_commands[number - 1] + 1
        if number % 2 == 0:
            min_commands[number] = min(
                min_commands[number],
                min_commands[number // 2] + 1,
            )
        if number % 3 == 0:
            min_commands[number] = min(
                min_commands[number],
                min_commands[number // 3] + 1,
            )
    return min_commands[target_number]


target_number = int(sys.stdin.buffer.read())
sys.stdout.write(str(minimum_commands(target_number)))
