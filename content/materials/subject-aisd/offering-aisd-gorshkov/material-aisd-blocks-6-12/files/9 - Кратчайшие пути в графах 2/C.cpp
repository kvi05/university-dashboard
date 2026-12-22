#include <iostream>
#include <limits>
#include <vector>

using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n;
    cin >> n;

    vector<vector<long long>> distances(n, vector<long long>(n));
    vector<vector<int>> next_vertex(n, vector<int>(n));

    for (int i = 0; i < n; ++i) {
        for (int j = 0; j < n; ++j) {
            cin >> distances[i][j];
            // Изначально кратчайший путь из i в j начинается ребром i -> j.
            next_vertex[i][j] = j;
        }
    }

    // Алгоритм Флойда—Уоршелла ищет кратчайшие расстояния между всеми парами.
    for (int middle = 0; middle < n; ++middle) {
        for (int start = 0; start < n; ++start) {
            const long long start_to_middle = distances[start][middle];
            const int first_step = next_vertex[start][middle];

            for (int finish = 0; finish < n; ++finish) {
                const long long candidate =
                    start_to_middle + distances[middle][finish];
                if (candidate < distances[start][finish]) {
                    distances[start][finish] = candidate;
                    // Сохраняем первый шаг на пути через промежуточную вершину.
                    next_vertex[start][finish] = first_step;
                }
            }
        }
    }

    // Отрицательный цикл позволяет неограниченно уменьшать длину пути.
    for (int vertex = 0; vertex < n; ++vertex) {
        if (distances[vertex][vertex] < 0) {
            cout << "No path\n";
            return 0;
        }
    }

    long long best = numeric_limits<long long>::max();
    int best_start = -1;
    int best_finish = -1;

    // Выбираем минимальное расстояние среди пар различных вершин.
    for (int start = 0; start < n; ++start) {
        for (int finish = 0; finish < n; ++finish) {
            if (start != finish && distances[start][finish] < best) {
                best = distances[start][finish];
                best_start = start;
                best_finish = finish;
            }
        }
    }

    // При n = 1 нет пары различных вершин.
    if (best_start == -1) {
        cout << "No path\n";
        return 0;
    }

    // Восстанавливаем путь, переходя по сохраненным первым шагам.
    vector<int> path = {best_start};
    int current = best_start;
    while (current != best_finish) {
        current = next_vertex[current][best_finish];
        path.push_back(current);
    }

    cout << best << ' ' << path.size() << '\n';
    for (int vertex : path) {
        cout << vertex + 1 << ' ';
    }
    cout << '\n';

    return 0;
}
