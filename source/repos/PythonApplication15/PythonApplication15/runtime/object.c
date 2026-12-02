#include "object.h"
#include "memory.h"
#include <math.h>

// выделяем память и заворачиваем целое число в объект
object_t* INT(long long v) {
    object_t* obj = (object_t*)my_malloc(sizeof(object_t));
    obj->type = TYPE_INT;
    obj->data.int_val = v;
    return obj;
}

// выделяем память и заворачиваем дробное число в объект
object_t* FLOAT(double v) {
    object_t* obj = (object_t*)my_malloc(sizeof(object_t));
    obj->type = TYPE_FLOAT;
    obj->data.float_val = v;
    return obj;
}

// создаем булев объект True
object_t* TRUE(void) {
    object_t* obj = (object_t*)my_malloc(sizeof(object_t));
    obj->type = TYPE_BOOL;
    obj->data.bool_val = true;
    return obj;
}

// создаем булев объект False
object_t* FALSE(void) {
    object_t* obj = (object_t*)my_malloc(sizeof(object_t));
    obj->type = TYPE_BOOL;
    obj->data.bool_val = false;
    return obj;
}

// вытаскиваем значение из любого объекта в виде double чтобы удобно было считать и сравнивать
static double to_double(object_t* obj) {
    if (obj->type == TYPE_FLOAT) {
        return obj->data.float_val;
    }
    if (obj->type == TYPE_INT) {
        return (double)obj->data.int_val;
    }
    if (obj->type == TYPE_BOOL) {
        if (obj->data.bool_val == true) {
            return 1.0;
        }
        else {
            return 0.0;
        }
    }
    return 0.0;
}

// вытаскиваем значение в виде целого числа
static long long to_int(object_t* obj) {
    if (obj->type == TYPE_INT) {
        return obj->data.int_val;
    }
    if (obj->type == TYPE_BOOL) {
        if (obj->data.bool_val == true) {
            return 1;
        }
        else {
            return 0;
        }
    }
    return (long long)obj->data.float_val;
}

// переводим наш объект в обычный сишный bool для условий if и while
bool is_truthy(object_t* obj) {
    if (obj == NULL) {
        return false;
    }
    if (obj->type == TYPE_BOOL) {
        if (obj->data.bool_val == true) {
            return true;
        }
        else {
            return false;
        }
    }
    if (obj->type == TYPE_INT) {
        if (obj->data.int_val != 0) {
            return true;
        }
        else {
            return false;
        }
    }
    if (obj->type == TYPE_FLOAT) {
        if (obj->data.float_val != 0.0) {
            return true;
        }
        else {
            return false;
        }
    }
    return false;
}

// сложение если хоть один float возвращаем float иначе int
object_t* ADD(object_t* a, object_t* b) {
    if (a->type == TYPE_FLOAT || b->type == TYPE_FLOAT) {
        return FLOAT(to_double(a) + to_double(b));
    }
    return INT(to_int(a) + to_int(b));
}

// вычитание с сохранением типа
object_t* SUB(object_t* a, object_t* b) {
    if (a->type == TYPE_FLOAT || b->type == TYPE_FLOAT) {
        return FLOAT(to_double(a) - to_double(b));
    }
    return INT(to_int(a) - to_int(b));
}

// умножение с сохранением типа
object_t* MUL(object_t* a, object_t* b) {
    if (a->type == TYPE_FLOAT || b->type == TYPE_FLOAT) {
        return FLOAT(to_double(a) * to_double(b));
    }
    return INT(to_int(a) * to_int(b));
}

// деление как в питоне всегда дает float
object_t* DIV(object_t* a, object_t* b) {
    return FLOAT(to_double(a) / to_double(b));
}

// возведение в степень для целых положительных степеней оставляем int
object_t* POW_OP(object_t* a, object_t* b) {
    double res = pow(to_double(a), to_double(b));
    if (a->type == TYPE_INT && b->type == TYPE_INT && b->data.int_val >= 0) {
        return INT((long long)res);
    }
    return FLOAT(res);
}

// проверка на равенство ==
object_t* EQUAL(object_t* a, object_t* b) {
    if (to_double(a) == to_double(b)) {
        return TRUE();
    }
    else {
        return FALSE();
    }
}

// проверка на неравенство !=
object_t* NOT_EQUAL(object_t* a, object_t* b) {
    if (to_double(a) != to_double(b)) {
        return TRUE();
    }
    else {
        return FALSE();
    }
}

// проверка меньше <
object_t* LESS(object_t* a, object_t* b) {
    if (to_double(a) < to_double(b)) {
        return TRUE();
    }
    else {
        return FALSE();
    }
}

// проверка больше >
object_t* GREATER(object_t* a, object_t* b) {
    if (to_double(a) > to_double(b)) {
        return TRUE();
    }
    else {
        return FALSE();
    }
}

// проверка меньше или равно <=
object_t* LESS_EQUAL(object_t* a, object_t* b) {
    if (to_double(a) <= to_double(b)) {
        return TRUE();
    }
    else {
        return FALSE();
    }
}

// проверка больше или равно >=
object_t* GREATER_EQUAL(object_t* a, object_t* b) {
    if (to_double(a) >= to_double(b)) {
        return TRUE();
    }
    else {
        return FALSE();
    }
}

// логическое и
object_t* AND_OP(object_t* a, object_t* b) {
    if (is_truthy(a) && is_truthy(b)) {
        return TRUE();
    }
    else {
        return FALSE();
    }
}

// логическое или
object_t* OR_OP(object_t* a, object_t* b) {
    if (is_truthy(a) || is_truthy(b)) {
        return TRUE();
    }
    else {
        return FALSE();
    }
}

// логическое отрицание not
object_t* NOT_OP(object_t* a) {
    if (!is_truthy(a)) {
        return TRUE();
    }
    else {
        return FALSE();
    }
}

// печатаем значение объекта в консоль в зависимости от его типа
void print_object(object_t* obj) {
    if (obj == NULL) {
        printf("None\n");
    }
    else if (obj->type == TYPE_INT) {
        printf("%lld\n", obj->data.int_val);
    }
    else if (obj->type == TYPE_FLOAT) {
        printf("%g\n", obj->data.float_val);
    }
    else if (obj->type == TYPE_BOOL) {
        if (obj->data.bool_val == true) {
            printf("True\n");
        }
        else {
            printf("False\n");
        }
    }
}