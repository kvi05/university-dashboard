number = int(input())
divisor = 2
totient = number

while divisor * divisor <= number:
    if number % divisor == 0:
        # Для каждого простого делителя применяем формулу Эйлера.
        totient -= totient // divisor
        while number % divisor == 0:
            number //= divisor
    divisor += 1

if number != 1:
    # Остаток больше единицы сам является простым делителем.
    totient -= totient // number

print(totient)
