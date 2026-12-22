def find_min_cyclic_shift_index(text: str) -> int:
    """
    Находит начало лексикографически минимального циклического сдвига за O(n).
    """
    length = len(text)
    if length == 0:
        return 0
 
    # Удвоение позволяет сравнивать циклические сдвиги как обычные подстроки.
    doubled_text = text + text
    first_candidate, second_candidate, matched_length = 0, 1, 0
 
    # При несовпадении можно пропустить кандидатов, заведомо проигрывающих.
    while (
        first_candidate < length
        and second_candidate < length
        and matched_length < length
    ):
        first_char = doubled_text[first_candidate + matched_length]
        second_char = doubled_text[second_candidate + matched_length]
        if first_char == second_char:
            matched_length += 1
            continue
 
        if first_char < second_char:
            second_candidate += matched_length + 1
        else:
            first_candidate += matched_length + 1
 
        if first_candidate == second_candidate:
            second_candidate += 1
 
        matched_length = 0
 
    return min(first_candidate, second_candidate)
 
 
def solve() -> None:
    """Читает строку, находит минимальный сдвиг и записывает его в OUTPUT.TXT."""
    with open('INPUT.TXT', 'r', encoding='utf-8') as f:
        # Удаляем перевод строки, сохраняя возможные пробелы в самой строке.
        s = f.readline().rstrip('\n')
 
    if not s:
        result = ''
    else:
        idx = find_min_cyclic_shift_index(s)
        # Формируем сдвиг, начиная с найденного индекса.
        result = s[idx:] + s[:idx]
 
    with open('OUTPUT.TXT', 'w', encoding='utf-8') as f:
        f.write(result)
 
 
if __name__ == '__main__':
    solve()