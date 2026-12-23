---
id: offering-mr-2026
title: Мобильная разработка · ИВТИИбд-32 · осень 2026
subject: subject-mobile-development
period:
  academic_year: "2026/2027"
  term: autumn
contexts:
  - group: group-ivtiibd-22-2025
    curriculum_revision: planrev-ivt-ai-2024-r1
    placement: placement-ivt-ai-2024-s5-mobile-development
teaching:
  - id: assignment-mr-2026-lab
    teacher: teacher-lapshov-yu-a
    activity: laboratory
    groups: [group-ivtiibd-22-2025]
notes:
  - id: note-mr-2026-defense
    title: Как подготовиться к защите кода у Ю. А. Лапшова
    groups: [group-ivtiibd-22-2025]
    teachers: [teacher-lapshov-yu-a]
    text: |
      По моему опыту, Юрий Александрович спрашивает, как устроена конкретная функция приложения и почему ваш код работает именно так. Важно понимать и сам алгоритм, и конструкции языка. Перед защитой полезно выбрать действие пользователя и проследить весь путь данных до результата на экране.
---

[ИВТИИбд-32](../groups/group-ivtiibd-22-2025.md) · 5-й семестр · экзамен по [учебному плану](../curricula/curriculum-ivt-ai-2024.md)

В пяти проектах на Kotlin и Jetpack Compose можно проследить, как меняется задача приложения — от вычисления результата на одном экране до хранения таблицы рекордов в Room. К калькулятору и списку с выбором элементов приложены отчёты.

В начале семестра преподаватель дал доступ к заданиям сразу, но советовал дождаться пояснений на занятиях перед реализацией следующих работ. В сентябре студентов просили приходить со своей подгруппой.

## Как разобрать свой код перед защитой

По совету студента этой учебной группы, к защите у [Ю. А. Лапшова](../teachers/teacher-lapshov-yu-a.md) стоит подготовить разбор одной функции от нажатия кнопки до результата. Например, для пятой работы про таблицу рекордов попробуйте ответить на три вопроса.

1. Где приложение получает имя игрока и преобразует введённый счёт в число?
2. Как запись попадает из обработчика кнопки через репозиторий в базу Room?
3. Где задаётся порядок сортировки и как обновлённый список возвращается на экран?

Это вопросы для самопроверки по [исходникам пятой работы](../materials/subject-mobile-development/offering-mr-2026/material-mr-android/index.md#приложения).

## Экзамен

В [списке вопросов по Kotlin](../materials/subject-mobile-development/offering-mr-2026/material-mr-tasks/files/Вопросы%20к%20экзамену%28Kotlin%29.docx) 30 пунктов. Для повторения сопоставьте [темы с лабораторными](../materials/subject-mobile-development/offering-mr-2026/material-mr-tasks/index.md#подготовка-к-экзамену). Формат самого экзамена по этому списку определить нельзя.

## Материалы

- [Задания, примеры преподавателя и вопросы к экзамену](../materials/subject-mobile-development/offering-mr-2026/material-mr-tasks/index.md)
- [Лабораторные 1–5 · проекты и два отчёта](../materials/subject-mobile-development/offering-mr-2026/material-mr-android/index.md)

[Мобильная разработка](../subjects/subject-mobile-development.md)
