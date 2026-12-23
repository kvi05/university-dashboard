#ifndef MYSHELL_H  // Защита от множественного включения
#define MYSHELL_H

#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#include <sys/wait.h>
#include <fcntl.h>
#include <dirent.h>		// Работа с директориями


#define MAX_LINE 1024   // Максимальная длина команды
#define MAX_ARGS 64     // Максимальное количество аргументов
#define MAX_PATH 256    // Максимальная длина пути

extern char shell_path[MAX_PATH];  // Полный путт к исполняемому файлу myshell
extern char current_dir[MAX_PATH]; // Текущая директория

// Прототипы функций для внутренних команд
void com_cd(char** args);
void com_clr(void);
void com_dir(char** args);
void com_environ(void);
void com_echo(char** args);
void com_help(void);
void com_pause(void);
void com_quit(void);


// Прототипы вспомогательных функций
// Парсинг команд
void parse_command(char* line, char** args);
// Это фоновая команда?
int is_background(char** args);


#endif // MYSHELL_H
