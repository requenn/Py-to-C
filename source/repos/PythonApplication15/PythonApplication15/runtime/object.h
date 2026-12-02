#ifndef OBJECT_H
#define OBJECT_H

#include <stdio.h>
#include <stdbool.h>
#include "memory.h"

// все типы данных которые умеет хранить наш объект
typedef enum {
    TYPE_INT,
    TYPE_FLOAT,
    TYPE_BOOL
} TypeTag;

// главная структура любого числа или булева значения в памяти
struct object_s {
    TypeTag type;
    bool is_marked;
    bool in_use;
    union {
        long long int_val;
        double float_val;
        bool bool_val;
    } data;
};

// создание новых объектов в пуле памяти
object_t* INT(long long v);
object_t* FLOAT(double v);
object_t* TRUE(void);
object_t* FALSE(void);

// обычная математика
object_t* ADD(object_t* a, object_t* b);
object_t* SUB(object_t* a, object_t* b);
object_t* MUL(object_t* a, object_t* b);
object_t* DIV(object_t* a, object_t* b);
object_t* POW_OP(object_t* a, object_t* b);

// сравнения
object_t* EQUAL(object_t* a, object_t* b);
object_t* NOT_EQUAL(object_t* a, object_t* b);
object_t* LESS(object_t* a, object_t* b);
object_t* GREATER(object_t* a, object_t* b);
object_t* LESS_EQUAL(object_t* a, object_t* b);
object_t* GREATER_EQUAL(object_t* a, object_t* b);

// логика and or not
object_t* AND_OP(object_t* a, object_t* b);
object_t* OR_OP(object_t* a, object_t* b);
object_t* NOT_OP(object_t* a);

// проверка условия для if и циклов и вывод на экран
bool is_truthy(object_t* obj);
void print_object(object_t* obj);

#endif