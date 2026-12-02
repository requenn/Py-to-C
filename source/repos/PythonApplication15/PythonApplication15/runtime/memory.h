#ifndef MEMORY_H
#define MEMORY_H

#include <stdbool.h>
#include <stddef.h>

typedef struct object_s object_t;

// своя выдача и очистка ячеек памяти из пула
void* my_malloc(size_t size);
void my_free(void* ptr);

// регистрация переменной и запуск сборки мусора
void gc_register_var(object_t** var_ptr);
void gc_collect(void);

#endif