import sys


if __name__ == "__main__":
    # Множество обеспечивает быструю проверку наличия слова.
    strings_set = set()
    results = []

    # Читаем команды до маркера конца ввода.
    for line in sys.stdin:
        line = line.strip()
        if not line or line == "#":
            break

        # Делим только по первому пробелу, чтобы сохранить слово целиком.
        parts = line.split(maxsplit=1)
        operation, word = parts[0], parts[1]

        if operation == '+':
            strings_set.add(word)
        elif operation == '?':
            results.append("YES" if word in strings_set else "NO")

    # Выводим ответы в порядке поступления запросов.
    sys.stdout.write("\n".join(results))