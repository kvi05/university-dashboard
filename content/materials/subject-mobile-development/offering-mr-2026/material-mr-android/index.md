---
id: material-mr-android
title: МР · Решения · Пять приложений для Android на Kotlin
type: completed-work
author: А. Д. Авдеев
subject: subject-mobile-development
offering: offering-mr-2026
teachers: [teacher-lapshov-yu-a]
files:
  - path: files
    kind: directory
    title: Лабораторные 1–5 · проекты и два отчёта
---

[Мобильная разработка](../../../../subjects/subject-mobile-development.md) · [ИВТИИбд-32, 5-й семестр](../../../../offerings/offering-mr-2026.md) · [Задания](../material-mr-tasks/index.md) · [Все файлы](files/)

Пять отдельных Android-проектов на Kotlin с Jetpack Compose. Отчёты есть только для № 1 и 2. Для № 3–5 удобно начать с файла экрана и перейти к логике приложения. Решения № 6 в комплекте нет.

## Оглавление

### Приложения

1. **Калькулятор.** Четыре арифметические операции, проверка ввода и деления на ноль. [Экран](files/lab1/MySuperCalc-master/app/src/main/java/com/example/mysupercalc/MainActivity.kt) · [Вычисления](files/lab1/MySuperCalc-master/app/src/main/java/com/example/mysupercalc/Calculator.kt) · [Тесты](files/lab1/MySuperCalc-master/app/src/test/java/com/example/mysupercalc/CalculatorTest.kt) · [Отчёт](files/lab1/Отчет.docx)
2. **Выбор из списка.** Выделение и сброс элементов, показ выбранного в Snackbar и смена разметки при повороте экрана. [Экран](files/lab2/ListsSample-master/app/src/main/java/com/example/listssample/MainActivity.kt) · [Проверки экрана](files/lab2/ListsSample-master/app/src/androidTest/java/com/example/listssample/ListsScreenTest.kt) · [Отчёт](files/lab2/Отчет.docx)
3. **График функции.** Выбор границ интервала и построение графика y = x³/2. [Экран](files/lab3/GraphicBuilder-master/app/src/main/java/com/example/graphicbuilder/MainActivity.kt) · [Диапазон и функция](files/lab3/GraphicBuilder-master/app/src/main/java/com/example/graphicbuilder/GraphRange.kt) · [Тесты](files/lab3/GraphicBuilder-master/app/src/test/java/com/example/graphicbuilder/GraphRangeTest.kt)
4. **Игра «Слова».** Нужно собрать слово по буквам на меняющемся поле. Ошибка завершает раунд. [Экран](files/lab4/AnimSample_Lab4-master/app/src/main/java/com/example/animsample/MainActivity.kt) · [Правила](files/lab4/AnimSample_Lab4-master/app/src/main/java/com/example/animsample/WordGame.kt) · [Проверки логики](files/lab4/AnimSample_Lab4-master/app/src/test/java/com/example/animsample/WordGameTest.kt) · [Проверки экрана](files/lab4/AnimSample_Lab4-master/app/src/androidTest/java/com/example/animsample/WordGameScreenTest.kt)
5. **Таблица рекордов.** Хранение имён и результатов в Room, сортировка по убыванию счёта и выбор лучших записей. [Экран](files/lab5/RecordsListSample-master/app/src/main/java/com/example/recordslistsample/MainActivity.kt) · [База данных](files/lab5/RecordsListSample-master/app/src/main/java/com/example/recordslistsample/AppDatabase.kt) · [Запросы](files/lab5/RecordsListSample-master/app/src/main/java/com/example/recordslistsample/GameResultDao.kt) · [Репозиторий](files/lab5/RecordsListSample-master/app/src/main/java/com/example/recordslistsample/GameRepository.kt)

## Данные и ограничения

В каждой папке `lab1`–`lab5` есть свой проект с модулем `app`, ресурсами и конфигурацией Gradle. В [разделе файлов](files/) нажмите ZIP рядом с нужной папкой, чтобы скачать одну лабораторную с её проектом и отчётом, если он есть. Вверху страницы можно скачать все пять работ вместе. Версию Gradle можно найти в `gradle/wrapper/gradle-wrapper.properties` каждого проекта. Локальные настройки SDK и рабочие папки среды разработки исключены.

В № 5 пример показывает таблицу рекордов. В [условии № 5](../material-mr-tasks/files/Задания/Lab5_MobDev.docx) также требуется сохранять дату, время начала и длительность каждой игры. Перед сдачей сверьте состав статистики со своим вариантом.

## Сдача

[Как подготовить разбор кода](../../../../offerings/offering-mr-2026.md#как-разобрать-свой-код-перед-защитой) · [Вопросы к экзамену](../../../../offerings/offering-mr-2026.md#экзамен)
