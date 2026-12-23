/*
* fcfs
* Первый пришел первый вышел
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

/* Находит задачу, имя которой стоит первым в словаре */
Task* pickNextTask() {
    if (!g_head)                                        // Проверка
        return NULL;

    struct node* temp;
    temp = g_head;
    Task* best_sofar = temp->task;

    while (temp != NULL) {                              // Поиск самой подходящей задачи. Наименьшее имя.
        if (strcmp(temp->task->name, best_sofar->name) < 0)
            best_sofar = temp->task;
        temp = temp->next;
    }
    delete (&g_head, best_sofar);                       // Удаляем ноду из списка
    return best_sofar;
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
        printf("Прошло времени: %d\n", timeClock);
        temp = temp->next;

        if (temp == NULL) {
            if (g_head != NULL)
                temp = g_head;
        }
    }

}
