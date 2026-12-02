from lexer import (
    Lexer,
    TOKEN_ID,
    TOKEN_INT,
    TOKEN_FLOAT,
    TOKEN_BOOL,
    TOKEN_ASSIGN,
    TOKEN_PLUS,
    TOKEN_MINUS,
    TOKEN_MUL,
    TOKEN_DIV,
    TOKEN_POW,
    TOKEN_LPAREN,
    TOKEN_RPAREN,
    TOKEN_TWO_DOTS,
    TOKEN_COMMA,
    TOKEN_NEW_LINE,
    TOKEN_INDENT,
    TOKEN_DEDENT,
    TOKEN_IF,
    TOKEN_ELIF,
    TOKEN_ELSE,
    TOKEN_WHILE,
    TOKEN_FOR,
    TOKEN_IN,
    TOKEN_RANGE,
    TOKEN_BREAK,
    TOKEN_CONTINUE,
    TOKEN_PRINT,
    TOKEN_AND,
    TOKEN_OR,
    TOKEN_NOT,
    TOKEN_EQUAL,
    TOKEN_NOT_EQUAL,
    TOKEN_LESS,
    TOKEN_GREATER,
    TOKEN_LESS_EQUAL,
    TOKEN_GREATER_EQUAL,
    TOKEN_END,
)


class NumberNode:
    """Узел синтаксического дерева для чисел."""

    def __init__(self, value):
        """Запоминает значение числа.

        :param value: Строковое представление числа
        :type value: str
        """
        self.value = value

    def __str__(self):
        """Возвращает число строкой.

        :return: Значение числа
        :rtype: str
        """
        return str(self.value)

    def to_c(self):
        """Генерирует вызов создания объекта в Си.

        :return: Строка вида INT(42) или FLOAT(3.14)
        :rtype: str
        """
        if "." in str(self.value):
            return f"FLOAT({self.value})"
        return f"INT({self.value})"


class BoolNode:
    """Узел синтаксического дерева для True и False."""

    def __init__(self, value):
        """Запоминает логическое значение.

        :param value: Строка 'True' или 'False'
        :type value: str
        """
        self.value = value

    def __str__(self):
        """Возвращает значение в виде строки.

        :return: 'True' или 'False'
        :rtype: str
        """
        return str(self.value)

    def to_c(self):
        """Генерирует вызов создания логического объекта в C.

        :return: 'TRUE()' или 'FALSE()'
        :rtype: str
        """
        if self.value == "True":
            return "TRUE()"
        return "FALSE()"


class VariableNode:
    """Узел дерева для использования переменной в выражении."""

    def __init__(self, name):
        """Запоминает имя переменной.

        :param name: Название переменной
        :type name: str
        """
        self.name = name

    def __str__(self):
        """Возвращает имя переменной.

        :return: Имя переменной
        :rtype: str
        """
        return self.name

    def to_c(self):
        """Возвращает имя переменной для кода на C.

        :return: Имя переменной
        :rtype: str
        """
        return self.name


class UnaryOpNode:
    """Узел унарной операции (not, унарный минус)."""

    def __init__(self, op, operand):
        """Сохраняет знак унарной операции и операнд.

        :param op: Знак операции ('not' или '-')
        :type op: str
        :param operand: Узел операнда
        :type operand: NumberNode or BoolNode or VariableNode or BinOpNode or UnaryOpNode
        """
        self.op = op
        self.operand = operand

    def __str__(self):
        """Возвращает строковое представление унарной операции.

        :return: Строка вида '(not x)' или '(-x)'
        :rtype: str
        """
        if self.op == "not":
            return f"(not {self.operand})"
        return f"({self.op}{self.operand})"

    def to_c(self):
        """Превращает унарную операцию в вызов функции runtime на Си.

        :return: Строка вызова функции Си
        :rtype: str
        """
        if self.op == "not":
            return f"NOT_OP({self.operand.to_c()})"
        if self.op == "-":
            return f"SUB(INT(0), {self.operand.to_c()})"
        return self.operand.to_c()


class BinOpNode:
    """Узел бинарной операции над двумя операндами (арифметика, сравнения, логика)."""

    def __init__(self, left, op, right):
        """Сохраняет левую часть, знак действия и правую часть.

        :param left: Левый операнд
        :type left: NumberNode or BoolNode or VariableNode or BinOpNode or UnaryOpNode
        :param op: Знак операции ('+', '-', '*', '/', '**', '==', '!=', '<', '>', '<=', '>=', 'and', 'or')
        :type op: str
        :param right: Правый операнд
        :type right: NumberNode or BoolNode or VariableNode or BinOpNode or UnaryOpNode
        """
        self.left = left
        self.op = op
        self.right = right

    def __str__(self):
        """Выводит операцию в скобках для наглядности.

        :return: Строка вида '(left op right)'
        :rtype: str
        """
        return f"({self.left} {self.op} {self.right})"

    def to_c(self):
        """Превращает операцию в вызов Си-библиотеки object.

        :return: Строка вызова вида ADD(x, INT(10))
        :rtype: str
        """
        op_map = {
            "+": "ADD",
            "-": "SUB",
            "*": "MUL",
            "/": "DIV",
            "**": "POW_OP",
            "==": "EQUAL",
            "!=": "NOT_EQUAL",
            "<": "LESS",
            ">": "GREATER",
            "<=": "LESS_EQUAL",
            ">=": "GREATER_EQUAL",
            "and": "AND_OP",
            "or": "OR_OP",
        }
        fn_name = op_map[self.op]
        return f"{fn_name}({self.left.to_c()}, {self.right.to_c()})"


class PrintNode:
    """Узел инструкции вывода print(...)."""

    def __init__(self, expr):
        """Запоминает выражение, которое нужно вывести.

        :param expr: Узел выражения внутри print()
        :type expr: NumberNode or BoolNode or VariableNode or BinOpNode or UnaryOpNode
        """
        self.expr = expr

    def __str__(self, indent=0):
        """Восстанавливает строку print(...) с отступом.

        :param indent: Уровень вложенности блока
        :type indent: int
        :return: Строка инструкции print
        :rtype: str
        """
        pad = "    " * indent
        return f"{pad}print({self.expr})"

    def to_c(self, indent_level=1):
        """Генерирует вызов print_object(...) на языке Си.

        :param indent_level: Уровень отступа в коде Си
        :type indent_level: int
        :return: Строка вызова функции печати на Си
        :rtype: str
        """
        pad = "    " * indent_level
        return f"{pad}print_object({self.expr.to_c()});"


class BreakNode:
    """Узел оператора выхода из цикла break."""

    def __str__(self, indent=0):
        """Возвращает строку 'break' с заданным отступом.

        :param indent: Уровень вложенности блока
        :type indent: int
        :return: Строка инструкции break
        :rtype: str
        """
        pad = "    " * indent
        return f"{pad}break"

    def to_c(self, indent_level=1):
        """Генерирует оператор break; на языке Си.

        :param indent_level: Уровень отступа в коде Си
        :type indent_level: int
        :return: Строка кода Си
        :rtype: str
        """
        pad = "    " * indent_level
        return f"{pad}break;"


class ContinueNode:
    """Узел оператора перехода к следующей итерации цикла continue."""

    def __str__(self, indent=0):
        """Возвращает строку 'continue' с заданным отступом.

        :param indent: Уровень вложенности блока
        :type indent: int
        :return: Строка инструкции continue
        :rtype: str
        """
        pad = "    " * indent
        return f"{pad}continue"

    def to_c(self, indent_level=1):
        """Генерирует оператор continue; на языке Си.

        :param indent_level: Уровень отступа в коде Си
        :type indent_level: int
        :return: Строка кода Си
        :rtype: str
        """
        pad = "    " * indent_level
        return f"{pad}continue;"


class AssignNode:
    """Узел синтаксического дерева для операции присваивания значения переменной."""

    def __init__(self, target, value):
        """Создаёт узел присваивания.

        :param target: Имя переменной в левой части присваивания
        :type target: str
        :param value: Узел выражения в правой части присваивания
        :type value: NumberNode or BoolNode or VariableNode or BinOpNode or UnaryOpNode
        """
        self.target = target
        self.value = value

    def __str__(self, indent=0):
        """Возвращает строковое представление инструкции присваивания.

        :param indent: Уровень вложенности блока
        :type indent: int
        :return: Строка вида 'переменная = выражение'
        :rtype: str
        """
        pad = "    " * indent
        return f"{pad}{self.target} = {self.value}"

    def to_c(self, indent_level=1):
        """Генерирует строку присваивания на языке Си.

        :param indent_level: Уровень отступа в коде Си
        :type indent_level: int
        :return: Строка кода на языке Си
        :rtype: str
        """
        pad = "    " * indent_level
        expr_c = self.value.to_c()
        return f"{pad}{self.target} = {expr_c};"


class IfNode:
    """Узел условного оператора if / elif / else."""

    def __init__(self, branches, else_body=None):
        """Создаёт узел условного ветвления.

        :param branches: Список кортежей (условие, список_инструкций) для веток if и elif
        :type branches: list[tuple]
        :param else_body: Список инструкций для ветки else или None
        :type else_body: list or None
        """
        self.branches = branches
        self.else_body = else_body

    def __str__(self, indent=0):
        """Восстанавливает исходный текст конструкции if / elif / else.

        :param indent: Уровень вложенности блока
        :type indent: int
        :return: Строковое представление ветвления
        :rtype: str
        """
        pad = "    " * indent
        lines = []
        for idx, (cond, body) in enumerate(self.branches):
            if idx == 0:
                kw = "if"
            else:
                kw = "elif"
            lines.append(f"{pad}{kw} {cond}:")
            for stmt in body:
                lines.append(stmt.__str__(indent + 1))
        if self.else_body is not None:
            lines.append(f"{pad}else:")
            for stmt in self.else_body:
                lines.append(stmt.__str__(indent + 1))
        return "\n".join(lines)

    def to_c(self, indent_level=1):
        """Генерирует конструкцию if / else if / else на языке Си.

        :param indent_level: Уровень отступа в коде Си
        :type indent_level: int
        :return: Блок кода на языке Си
        :rtype: str
        """
        pad = "    " * indent_level
        lines = []
        for idx, (cond, body) in enumerate(self.branches):
            if idx == 0:
                kw = "if"
            else:
                kw = "else if"
            lines.append(f"{pad}{kw} (is_truthy({cond.to_c()})) {{")
            for stmt in body:
                lines.append(stmt.to_c(indent_level + 1))
            lines.append(f"{pad}}}")
        if self.else_body is not None:
            lines.append(f"{pad}else {{")
            for stmt in self.else_body:
                lines.append(stmt.to_c(indent_level + 1))
            lines.append(f"{pad}}}")
        return "\n".join(lines)


class WhileNode:
    """Узел цикла while."""

    def __init__(self, condition, body):
        """Создаёт узел цикла while.

        :param condition: Узел условия продолжения цикла
        :type condition: NumberNode or BoolNode or VariableNode or BinOpNode or UnaryOpNode
        :param body: Список инструкций тела цикла
        :type body: list
        """
        self.condition = condition
        self.body = body

    def __str__(self, indent=0):
        """Восстанавливает исходный текст цикла while.

        :param indent: Уровень вложенности блока
        :type indent: int
        :return: Строковое представление цикла while
        :rtype: str
        """
        pad = "    " * indent
        lines = [f"{pad}while {self.condition}:"]
        for stmt in self.body:
            lines.append(stmt.__str__(indent + 1))
        return "\n".join(lines)

    def to_c(self, indent_level=1):
        """Генерирует цикл while на языке Си.

        :param indent_level: Уровень отступа в коде Си
        :type indent_level: int
        :return: Блок кода цикла while на языке Си
        :rtype: str
        """
        pad = "    " * indent_level
        lines = [f"{pad}while (is_truthy({self.condition.to_c()})) {{"]
        for stmt in self.body:
            lines.append(stmt.to_c(indent_level + 1))
        lines.append(f"{pad}}}")
        return "\n".join(lines)


class ForNode:
    """Узел обычного цикла for var in range(...)."""

    def __init__(self, target, start, stop, step, body):
        """Создаёт узел цикла for.

        :param target: Имя переменной-счётчика цикла
        :type target: str
        :param start: Начальное значение счётчика или None
        :type start: NumberNode or VariableNode or BinOpNode or None
        :param stop: Конечное значение счётчика
        :type stop: NumberNode or VariableNode or BinOpNode
        :param step: Шаг изменения счётчика или None
        :type step: NumberNode or VariableNode or BinOpNode or None
        :param body: Список инструкций тела цикла
        :type body: list
        """
        self.target = target
        self.start = start
        self.stop = stop
        self.step = step
        self.body = body

    def __str__(self, indent=0):
        """Восстанавливает исходный текст цикла for.

        :param indent: Уровень вложенности блока
        :type indent: int
        :return: Строковое представление цикла for
        :rtype: str
        """
        pad = "    " * indent
        args = []
        if self.start is not None:
            args.append(str(self.start))
        args.append(str(self.stop))
        if self.step is not None:
            args.append(str(self.step))
        lines = [f"{pad}for {self.target} in range({', '.join(args)}):"]
        for stmt in self.body:
            lines.append(stmt.__str__(indent + 1))
        return "\n".join(lines)

    def to_c(self, indent_level=1):
        """Генерирует стандартный цикл for на языке Си.

        :param indent_level: Уровень отступа в коде Си
        :type indent_level: int
        :return: Блок кода цикла for на языке Си
        :rtype: str
        """
        pad = "    " * indent_level

        if self.start is not None:
            start_c = self.start.to_c()
        else:
            start_c = "INT(0)"

        stop_c = self.stop.to_c()

        if self.step is not None:
            step_c = self.step.to_c()
        else:
            step_c = "INT(1)"

        lines = []
        lines.append(
            f"{pad}for ({self.target} = {start_c}; is_truthy(LESS({self.target}, {stop_c})); {self.target} = ADD({self.target}, {step_c})) {{"
        )
        for stmt in self.body:
            lines.append(stmt.to_c(indent_level + 1))
        lines.append(f"{pad}}}")
        return "\n".join(lines)


class ProgramNode:
    """Корневой узел абстрактного синтаксического дерева всей программы."""

    def __init__(self, statements):
        """Создаёт корневой узел программы.

        :param statements: Список всех инструкций верхнего уровня программы
        :type statements: list
        """
        self.statements = statements

    def __str__(self):
        """Восстанавливает исходный текст программы из дерева AST.

        :return: Полный текст программы, разделённый переносами строк
        :rtype: str
        """
        return "\n".join(stmt.__str__(0) for stmt in self.statements)

    def _collect_vars(self, stmts, ordered_vars):
        """Рекурсивно собирает имена всех переменных программы (включая вложенные блоки).

        :param stmts: Список инструкций для обхода
        :type stmts: list
        :param ordered_vars: Список уникальных имён переменных в порядке первого появления
        :type ordered_vars: list[str]
        :return: Ничего не возвращает, дополняет список ordered_vars
        :rtype: None
        """
        for stmt in stmts:
            if isinstance(stmt, AssignNode):
                if stmt.target not in ordered_vars:
                    ordered_vars.append(stmt.target)
            elif isinstance(stmt, IfNode):
                for _, body in stmt.branches:
                    self._collect_vars(body, ordered_vars)
                if stmt.else_body is not None:
                    self._collect_vars(stmt.else_body, ordered_vars)
            elif isinstance(stmt, WhileNode):
                self._collect_vars(stmt.body, ordered_vars)
            elif isinstance(stmt, ForNode):
                if stmt.target not in ordered_vars:
                    ordered_vars.append(stmt.target)
                self._collect_vars(stmt.body, ordered_vars)

    def to_c(self):
        """Генерирует полный исходный файл Си с подключением runtime и сборкой мусора.

        :return: Готовый к компиляции исходный код программы на языке Си
        :rtype: str
        """
        ordered_vars = []
        self._collect_vars(self.statements, ordered_vars)

        decl_lines = []
        for var in ordered_vars:
            decl_lines.append(f"    object_t* {var} = NULL;")
            decl_lines.append(f"    gc_register_var(&{var});")
        decls_block = "\n".join(decl_lines)

        c_lines = [stmt.to_c(1) for stmt in self.statements]
        body = "\n".join(c_lines)

        return (
            "#include <stdio.h>\n"
            '#include "runtime/object.h"\n'
            '#include "runtime/memory.h"\n\n'
            "int main(void) {\n"
            f"{decls_block}\n\n"
            f"{body}\n\n"
            "    gc_collect();\n\n"
            "    return 0;\n"
            "}\n"
        )


class Parser:
    """Синтаксический анализатор методом рекурсивного спуска."""

    def __init__(self, lexer_instance):
        """Инициализирует анализатор и берет у лексера первый токен.

        :param lexer_instance: Экземпляр лексера для чтения токенов
        :type lexer_instance: Lexer
        """
        self.lexer = lexer_instance
        self.current_token = None
        self.advance()

    def advance(self):
        """Запрашивает у лексера следующий токен и сохраняет его.

        :return: Ничего не возвращает
        :rtype: None
        """
        self.current_token = self.lexer.get_token()

    def match(self, expected_type):
        """Проверяет тип текущего токена, переходит дальше и возвращает прошлый токен.

        :param expected_type: Тип токена, который мы ожидаем увидеть
        :type expected_type: str
        :return: Токен, совпавший с ожидаемым
        :rtype: Token
        :raises SyntaxError: Если текущий токен не совпадает с ожидаемым
        """
        if self.current_token.type == expected_type:
            token = self.current_token
            self.advance()
            return token
        raise SyntaxError(
            f"Синтаксическая ошибка: ожидался '{expected_type}', получен '{self.current_token.type}'"
        )

    def parse_factor(self):
        """Разбирает базовые элементы: число, булевы значения, переменную, унарный минус или скобки.

        :return: Узел дерева, соответствующий разобранному элементу
        :rtype: NumberNode or BoolNode or VariableNode or UnaryOpNode or BinOpNode
        :raises SyntaxError: Если встретился неожиданный токен
        """
        token = self.current_token

        if token.type in (TOKEN_INT, TOKEN_FLOAT):
            self.match(token.type)
            return NumberNode(token.value)

        if token.type == TOKEN_BOOL:
            self.match(TOKEN_BOOL)
            return BoolNode(token.value)

        if token.type == TOKEN_ID:
            self.match(TOKEN_ID)
            return VariableNode(token.value)

        if token.type == TOKEN_MINUS:
            self.match(TOKEN_MINUS)
            return UnaryOpNode("-", self.parse_factor())

        if token.type == TOKEN_LPAREN:
            self.match(TOKEN_LPAREN)
            node = self.parse_or()
            self.match(TOKEN_RPAREN)
            return node

        raise SyntaxError(f"Недопустимое значение: {token}")

    def parse_power(self):
        """Разбирает операцию возведения в степень.

        :return: Узел базового элемента или узел операции BinOpNode
        :rtype: NumberNode or BoolNode or VariableNode or UnaryOpNode or BinOpNode
        """
        node = self.parse_factor()

        if self.current_token.type == TOKEN_POW:
            op_token = self.match(TOKEN_POW)
            right_node = self.parse_power()
            return BinOpNode(node, op_token.value, right_node)

        return node

    def parse_term(self):
        """Разбирает цепочки умножения и деления, объединяя их слева направо.

        :return: Узел операции или единичный узел
        :rtype: NumberNode or BoolNode or VariableNode or UnaryOpNode or BinOpNode
        """
        node = self.parse_power()

        while self.current_token.type in (TOKEN_MUL, TOKEN_DIV):
            op_token = self.match(self.current_token.type)
            node = BinOpNode(node, op_token.value, self.parse_power())

        return node

    def parse_expression(self):
        """Разбирает цепочки сложения и вычитания.

        :return: Узел арифметического выражения
        :rtype: NumberNode or BoolNode or VariableNode or UnaryOpNode or BinOpNode
        """
        node = self.parse_term()

        while self.current_token.type in (TOKEN_PLUS, TOKEN_MINUS):
            op_token = self.match(self.current_token.type)
            node = BinOpNode(node, op_token.value, self.parse_term())

        return node

    def parse_comparison(self):
        """Разбирает операции сравнения (==, !=, <, >, <=, >=).

        :return: Узел сравнения или арифметического выражения
        :rtype: NumberNode or BoolNode or VariableNode or UnaryOpNode or BinOpNode
        """
        node = self.parse_expression()

        comp_tokens = (
            TOKEN_EQUAL,
            TOKEN_NOT_EQUAL,
            TOKEN_LESS,
            TOKEN_GREATER,
            TOKEN_LESS_EQUAL,
            TOKEN_GREATER_EQUAL,
        )
        while self.current_token.type in comp_tokens:
            op_token = self.match(self.current_token.type)
            node = BinOpNode(node, op_token.value, self.parse_expression())

        return node

    def parse_not(self):
        """Разбирает логическое отрицание not.

        :return: Узел UnaryOpNode или результат parse_comparison
        :rtype: UnaryOpNode or BinOpNode or NumberNode or BoolNode or VariableNode
        """
        if self.current_token.type == TOKEN_NOT:
            self.match(TOKEN_NOT)
            return UnaryOpNode("not", self.parse_not())
        return self.parse_comparison()

    def parse_and(self):
        """Разбирает логическое И (and).

        :return: Узел логического выражения
        :rtype: BinOpNode or UnaryOpNode or NumberNode or BoolNode or VariableNode
        """
        node = self.parse_not()

        while self.current_token.type == TOKEN_AND:
            op_token = self.match(TOKEN_AND)
            node = BinOpNode(node, op_token.value, self.parse_not())

        return node

    def parse_or(self):
        """Разбирает логическое ИЛИ (or).

        :return: Узел итогового выражения
        :rtype: BinOpNode or UnaryOpNode or NumberNode or BoolNode or VariableNode
        """
        node = self.parse_and()

        while self.current_token.type == TOKEN_OR:
            op_token = self.match(TOKEN_OR)
            node = BinOpNode(node, op_token.value, self.parse_and())

        return node

    def parse_block(self):
        """Разбирает вложенный блок инструкций с отступом после двоеточия.

        :return: Список узлов инструкций внутри блока
        :rtype: list
        :raises SyntaxError: Если блок пустой или нарушена структура отступов
        """
        self.match(TOKEN_NEW_LINE)
        self.match(TOKEN_INDENT)

        statements = []
        while self.current_token.type not in (TOKEN_DEDENT, TOKEN_END):
            if self.current_token.type == TOKEN_NEW_LINE:
                self.advance()
                continue
            statements.append(self.parse_statement())

        self.match(TOKEN_DEDENT)
        if not statements:
            raise SyntaxError("Ожидался непустой блок инструкций после ':'")
        return statements

    def parse_if(self):
        """Разбирает конструкцию условного ветвления if / elif / else.

        :return: Узел условного оператора IfNode
        :rtype: IfNode
        """
        branches = []

        self.match(TOKEN_IF)
        cond = self.parse_or()
        self.match(TOKEN_TWO_DOTS)
        body = self.parse_block()
        branches.append((cond, body))

        while self.current_token.type == TOKEN_ELIF:
            self.match(TOKEN_ELIF)
            elif_cond = self.parse_or()
            self.match(TOKEN_TWO_DOTS)
            elif_body = self.parse_block()
            branches.append((elif_cond, elif_body))

        else_body = None
        if self.current_token.type == TOKEN_ELSE:
            self.match(TOKEN_ELSE)
            self.match(TOKEN_TWO_DOTS)
            else_body = self.parse_block()

        return IfNode(branches, else_body)

    def parse_while(self):
        """Разбирает конструкцию цикла while.

        :return: Узел цикла WhileNode
        :rtype: WhileNode
        """
        self.match(TOKEN_WHILE)
        cond = self.parse_or()
        self.match(TOKEN_TWO_DOTS)
        body = self.parse_block()
        return WhileNode(cond, body)

    def parse_for(self):
        """Разбирает конструкцию цикла for var in range(...).

        :return: Узел цикла ForNode
        :rtype: ForNode
        :raises SyntaxError: Если в range() передано неверное количество аргументов
        """
        self.match(TOKEN_FOR)
        var_token = self.match(TOKEN_ID)
        self.match(TOKEN_IN)
        self.match(TOKEN_RANGE)
        self.match(TOKEN_LPAREN)

        args = [self.parse_or()]
        while self.current_token.type == TOKEN_COMMA:
            self.match(TOKEN_COMMA)
            args.append(self.parse_or())

        self.match(TOKEN_RPAREN)
        self.match(TOKEN_TWO_DOTS)
        body = self.parse_block()

        if len(args) == 1:
            start, stop, step = None, args[0], None
        elif len(args) == 2:
            start, stop, step = args[0], args[1], None
        elif len(args) == 3:
            start, stop, step = args[0], args[1], args[2]
        else:
            raise SyntaxError("Функция range() принимает от 1 до 3 аргументов")

        return ForNode(var_token.value, start, stop, step, body)

    def parse_statement(self):
        """Разбирает одну инструкцию: print, присваивание, if, while, for, break или continue.

        :return: Узел разобранной инструкции AST
        :rtype: PrintNode or AssignNode or IfNode or WhileNode or ForNode or BreakNode or ContinueNode
        """
        if self.current_token.type == TOKEN_PRINT:
            self.match(TOKEN_PRINT)
            self.match(TOKEN_LPAREN)
            expr_node = self.parse_or()
            self.match(TOKEN_RPAREN)
            if self.current_token.type == TOKEN_NEW_LINE:
                self.match(TOKEN_NEW_LINE)
            return PrintNode(expr_node)

        if self.current_token.type == TOKEN_IF:
            return self.parse_if()

        if self.current_token.type == TOKEN_WHILE:
            return self.parse_while()

        if self.current_token.type == TOKEN_FOR:
            return self.parse_for()

        if self.current_token.type == TOKEN_BREAK:
            self.match(TOKEN_BREAK)
            if self.current_token.type == TOKEN_NEW_LINE:
                self.match(TOKEN_NEW_LINE)
            return BreakNode()

        if self.current_token.type == TOKEN_CONTINUE:
            self.match(TOKEN_CONTINUE)
            if self.current_token.type == TOKEN_NEW_LINE:
                self.match(TOKEN_NEW_LINE)
            return ContinueNode()

        var_token = self.match(TOKEN_ID)
        self.match(TOKEN_ASSIGN)
        val_node = self.parse_or()
        if self.current_token.type == TOKEN_NEW_LINE:
            self.match(TOKEN_NEW_LINE)
        return AssignNode(var_token.value, val_node)

    def parse(self):
        """Разбирает все инструкции программы до токена конца файла.

        :return: Корневой узел ProgramNode, хранящий дерево всей программы
        :rtype: ProgramNode
        """
        statements = []
        while self.current_token.type != TOKEN_END:
            if self.current_token.type == TOKEN_NEW_LINE:
                self.advance()
                continue
            statements.append(self.parse_statement())
        return ProgramNode(statements)


class Coordinator:
    """Координатор разбора, вывода структуры AST и генерации файла Си."""

    def __init__(self, filename):
        """Запоминает путь к файлу с кодом Py.

        :param filename: Путь к входному файлу
        :type filename: str
        """
        self.filename = filename

    def run(self):
        """Запускает процесс трансляции, печатает дерево и сохраняет файл .c.

        :return: Построенное корневое дерево программы
        :rtype: ProgramNode
        """
        lexer = Lexer(self.filename)
        parser = Parser(lexer)
        ast = parser.parse()
        lexer.close()

        print("--- Собранное дерево AST ---")
        for stmt in ast.statements:
            print(f"Узел: {type(stmt).__name__} -> {stmt}")

        print("\n--- Восстановленный код через __str__ ---")
        print(str(ast))

        print("\n--- Сгенерированный код на Си ---")
        c_code = ast.to_c()
        print(c_code)

        with open("output.c", "w", encoding="utf-8") as f:
            f.write(c_code)

        return ast


if __name__ == "__main__":
    coordinator = Coordinator("input.py")
    coordinator.run()  # type: ignore