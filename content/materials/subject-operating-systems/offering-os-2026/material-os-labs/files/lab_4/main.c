#include <pthread.h>
#include <stdlib.h>
#include <stdio.h>
#include <semaphore.h>
#include <unistd.h>

#define MAX_THREADS 10
#define QUEUE_SIZE 30

typedef struct {
    void (*function)(void* p);
    void* data;
} task_t;

typedef struct {
    task_t queue[QUEUE_SIZE];
    int head;
    int tail;
    int count;
    pthread_mutex_t mutex;      // мьютекс для защиты очереди
    sem_t sem;                  // семафор для ожидания задач
    int shutdown_flag; 
} thread_pool_t;

thread_pool_t pool;
pthread_t threads[MAX_THREADS];
int thread_count = 0;


/* Помещает задачу в очередь  */
int enqueue(task_t t) {
    pthread_mutex_lock(&pool.mutex);
    if (pool.count == QUEUE_SIZE) {
        pthread_mutex_unlock(&pool.mutex);
        return 1; 
    }

    pool.queue[pool.tail] = t;
    pool.tail = (pool.tail + 1) % QUEUE_SIZE;
    pool.count++;
    pthread_mutex_unlock(&pool.mutex);
    sem_post(&pool.sem);                                    // Увеличивает счетчик семафора
    return 0;
}

/* Извлекает задачу из очереди  */
int dequeue(task_t *t) {
    pthread_mutex_lock(&pool.mutex);
    if (pool.count == 0) {
        pthread_mutex_unlock(&pool.mutex);
        return 1; 
    }

    *t = pool.queue[pool.head];
    pool.head = (pool.head + 1) % QUEUE_SIZE;
    pool.count--;
    pthread_mutex_unlock(&pool.mutex);
    return 0;
}

/* Функция рабочего потока (что делать потоку).
* Ожидает задачи через семафор, извлекает их из очереди и выполняет.
* Завершает работу, когда установлен флаг остановки и очередь пуста.
*/
void* worker(void* arg) {
    while (1) {
        sem_wait(&pool.sem);                                // Если счетчик семафора > 0 - выполнение задачи. Иначе - блокировка потока

        pthread_mutex_lock(&pool.mutex);
        if (pool.shutdown_flag && pool.count == 0) {
            pthread_mutex_unlock(&pool.mutex);
            break;
        }
        pthread_mutex_unlock(&pool.mutex);

        // Берем задачу
        task_t task;
        if (dequeue(&task) == 0) {
            // Исполняем задачу
            task.function(task.data);
        }
    }
    return NULL;
}

/* Инициализация потоков */
int pool_init() {
    int i;
    pool.head = 0;
    pool.tail = 0;
    pool.count = 0;
    pool.shutdown_flag = 0;

    // Инициируем мьютекс
    if (pthread_mutex_init(&pool.mutex, NULL) != 0) {
        return 1;
    }

    // Инициируем семафор
    if (sem_init(&pool.sem, 0, 0) != 0) {                               // Инициализация семафора
        pthread_mutex_destroy(&pool.mutex);
        return 1;
    }

    // Инициируем потоки
    thread_count = MAX_THREADS;
    for (i = 0; i < thread_count; i++) {
        if (pthread_create(&threads[i], NULL, worker, NULL) != 0) {     // Если ошибка
            for (int j = 0; j < i; j++) {                               // Отменяем все уже созданные потоки
                pthread_cancel(threads[j]);                             // Отменяем
                pthread_join(threads[j], NULL);                         // Ждем правильного завершения потока
            }
            pthread_mutex_destroy(&pool.mutex);
            sem_destroy(&pool.sem);
            return 1;
        }
    }
    return 0;
}

/* Добавляет задачу в пул потоков */
int pool_submit(void (*func)(void* p), void* p) {
    task_t task;
    task.function = func;
    task.data = p;

    if (enqueue(task) != 0) {
        return 1; 
    }

    return 0;
}

/* Завершение пула потоков */
void pool_shutdown() {
    // Блокируем мьютекс
    pthread_mutex_lock(&pool.mutex);
    // Ставим флаг, что потокам нужно завершиться
    pool.shutdown_flag = 1;

    // Пробуждаем потоки
    for (int i = 0; i < thread_count; i++) {
        sem_post(&pool.sem);
    }
    pthread_mutex_unlock(&pool.mutex);

    // Ждем завершения каждого потока. Т.к. сигнал остановить выполнение был отправлен ранее
    for (int i = 0; i < thread_count; i++) {
        pthread_join(threads[i], NULL);
    }

    // Безопасно уничтожаем потоки и семафор
    pthread_mutex_destroy(&pool.mutex);
    sem_destroy(&pool.sem);
}

/* Сама задача, которую будет исполнять поток */
void my_task(void* arg) {
    int task_id = *(int*)arg;
    printf("Поток %lu: Выполнение задачи %d\n", pthread_self(), task_id);
    sleep(1); 
}


int main() {
    // Кол-во задачь (не потоки)
    int num_tasks = 50;

    //
    if (pool_init() != 0) {
        return 1;
    }

    // Главный цикл
    for (int i = 0; i < num_tasks; i++) {
        task_ids[i] = i;

        // Отправляем задачу на выполнение потокам 
        if (pool_submit(my_task, &task_ids[i]) != 0) {
            fprintf(stderr, "Неудалось отправить задачу %d\n", i);
        }
    }

    sleep(5);

    pool_shutdown();

    free(task_ids);
    return 0;
}
