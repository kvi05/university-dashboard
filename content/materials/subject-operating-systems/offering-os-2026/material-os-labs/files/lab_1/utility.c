// utility.c
#include "myshell.h"

/* Реализация вспомогательных функций */

void parse_command(char* input, char** args) {
    // Убираем символ новой строки
    line[strcspn(line, "\n")] = 0;

    int i = 0;
    char* token = strtok(input, " \t\n");

    while (token != NULL && i < 63) {
        args[i++] = token;
        token = strtok(NULL, " \t\n");
    }
    args[i] = NULL;  // Последний элемент должен быть NULL для execvp
}

int is_background(char** args) {
    int i = 0;
    while (args[i] != NULL) i++;

    if (i > 0 && strcmp(args[i - 1], "&") == 0) {
        args[i - 1] = NULL;     // Удаляем & из аргументов
        return 1;               // Это фоновая команда
    }
    return 0;
}

void com_cd(char** args) {
    if (args[1] == NULL) {
        // Если нет аргумента, выводим текущий каталог
        printf("%s\n", current_dir);
        return;
    }

    if (chdir(args[1]) == 0) {
        // Успешно сменили директорию
        getcwd(current_dir, sizeof(current_dir));
        setenv("PWD", current_dir, 1);  // Обновляем PWD
    }
    else {
        printf("cd: %s: Каталог не найден\n", args[1]);
    }
}

void com_clr(void) {
    // Очистка экрана (ANSI escape последовательность)
    printf("\033[2J\033[1;1H");
}

void com_dir(char** args) {
    DIR* dir = opendir(current_dir);

    if (dir == NULL) {
        printf("dir: не удается открыть каталог '%s'\n", current_dir);
        return;
    }

    struct dirent* entry;
    while ((entry = readdir(dir)) != NULL) {
        printf("%s\n", entry->d_name);
    }
    closedir(dir);
}

void com_environ(void) {
    extern char** environ;  // Внешняя переменная из unistd.h
    char** env = environ;

    while (*env != NULL) {
        printf("%s\n", *env);
        env++;
    }
}

void com_echo(char** args) {
    int i = 1;
    while (args[i] != NULL) {
        printf("%s", args[i]);
        if (args[i + 1] != NULL) printf(" ");
        i++;
    }
    printf("\n");
}

void com_help(void) {
    FILE* help_file = fopen("readme", "r");
    if (help_file == NULL) {
        printf("Файл справки не найден\n");
        return;
    }

    char buffer[256];
    while (fgets(buffer, sizeof(buffer), help_file) != NULL) {
        printf("%s", buffer);
    }
    fclose(help_file);
}

void com_pause(void) {
    printf("Нажмите Enter для продолжения...\n");
    while (getchar() != '\n');
}

void com_quit(void) {
    exit(0);
}
