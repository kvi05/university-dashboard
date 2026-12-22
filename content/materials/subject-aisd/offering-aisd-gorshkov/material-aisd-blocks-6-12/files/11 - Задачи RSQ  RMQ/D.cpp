"""
Реализуйте эффективную структуру данных, позволяющую изменять элементы массива и вычислять суммы нескольких подряд идущих элементов.

Входные данные

В первой строке вводится одно натуральное число N (1 ≤ N ≤ 100000) — количество чисел в массиве.

Во второй строке вводятся N чисел от 0 до 100000 — элементы массива.

В третьей строке вводится одно натуральное число M (1 ≤ M ≤ 30000) — количество запросов.

Каждая из следующих M строк представляет собой описание запроса. Сначала вводится одна буква, кодирующая вид запроса (s — вычислить сумму, u — обновить значение элемента).

Следом за s вводятся два числа — номера левой и правой границы отрезка.

Следом за u вводятся два числа — номер элемента и его новое значение.

Выходные данные

Для каждого запроса s выведите результат. Все числа выводите в одну строку через пробел.

Примеры
Входные данные

10
613 263 312 670 216 142 976 355 488 370
10
s 2 7
s 4 8
u 7 969
u 1 558
s 2 7
u 2 731
s 4 9
s 1 3
u 8 76
u 5 377

Выходные данные

2579 2359 2572 2840 1601 

"""

#include <iostream>
#include <algorithm>
#include <cstdint>
#include <string>


struct Tree {
    int64_t sum = 0;
    Tree* left_child = nullptr;
    Tree* right_child = nullptr;
    int segment_left = 0;
    int segment_right = 0;

    Tree(int left, int right) : segment_left(left), segment_right(right) {
        if (segment_left + 1 < segment_right) {
            int middle = (segment_left + segment_right) / 2;
            left_child = new Tree(segment_left, middle);
            right_child = new Tree(middle, segment_right);
        }
    }

    // Добавляет начальное значение во все отрезки, содержащие его индекс.
    void add(int index, int64_t value) {
        sum += value;
        if (left_child != nullptr) {
            if (index < left_child->segment_right) {
                left_child->add(index, value);
            } else {
                right_child->add(index, value);
            }
        }
    }

    // Заменяет значение и пересчитывает суммы на пути к корню.
    void update(int index, int64_t value) {
        if (segment_left + 1 == segment_right) {
            sum = value;
            return;
        }

        if (index < left_child->segment_right) {
            left_child->update(index, value);
        } else {
            right_child->update(index, value);
        }
        sum = left_child->sum + right_child->sum;
    }

    // Возвращает сумму на полуинтервале [query_left, query_right).
    int64_t get_sum(int query_left, int query_right) {
        if (query_left <= segment_left && segment_right <= query_right) {
            return sum;
        }
        if (std::max(query_left, segment_left) >= std::min(query_right, segment_right)) {
            return 0;
        }
        return left_child->get_sum(query_left, query_right)
            + right_child->get_sum(query_left, query_right);
    }
};

int main() {
    std::ios_base::sync_with_stdio(false);
    std::cin.tie(NULL);
    int length = 0;
    int query_count = 0;
    int value = 0;
    int query_left = 0;
    int query_right = 0;
    std::cin >> length;
    Tree* tree = new Tree(1, length + 1);
    for (int index = 1; index <= length; ++index) {
        std::cin >> value;
        tree->add(index, value);
    }
    std::cin >> query_count;
    std::string command;
    for (int query = 0; query < query_count; ++query) {
        std::cin >> command;
        if (command == "u") {
            std::cin >> query_left >> value;
            tree->update(query_left, value);
        } else if (command == "s") {
            std::cin >> query_left >> query_right;
            // Преобразуем включительную правую границу в полуинтервал.
            std::cout << tree->get_sum(query_left, query_right + 1) << ' ';
        }
    }
    return 0;
}