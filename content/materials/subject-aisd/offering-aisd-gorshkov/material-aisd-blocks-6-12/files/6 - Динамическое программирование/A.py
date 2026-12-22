"""
 Во многих старых играх с двумерной графикой можно столкнуться с подобной ситуацией. Какой-нибудь герой прыгает по платформам (или островкам), которые висят в воздухе. Он должен перебраться от одного края экрана до другого. При этом при прыжке с одной платформы на соседнюю, у героя уходит |y2-y1| единиц энергии, где y1 и y2 – высоты, на которых расположены эти платформы. Кроме того, у героя есть суперприем, который позволяет перескочить через платформу, но на это затрачивается 3*|y3-y1| единиц энергии. Конечно же, энергию следует расходовать максимально экономно.

Предположим, что вам известны координаты всех платформ в порядке от левого края до правого. Сможете ли вы найти, какое минимальное количество энергии потребуется герою, чтобы добраться с первой платформы до последней?
Входные данные

В первой строке входного файла INPUT.TXT записано количество платформ n (1 ≤ n ≤ 30000). Вторая строка содержит n натуральных чисел, не превосходящих 30000 – высоты, на которых располагаются платформы.
Выходные данные

В выходной файл OUTPUT.TXT запишите единственное число – минимальное количество энергии, которую должен потратить игрок на преодоление платформ (конечно же в предположении, что cheat-коды использовать нельзя).
Пример
№	INPUT.TXT	OUTPUT.TXT
1:
3
1 5 10

9

2:
3
1 5 2

3

"""

# Алгоритм: динамическое программирование по платформам. Для каждой платформы
# выбираем дешевый переход с одной предыдущей платформы или прыжок через одну.
import sys
from pathlib import Path


def read_input():
    input_data = sys.stdin.buffer.read()
    if input_data:
        return input_data
    input_file = Path("INPUT.TXT")
    return input_file.read_bytes() if input_file.exists() else b""


input_data = read_input()
if input_data:
    input_values = list(map(int, input_data.split()))
    platform_count = input_values[0]
    platform_heights = input_values[1:platform_count + 1]

    if platform_count == 1:
        answer = 0
    else:
        min_energy = [0] * platform_count
        min_energy[1] = abs(platform_heights[1] - platform_heights[0])
        if platform_count > 2:
            min_energy[2] = min(
                min_energy[1] + abs(platform_heights[2] - platform_heights[1]),
                3 * abs(platform_heights[2] - platform_heights[0]),
            )
        for platform_index in range(3, platform_count):
            min_energy[platform_index] = min(
                min_energy[platform_index - 1]
                + abs(platform_heights[platform_index] - platform_heights[platform_index - 1]),
                min_energy[platform_index - 2]
                + 3 * abs(platform_heights[platform_index] - platform_heights[platform_index - 2]),
            )
        answer = min_energy[platform_count - 1]

    sys.stdout.write(str(answer))
