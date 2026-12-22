"""
Реализуйте структуру данных для эффективного вычисления сумм подряд идущих элементов массива.

Входные данные

В первой строке вводится одно натуральное число N (1 ≤ N ≤ 100000) — количество чисел в массиве.

Во второй строке вводятся N чисел от 1 до 100000 — элементы массива.

В третьей строке вводится одно натуральное число K (1 ≤ K ≤ 30000) — количество запросов на вычисление суммы.

В следующих K строках вводится по два числа — номера левого и правого элементов отрезка массива (считается, что элементы массива нумеруются с единицы).'

Выходные данные

Для каждого запроса выведите сумму чисел соответствующего участка массива. Числа выводите в одну строку через пробел.

Примеры
Входные данные

5
4 4 8 7 8
2
1 2
1 3

Выходные данные

8 16
"""

#include <vector>
#include <iostream>
#include <cstdint>
#include <algorithm>

using std::vector;

void build_segment_tree(
    const vector<uint32_t>& values,
    vector<uint64_t>& tree,
    size_t node,
    size_t segment_left,
    size_t segment_right
) {
    if (segment_left != segment_right) {
        size_t middle = (segment_left + segment_right) / 2;
        size_t left_child = 2 * node + 1;
        size_t right_child = 2 * node + 2;
        build_segment_tree(values, tree, left_child, segment_left, middle);
        build_segment_tree(values, tree, right_child, middle + 1, segment_right);
        tree[node] = tree[left_child] + tree[right_child];
    } else {
        tree[node] = values[segment_left];
    }
}

uint64_t query_sum(
    const vector<uint64_t>& tree,
    size_t node,
    size_t segment_left,
    size_t segment_right,
    size_t query_left,
    size_t query_right
) {
    if (query_left > query_right) {
        return 0;
    }

    if (segment_left == query_left && segment_right == query_right) {
        return tree[node];
    }

    size_t middle = (segment_left + segment_right) / 2;
    size_t left_child = 2 * node + 1;
    size_t right_child = 2 * node + 2;

    // Перед рекурсией ограничиваем запрос границами дочернего отрезка.
    return query_sum(
               tree, left_child, segment_left, middle,
               query_left, std::min(query_right, middle)
           )
        + query_sum(
               tree, right_child, middle + 1, segment_right,
               std::max(query_left, middle + 1), query_right
          );
}

int main() {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);
    
    uint32_t length = 0;
    std::cin >> length;
    vector<uint32_t> values(length);
    for (size_t index = 0; index < length; ++index) {
        std::cin >> values[index];
    }

    vector<uint64_t> tree(4 * length);
    build_segment_tree(values, tree, 0, 0, length - 1);

    size_t query_count = 0;
    std::cin >> query_count;
    while (query_count--) {
        size_t left, right;
        std::cin >> left >> right;
        // Переводим границы из нумерации с единицы во внутренние индексы с нуля.
        std::cout << query_sum(tree, 0, 0, length - 1, --left, --right) << ' ';
    }
    std::cout.flush();
}