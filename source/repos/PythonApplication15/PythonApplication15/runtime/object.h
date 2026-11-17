#ifndef OBJECT_H
#define OBJECT_H

#include <stdio.h>
#include <stdbool.h>
#include "memory.h"

typedef enum {
    TYPE_INT,
    TYPE_FLOAT,
    TYPE_BOOL
} TypeTag;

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

object_t* INT(long long v);
object_t* FLOAT(double v);
object_t* TRUE(void);
object_t* FALSE(void);

object_t* ADD(object_t* a, object_t* b);
object_t* SUB(object_t* a, object_t* b);
object_t* MUL(object_t* a, object_t* b);
object_t* DIV(object_t* a, object_t* b);
object_t* POW_OP(object_t* a, object_t* b);

void print_object(object_t* obj);

#endif