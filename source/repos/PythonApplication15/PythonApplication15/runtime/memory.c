#include "memory.h"
#include "object.h"
#include <stdio.h>

#define MAX_OBJECTS 1024
#define MAX_ROOTS 256

static object_t memory_pool[MAX_OBJECTS];
static bool pool_initialized = false;

static object_t** root_vars[MAX_ROOTS];
static int root_count = 0;

static void init_pool(void) {
    if (!pool_initialized) {
        for (int i = 0; i < MAX_OBJECTS; i++) {
            memory_pool[i].in_use = false;
            memory_pool[i].is_marked = false;
        }
        pool_initialized = true;
    }
}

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

static void gc_mark(void) {
    for (int i = 0; i < root_count; i++) {
        object_t* obj = *root_vars[i];
        if (obj != NULL && obj->in_use) {
            obj->is_marked = true;
        }
    }
}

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

void gc_collect(void) {
    gc_mark();
    gc_sweep();
}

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

void my_free(void* ptr) {
    object_t* obj = (object_t*)ptr;
    if (obj >= memory_pool && obj < memory_pool + MAX_OBJECTS) {
        obj->in_use = false;
        obj->is_marked = false;
    }
}