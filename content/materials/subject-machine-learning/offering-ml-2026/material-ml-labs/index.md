---
id: material-ml-labs
title: МЛ · Решения · Лабораторные № 1–6, вариант 2
type: completed-work
author: А. Д. Авдеев
subject: subject-machine-learning
offering: offering-ml-2026
files:
  - path: files
    kind: directory
    title: Лабораторные 1–6 · ноутбуки, скрипты, отчёты и модели
---

[Машинное обучение](../../../../subjects/subject-machine-learning.md) · [ИВТИИбд-32, 5-й семестр](../../../../offerings/offering-ml-2026.md) · [Задания](../material-ml-tasks/index.md) · [Лекции](../material-ml-lectures/index.md) · [Все файлы](files/)

Шесть работ на Python. В № 2–5 использован **вариант 2**. Для № 6 автор выбрал MNIST. В ZIP сохранены исходные папки `lr1`–`lr6` со скриптами, ноутбуками, отчётами и рабочими записями. [Исходный README](files/README.md) открывается из корня распакованного комплекта.

В комплекте есть отчёты DOCX к № 3–6. Для № 1 и 2 отдельных отчётов нет. Часть данных нужно скачать отдельно.

## Оглавление

1. **Пассажиры «Титаника».** Выборки и описательная статистика в NumPy и pandas. [Ноутбук](files/lr1/Lab01.ipynb) · [Скрипт](files/lr1/lr1.py)
2. **Таблица значений функции `y = cos(x₁ + x₂)`.** Генерация сетки 25 × 25, фильтрация строк и графики. [Скрипт](files/lr2/lr2.py) · [Исходная таблица](files/lr2/data.csv) · [После фильтрации](files/lr2/filtered.csv)
3. **Координаты по сигналам Wi-Fi.** Линейная и полиномиальная регрессия, Ridge. [Отчёт](files/lr3/Отчет3.docx) · [Скрипт](files/lr3/lr3.py) · [Степень полинома](files/lr3/Графики/poly_degree.png) · [Коэффициент регуляризации](files/lr3/Графики/ridge_alpha.png)
4. **Классификация дохода на данных Adult.** Сравнение Perceptron и MLPClassifier при разных параметрах. [Отчёт](files/lr4/Отчет4.docx) · [Скрипт](files/lr4/lab04.py) · [Результаты](files/lr4/report.txt) · [Графики](files/lr4/plots/)
5. **Кластеризация данных очистных сооружений.** KMeans, иерархическая кластеризация и DBSCAN. [Отчёт](files/lr5/Отчет5.docx) · [Скрипт](files/lr5/lab05.py) · [Результаты](files/lr5/report.txt) · [Проекции на две главные компоненты](files/lr5/plots/)
6. **Распознавание рукописных цифр MNIST.** Сравнение трёх свёрточных сетей Keras. [Отчёт](files/lr6/Отчет6.docx) · [Обучение](files/lr6/lab06.py) · [Загрузка изображений](files/lr6/mnist_data.py) · [Предсказание](files/lr6/predict.py) · [Зависимости](files/lr6/requirements.txt)

## Данные и ограничения

### Данные для воспроизведения

Пути ниже указаны по исходникам от корня [папки с работами](files/). В № 3–5 данные в комплекте лежат в подпапках «Датасет». Скрипты ожидают их по другим путям.

- № 1 — [titanic_train.csv](files/lr1/titanic_train.csv) при работе из папки `lr1`.
- № 2 — обе таблицы создаёт сам скрипт.
- № 3 — [скачать UJIIndoorLoc из UCI в ZIP](https://archive.ics.uci.edu/static/public/310/ujiindoorloc.zip). Обе таблицы в архиве совпадают с использованными в решении. Скопируйте `trainingData.csv` и `validationData.csv` из папки `UJIndoorLoc` рядом с `lr3.py`. В [папке с данными](files/lr3/Датасет/) сохранены проверочная выборка, описание и ссылка на скачивание.
- № 4 — [файлы Adult](files/lr4/Датасет/) из [UCI](https://archive.ics.uci.edu/dataset/2/adult). Пути в программе — `lr4/adult/adult.data` и `lr4/adult/adult.test`.
- № 5 — [файлы Water Treatment Plant](files/lr5/Датасет/) из [UCI](https://archive.ics.uci.edu/dataset/106/water+treatment+plant). Путь в программе — `lr5/water_treatment_plant/water-treatment.data`.
- № 6 — [MNIST](https://www.tensorflow.org/datasets/catalog/mnist). Для повторного обучения с этим загрузчиком нужен список файлов `lr6/mnist.ndjson`. Срок действия исходных ссылок истёк. В [папке с данными](files/lr6/Датасет/) есть пояснение автора и ссылка на набор изображений. Сам список с действующими ссылками в комплекте отсутствует.

### Модели для проверки

Для № 6 приложены [три изображения цифры 5](files/lr6/images/) и три сохранённые модели — [первая](files/lr6/Мои%20обученные%20модели%20с%20разными%20параметрами/mnist_cnn_1.keras), [вторая](files/lr6/Мои%20обученные%20модели%20с%20разными%20параметрами/mnist_cnn_2.keras) и [третья](files/lr6/Мои%20обученные%20модели%20с%20разными%20параметрами/mnist_cnn_3.keras). В `predict.py` используется имя `mnist_cnn.keras` без номера в папке `lr6`. Оно отличается от имён в комплекте.

## Сдача

[Что приложить к каждой работе в GitHub](../../../../offerings/offering-ml-2026.md#что-положить-в-github) · [Как проходил зачёт](../../../../offerings/offering-ml-2026.md#зачёт)
