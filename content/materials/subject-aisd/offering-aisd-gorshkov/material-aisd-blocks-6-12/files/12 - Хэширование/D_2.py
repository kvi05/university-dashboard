def build_suffix_array(text: str):
    """
    Строит суффиксный массив для строки text.
    Возвращает список индексов начала суффиксов в лексикографическом порядке.
    Используется алгоритм удвоения блоков и сортировки по парам рангов.
    """
    n = len(text)
    # Начальные ранги задают порядок одиночных символов.
    rank = [ord(character) for character in text]
    suffixes = list(range(n))
    block_length = 1
 
    while block_length < n:
        # Сортируем блоки по рангам их половин; отсутствующая половина меньше любой.
        suffixes.sort(
            key=lambda index: (
                rank[index],
                rank[index + block_length]
                if index + block_length < n
                else -1,
            )
        )
 
        # Суффиксы с одинаковыми парами рангов получают один новый ранг.
        new_rank = [0] * n
        current_rank = 0
        new_rank[suffixes[0]] = current_rank
        for position in range(1, n):
            previous = suffixes[position - 1]
            current = suffixes[position]
            previous_key = (
                rank[previous],
                rank[previous + block_length]
                if previous + block_length < n
                else -1,
            )
            current_key = (
                rank[current],
                rank[current + block_length]
                if current + block_length < n
                else -1,
            )
            if previous_key != current_key:
                current_rank += 1
            new_rank[current] = current_rank
        rank = new_rank
 
        # Уникальные ранги означают, что порядок суффиксов уже определён.
        if current_rank == n - 1:
            break
        block_length <<= 1
 
    return suffixes
 
 
def solve() -> None:
    # Читаем строку, сохраняя возможные пробелы по краям.
    with open('INPUT.TXT', 'r', encoding='utf-8') as f:
        s = f.readline().rstrip('\n')
 
    # Для пустой строки предусмотрен отдельный формат ответа.
    if not s:
        with open('OUTPUT.TXT', 'w', encoding='utf-8') as f:
            f.write('1\n\n')
        return
 
    n = len(s)
    doubled_text = s + s
 
    # Суффиксы удвоенной строки задают порядок циклических сдвигов.
    suffixes = build_suffix_array(doubled_text)
 
    # Оставляем только начала, относящиеся к исходной строке.
    starts = [index for index in suffixes if index < n]
 
    # Позиция исходной строки среди сдвигов (нумерация начинается с единицы).
    position = starts.index(0) + 1
 
    # Последний столбец: символ перед началом каждого циклического сдвига.
    last_column = ''.join(s[(start - 1) % n] for start in starts)
 
    # Записываем позицию исходной строки и последний столбец преобразования.
    with open('OUTPUT.TXT', 'w', encoding='utf-8') as f:
        f.write(str(position) + '\n')
        f.write(last_column + '\n')
 
 
if __name__ == '__main__':
    solve()