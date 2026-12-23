/*
* Приорететная задача - первой
*/

#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "list.h"
#include "cpu.h"
#include "task.h" 
#include "schedulers.h"
#include <stdbool.h>

struct node* g_head = NULL;
int taskCounter = 0;

/* Добавление нового задания для schedule() */
void add(char* name, int priority, int burst) {
    Task* newTask = (Task*)malloc(sizeof(Task));        // Создание нового задания
    newTask->name = name;
    newTask->priority = priority;
    newTask->burst = burst;
    insert(&g_head, newTask);                           // Запись задания в список заданий
    taskCounter++;
}

bool comesBefore(char* a, char* b) { return strcmp(a, b) < 0; }

/* Есть ли несколько процессов с одинаковым приоритетом */
bool hasMultiple(int num) {
    int counter = 0;

    if (!g_head)                                        // Проверка
        return NULL;

    struct node* temp;
    temp = g_head;

    while (temp != NULL) {
        if (temp->task->priority == num) counter++;
        temp = temp->next;
    }

    if (counter > 1) return true;
    return false;
}

/* Выбирает лексикографически первый процесс среди задач с заданным приоритетом */
Task* pickLexFirst(int num) {
    if (!g_head)                                        // Проверка
        return NULL;

    struct node* temp;
    temp = g_head;
    Task* best_sofar = temp->task;

    // Проходим по списку и находим первый lex среди задач с приоритетом num
    while (temp != NULL) {
        if (comesBefore(temp->task->name, best_sofar->name) && temp->task->priority == num)
            best_sofar = temp->task;
        temp = temp->next;
    }

    return best_sofar;
}

/*
* Выбирает следующую задачу: с наивысшим приоритетом.
* При равенстве приоритетов выбирается лексикографически первая.
*/
Task* pickNextTask() {
    if (!g_head)                                        // Проверка
        return NULL;

    struct node* temp;
    temp = g_head;
    Task* maxTask = temp->task;
    int maxPriority = temp->task->priority;

    while (temp != NULL) {                              // Поиск задачи с наибольшим приоритетом
        if (temp->task->priority >= maxPriority) {
            if (hasMultiple(temp->task->priority)) {
                maxTask = pickLexFirst(temp->task->priority);
                maxPriority = temp->task->priority;
            }
            else {
                maxTask = temp->task;
                maxPriority = temp->task->priority;
            }
        }
        temp = temp->next;
    }

    delete (&g_head, maxTask);                          // Удаляем ноду из списка
    return maxTask;
}

/* Отправляет процессы планировщику */
void schedule() {
    int timeClock = 0;

    struct node* temp;
    temp = g_head;

    // Выполняем каждую задачу по порядку (в порядке убывания приоритета)
    while (temp != NULL) {
        Task* nextTask = pickNextTask();
        run(nextTask, nextTask->burst);
        timeClock += nextTask->burst;
        printf("Прошло времени: %d\n", timeClock);
        temp = temp->next;

        if (temp == NULL) {
            if (g_head != NULL)
                temp = g_head;
        }
    }
}