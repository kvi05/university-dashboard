def gcd_extended(a, b):
    """
    Возвращает кортеж (g, x, y), такой что a*x + b*y = g = gcd(a, b)
    """
    if b == 0:
        return a, 1, 0
    g, x1, y1 = gcd_extended(b, a % b)
    # Пересчитываем коэффициенты для текущего шага алгоритма.
    x = y1
    y = x1 - (a // b) * y1
    return g, x, y
 
def main():
    # Читаем число и модуль из входного файла.
    with open('INPUT.TXT', 'r') as f:
        data = f.read().strip().split()
        a = int(data[0])
        m = int(data[1])
 
    # Обратный элемент существует тогда и только тогда, когда gcd(a, m) = 1.
    if a == 0:
        result = "No solution"
    else:
        gcd_value, coefficient, _ = gcd_extended(a, m)
        if gcd_value != 1:
            result = "No solution"
        else:
            # Коэффициент при a — обратный элемент; приводим его к диапазону [0, m).
            result = str(coefficient % m)
 
    # Записываем ответ в выходной файл.
    with open('OUTPUT.TXT', 'w') as f:
        f.write(result)
 
if __name__ == "__main__":
    main()