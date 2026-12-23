/*
* rr
* ÷иклическое планирование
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


/* ƒобавление нового задани€ дл€ schedule() */
void add(char* name, int priority, int burst) {
    Task* newTask = (Task*)malloc(sizeof(Task));        // —оздание нового задани€
    newTask->name = name;
    newTask->priority = priority;
    newTask->burst = burst;
    insert(&g_head, newTask);                           // «апись задани€ в список заданий
}

bool comesBefore(char* a, char* b) { return strcmp(a, b) < 0; }

/* ¬ыбор следубщей задачи с наименьшим числом запуска */
Task* pickNextTask() {
    if (!g_head)
        return NULL;

    struct node* temp;
    temp = g_head;
    Task* best_sofar = temp->task;
    int minRuns = temp->task->numRuns;

    while (temp != NULL) {
        // поиск минимального кол-во запусков
        if (temp->task->numRuns <= minRuns) {
            minRuns = temp->task->numRuns;
            best_sofar = temp->task;
        }

        temp = temp->next;
    }

    temp = g_head;

    // ѕоиск минимального названи€ задачи
    while (temp != NULL) {
        if (temp->task->numRuns == minRuns)
            best_sofar = temp->task;
        temp = temp->next;
    }

    delete (&g_head, best_sofar);
    return best_sofar;
}

/* кажда€ задача выполн€етс€ в течение определенного кванта времени 
* tq - квант
*/
void schedule() {
    int timeClock = 0;
    int tq = 10;                                // 10 мс

    struct node* temp;
    temp = g_head;

    while (temp != NULL) {
        Task* nextTask = pickNextTask();  //ѕолучаем задачу, которую будем выполн€ть

        // «апускаем на врем€ tq (кванта) или по оставшемус€ времени выполнени€ задачи
        if (nextTask->burst < tq) {
            if (nextTask->burst == 0) {
                continue;
            }

            run(nextTask, nextTask->burst);
            nextTask->numRuns++;
            timeClock += nextTask->burst;
            nextTask->burst -= nextTask->burst;
        }
        else {
            run(nextTask, tq);
            nextTask->numRuns++;
            timeClock += tq;
            nextTask->burst -= tq;

            if (nextTask->burst == 0) {
                printf("Time is now: %d\n", timeClock);
                continue;
            }
            insert(&g_head, nextTask);
        }

        printf("Time is now: %d\n", timeClock);
        temp = temp->next;

        if (temp == NULL) {                         // —бросываем обработчик в начало, когда достигаем задачи NULL.
            if (g_head != NULL) {
                temp = g_head;
            }
        }
    }
}

