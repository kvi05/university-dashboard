---
id: material-os-labs
title: ОС · Решения · Четыре лабораторные на C с условиями
type: completed-work
subject: subject-operating-systems
offering: offering-os-2026
files:
  - path: files
    kind: directory
    title: Условия, исходники на C и данные к четырём работам
links:
  - url: https://github.com/kvi05/OS_2026
    title: Исходный репозиторий OS_2026 · требуется доступ
---

[Операционные системы](../../../../subjects/subject-operating-systems.md) · [ИВТИИбд-22, 4-й семестр](../../../../offerings/offering-os-2026.md) · [Все файлы](files/)

Четыре лабораторные работы. В [комплекте](files/) сохранены все 39 файлов из [OS_2026](https://github.com/kvi05/OS_2026). Для скачивания здесь доступ к закрытому репозиторию не нужен. В каждой папке есть условие в DOCX и исходники на C.

## Оглавление

### 1. Командная оболочка

MyShell читает команды с клавиатуры или из файла. В руководстве описаны оба режима и встроенные команды.

[Условие](files/lab_1/ОС_%20Лабораторная%20работа%20№1.docx) · [Руководство](files/lab_1/readme) · [Оболочка](files/lab_1/myshell.с) · [Вспомогательные функции](files/lab_1/utility.c) · [Все файлы № 1](files/lab_1/)

### 2. Планирование процессора

Сравните, в каком порядке планировщик выбирает задачи из [общего списка](files/lab_2/schedule.txt). Есть отдельные примеры для [приоритетов](files/lab_2/pri-schedule.txt) и [Round Robin](files/lab_2/rr-schedule.txt).

- [FCFS](files/lab_2/schedule_fcfs.c) — в порядке поступления.
- [SJF](files/lab_2/schedule_sjf.c) — сначала короткие задачи.
- [Round Robin](files/lab_2/schedule_rr.c) — по очереди с ограничением времени.
- [По приоритету](files/lab_2/schedule_priority.c) и [по приоритету с Round Robin](files/lab_2/schedule_priority_rr.c). Сохранён также [второй вариант реализации](files/lab_2/schedule_priority_rr_raw.c).

[Условие](files/lab_2/Лабораторная%20работа%20№2%20“Алгоритмы%20планирования”%20.docx) · [Чтение задач](files/lab_2/driver.c) · [Все файлы № 2](files/lab_2/)

### 3. Менеджер виртуальной памяти

В [main.c](files/lab_3/main.c) логический адрес разбирается на номер страницы и смещение. Для поиска физического адреса используются буфер трансляции адресов (TLB) и таблица страниц.

[Условие](files/lab_3/Лабораторная%20работа%20№3%20_Менеджер%20виртуальной%20памяти_%20.docx) · [Входные адреса](files/lab_3/addresses.txt) · [Данные страниц](files/lab_3/BACKING_STORE.bin) · [Контрольный вывод](files/lab_3/correct.txt)

### 4. Пул потоков

В [main.c](files/lab_4/main.c) описаны общая очередь заданий и рабочие потоки POSIX. Рядом лежит [каркас проекта](files/lab_4/README.md). Его [Makefile](files/lab_4/Makefile) ссылается на [client.c](files/lab_4/client.c) и [threadpool.c](files/lab_4/threadpool.c). Отдельная реализация из `main.c` в эту цель сборки не входит.

[Условие](files/lab_4/Лабораторная%20работа%20№4%20_Проектирование%20пула%20потоков_%20.docx) · [Все файлы № 4](files/lab_4/)

## Данные и ограничения

**Особенность имени файла.** В расширении `myshell.с` последняя буква кириллическая. В [makefile](files/lab_1/makefile) записано `myshell.c` с латинской «c».

## Сдача

[Как отправляли репозиторий и получали зачёт](../../../../offerings/offering-os-2026.md#сдача-и-зачёт)
