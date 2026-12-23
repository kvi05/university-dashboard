---
id: material-otu-webots
title: ОТУ · Решения · Лабораторные № 1–8 в Webots
type: completed-work
author: А. Д. Авдеев
subject: subject-control-theory
offering: offering-otu-2026
teachers: [teacher-shchukarev-i-a]
files:
  - path: files
    kind: directory
    title: Лабораторные 1–8 · контроллеры, миры и отчёты
---

[Основы теории управления](../../../../subjects/subject-control-theory.md) · [ИВТИИбд-32, 5-й семестр](../../../../offerings/offering-otu-2026.md) · [Задания](../material-otu-examples/index.md) · [Практика](../material-otu-practice/index.md) · [Все файлы](files/)

[Скачать все восемь отчётов в одном PDF](files/Авдеев_лабораторные.pdf) · 59 страниц. В оглавлении указаны страницы по счётчику PDF. Внутри каждой работы печатная нумерация начинается заново.

В каждой из восьми папок Webots есть мир с расширением `.wbt`, контроллер на Python и отчёт. В работе № 7 у каждого робота свой контроллер, а в № 8 можно сравнить два способа обхода препятствий.

## Оглавление

1. **E-puck · с. 1–6.** Объезд препятствий. [Мир](files/lab_1_E-puck/worlds/lab_1_E-puck.wbt) · [Контроллер](files/lab_1_E-puck/controllers/lab_1_E-puck/lab_1_E-puck.py) · [Отчёт](files/lab_1_E-puck/Отчет.docx)
2. **Pioneer 3-DX · с. 7–13.** Движение по маршруту, заданному списком точек. [Мир](files/lab_2_Pioneer3-DX/worlds/lab_2_Pioneer3-DX.wbt) · [Контроллер](files/lab_2_Pioneer3-DX/controllers/lab_2_Pioneer3-DX/lab_2_Pioneer3-DX.py) · [Отчёт](files/lab_2_Pioneer3-DX/Отчет.docx)
3. **ПИД-регулятор · с. 14–21.** Движение E-puck по параболе с ПИД-регулятором. [Мир](files/lab_3_PID/worlds/lab_3_PID.wbt) · [Контроллер](files/lab_3_PID/controllers/lab_3_PID/lab_3_PID.py) · [Отчёт](files/lab_3_PID/Отчет.docx)
4. **Crazyflie · с. 22–28.** Подъём квадрокоптера на заданную высоту и полёт на нужное расстояние. [Мир](files/lab_4_Crazyflie/worlds/lab_4_Crazyflie.wbt) · [Контроллер](files/lab_4_Crazyflie/controllers/lab_4_Crazyflie/lab_4_Crazyflie.py) · [Отчёт](files/lab_4_Crazyflie/Отчет.docx)
5. **UR5e · с. 29–34.** Перенос банки со стола на пол манипулятором. [Мир](files/lab_5_UR5e/worlds/lab_5_UR5e.wbt) · [Контроллер](files/lab_5_UR5e/controllers/lab_5_UR5e/lab_5_UR5e.py) · [Отчёт](files/lab_5_UR5e/Отчет.docx)
6. **Khepera · с. 35–39.** Движение по белой линии. [Мир](files/lab_6_Khepera/worlds/lab_6_Khepera.wbt) · [Контроллер](files/lab_6_Khepera/controllers/lab_6_Khepera/lab_6_Khepera.py) · [Отчёт](files/lab_6_Khepera/Отчет.docx)
7. **Два E-puck · с. 40–47.** Первый робот едет по контуру буквы «А», второй следует за ним. [Мир](files/lab_7_E-pucks/worlds/lab_7_E-pucks.wbt) · [Цель](files/lab_7_E-pucks/controllers/lab_7_target_controller/lab_7_target_controller.py) · [Преследователь](files/lab_7_E-pucks/controllers/lab_7_chaser_controller/lab_7_chaser_controller.py) · [Отчёт](files/lab_7_E-pucks/Отчет.docx)
8. **Карта помещения · с. 48–59.** Построение карты препятствий по мере движения. [Мир](files/lab_8_E-puck_map/worlds/lab_8_E-puck_map.wbt) · [Случайный поворот](files/lab_8_E-puck_map/controllers/lab_8_E-puck_map/lab_8_E-puck_map.py) · [Плавное отклонение](files/lab_8_E-puck_map/controllers/lab_8_E-puck_map/lab_8_E-puck_map_smooth.py) · [Отчёт](files/lab_8_E-puck_map/Отчет.docx)

### Иллюстрации

В № 8 сопоставьте [схему комнаты](files/lab_8_E-puck_map/схема%20комнаты.png) с картами при случайных поворотах ([первый проход](files/lab_8_E-puck_map/рандом_1.png), [второй проход](files/lab_8_E-puck_map/рандом_2.png)) и [при плавном отклонении](files/lab_8_E-puck_map/Плавное%20отклонение.png). В папке контроллера сохранилась ещё одна [карта препятствий](files/lab_8_E-puck_map/controllers/lab_8_E-puck_map/robot_obstacles.png).

В папке `пр1` лежит [годограф Михайлова](files/пр1/mikhailov_hodograph.png). В [условиях практики](../material-otu-examples/index.md#практика) критерий Михайлова встречается в пункте 6.

## Сдача

[Что показывали в Webots](../../../../offerings/offering-otu-2026.md#лабораторные) · [Как отправляли отчёты](../../../../offerings/offering-otu-2026.md#как-отправляли-отчёты)
