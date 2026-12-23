---
id: offering-ml-2026
title: Машинное обучение · ИВТИИбд-32 · осень 2026
subject: subject-machine-learning
period:
  academic_year: "2026/2027"
  term: autumn
contexts:
  - group: group-ivtiibd-22-2025
    curriculum_revision: planrev-ivt-ai-2024-r1
    placement: placement-ivt-ai-2024-s5-machine-learning
teaching:
  - id: assignment-ml-2026-lecture
    teacher: teacher-svyatov-kirill-valerevich
    activity: lecture
    groups: [group-ivtiibd-22-2025]
  - id: assignment-ml-2026-lab
    teacher: teacher-khayrullin-imil
    activity: laboratory
    groups: [group-ivtiibd-22-2025]
links:
  - url: https://github.com/ulstu/ml/tree/master/ml_course_ru
    title: Материалы курса УлГТУ
  - url: https://github.com/ulstu/ml/blob/master/ml_course_ru/assignments/ml/questions.md
    title: Вопросы к зачёту
notes:
  - id: note-ml-2026-defense
    title: Что повторить к защите работ № 4–6
    groups: [group-ivtiibd-22-2025]
    teachers: [teacher-khayrullin-imil]
    text: |
      По сообщениям студентов в ноябре, к четвёртой работе полезно уметь объяснить, зачем нужен многослойный перцептрон и чем различаются SGD, Adam и L-BFGS. На пятой просили объяснить кластеризацию и её методы. На шестой одному из студентов хватило показа обучения модели и результата распознавания. Набор вопросов мог отличаться.
---

[ИВТИИбд-32](../groups/group-ivtiibd-22-2025.md) · 5-й семестр · зачёт по [учебному плану](../curricula/curriculum-ivt-ai-2024.md)

Лекции читал [Кирилл Валерьевич Святов](../teachers/teacher-svyatov-kirill-valerevich.md), лабораторные принимал [Имиль Хайруллин](../teachers/teacher-khayrullin-imil.md).

## С чего начиналась проверка

По опыту учебной группы, первые две работы по Python и pandas были вводными. Преподаватель их отдельно не проверял, но в итоговый репозиторий нужно было включить обе. Подробные вопросы начинались с третьей работы, по регрессии. В октябре к ней просили подготовить ответы по четырём темам.

- Что показывают коэффициент детерминации R² и средняя квадратичная ошибка MSE?
- Как линейная регрессия связывает признаки и прогноз?
- Как выглядит полиномиальная функция и как влияет её степень?
- Для чего нужна регуляризация и чем различаются её виды?

## Что положить в GitHub

По уточнению преподавателя от 16 декабря, для каждой из шести работ требовались **отчёт в DOCX с листингом, отдельный исходный код и набор данных**. Публикация кода в репозитории не заменяла листинг в самом отчёте. Ссылку на репозиторий отправляли преподавателю лабораторных в личном сообщении в Telegram. При отправке указывали ФИО, учебную группу и готовность всех шести работ.

В [сохранившемся комплекте](../materials/subject-machine-learning/offering-ml-2026/material-ml-labs/index.md) нет отдельных отчётов DOCX к первым двум работам и части данных. Перед сдачей проверьте состав своего репозитория по требованиям выше.

## Зачёт

В декабре преподаватель разрешил сдать оставшиеся работы через GitHub и подтвердил возможность получить зачёт автоматом. Итоговый статус сообщали отдельно. Часть студентов в конце декабря проходила тест. Точные условия получения автомата неизвестны.

Для подготовки есть [список вопросов курса](https://github.com/ulstu/ml/blob/master/ml_course_ru/assignments/ml/questions.md). В нём, помимо тем лабораторных, встречаются деревья решений, случайный лес, метод главных компонент и устройство свёрточных сетей.

## Материалы

- [Задания № 1–6, исходные таблицы и вопросы к зачёту](../materials/subject-machine-learning/offering-ml-2026/material-ml-tasks/index.md)
- [Лекции по темам лабораторных](../materials/subject-machine-learning/offering-ml-2026/material-ml-lectures/index.md)
- [Лабораторные 1–6 · ноутбуки, скрипты, отчёты и модели](../materials/subject-machine-learning/offering-ml-2026/material-ml-labs/index.md)

[Машинное обучение](../subjects/subject-machine-learning.md)
