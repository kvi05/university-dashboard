/*
* sjf
* Наименьшая задача - первой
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

/* Существует ли несколько процессов с одинаковым временем выполнения 
* num - ищем процессы с этим временем выполнения
*/
bool hasMultiple(int num) {
    int counter = 0;

    if (!g_head)                                        // Проверка
        return NULL;

    struct node* temp;
    temp = g_head;

    while (temp != NULL) {
        if (temp->task->burst == num) counter++;
        temp = temp->next;
    }

    if (counter > 1) return true;
    return false;
}

/* Ищем минимальное имя */
Task* pickLexFirst(int num) {
    if (!g_head)                                        // Проверка
        return NULL;

    struct node* temp;
    temp = g_head;
    Task* best_sofar = temp->task;

    // Проходим по списку и находим первый lex из одинаковых bursts
    while (temp != NULL) {
        if (comesBefore(temp->task->name, best_sofar->name) && temp->task->burst == num)
            best_sofar = temp->task;
        temp = temp->next;
    }

    return best_sofar;
}


/* Находит задачу, с наименьшим временем выполнения */
Task* pickNextTask() {
    if (!g_head)                                        // Проверка
        return NULL;

    struct node* temp;
    temp = g_head;
    Task* minTask = temp->task;
    int minBurst = temp->task->burst;

    while (temp != NULL) {                              // Поиск самой подходящей задачи. Наименьшее имя.
        if (temp->task->burst <= minBurst) {
            if (hasMultiple(temp->task->burst)) {
                minTask = pickLexFirst(temp->task->burst);
                minBurst = temp->task->burst;
            }
            else {
                minTask = temp->task;
                minBurst = temp->task->burst;
            }

        }
        temp = temp->next;
    }

    delete (&g_head, minTask);                          // Удаляем ноду из списка
    return minTask;
}

/* Отправляет процессы планировщику */
void schedule() {
    int timeClock = 0;

    struct node* temp;
    temp = g_head;

    // Выполняем каждую задачу по порядку
    while (temp != NULL) {
        Task* nextTask = pickNextTask();
        run(nextTask, nextTask->burst);
        timeClock += nextTask->burst;
        printf("Time is now: %d\n", timeClock);
        temp = temp->next;

        if (temp == NULL) {
            if (g_head != NULL)
                temp = g_head;
        }
    }

}