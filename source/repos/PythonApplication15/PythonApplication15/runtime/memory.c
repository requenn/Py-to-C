#include "memory.h"
#include "object.h"
#include <stdio.h>

#define MAX_OBJECTS 1024
#define MAX_ROOTS 256

// общий массив под все объекты программы вместо системного malloc
static object_t memory_pool[MAX_OBJECTS];
static bool pool_initialized = false;

// список адресов всех переменных программы чтобы сборщик знал что удалять нельзя
static object_t** root_vars[MAX_ROOTS];
static int root_count = 0;

// при первом запуске помечаем все ячейки пула как свободные
static void init_pool(void) {
    if (!pool_initialized) {
        for (int i = 0; i < MAX_OBJECTS; i++) {
            memory_pool[i].in_use = false;
            memory_pool[i].is_marked = false;
        }
        pool_initialized = true;
    }
}

// запоминаем адрес переменной в таблице корней сборщика мусора
void gc_register_var(object_t** var_ptr) {
    for (int i = 0; i < root_count; i++) {
        if (root_vars[i] == var_ptr) {
            return;
        }
    }
    if (root_count < MAX_ROOTS) {
        root_vars[root_count++] = var_ptr;
    }
}

// этап пометки проходим по всем переменным и ставим галочку на живых объектах
static void gc_mark(void) {
    for (int i = 0; i < root_count; i++) {
        object_t* obj = *root_vars[i];
        if (obj != NULL && obj->in_use) {
            obj->is_marked = true;
        }
    }
}

// этап очистки освобождаем все объекты без галочки а с живых снимаем пометку на будущее
static void gc_sweep(void) {
    int freed_count = 0;
    for (int i = 0; i < MAX_OBJECTS; i++) {
        if (memory_pool[i].in_use) {
            if (memory_pool[i].is_marked) {
                memory_pool[i].is_marked = false;
            }
            else {
                my_free(&memory_pool[i]);
                freed_count++;
            }
        }
    }
    printf("[GC] Garbage collection finished. Freed objects: %d\n", freed_count);
}

// полный цикл сборки мусора сначала помечаем живое потом чистим мусор
void gc_collect(void) {
    gc_mark();
    gc_sweep();
}

// ищем свободную ячейку в пуле если место кончилось чистим мусор и пробуем снова
void* my_malloc(size_t size) {
    init_pool();
    (void)size;

    for (int i = 0; i < MAX_OBJECTS; i++) {
        if (!memory_pool[i].in_use) {
            memory_pool[i].in_use = true;
            memory_pool[i].is_marked = false;
            return (void*)&memory_pool[i];
        }
    }

    gc_collect();
    for (int i = 0; i < MAX_OBJECTS; i++) {
        if (!memory_pool[i].in_use) {
            memory_pool[i].in_use = true;
            memory_pool[i].is_marked = false;
            return (void*)&memory_pool[i];
        }
    }

    printf("[ERROR] Overload!\n");
    return NULL;
}

// возвращаем ячейку обратно в пул свободных
void my_free(void* ptr) {
    object_t* obj = (object_t*)ptr;
    if (obj >= memory_pool && obj < memory_pool + MAX_OBJECTS) {
        obj->in_use = false;
        obj->is_marked = false;
    }
}