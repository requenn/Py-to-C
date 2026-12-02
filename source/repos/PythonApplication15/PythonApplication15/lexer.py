TOKEN_ID = "Id"
TOKEN_INT = "Int"
TOKEN_FLOAT = "Float"
TOKEN_BOOL = "Bool"
TOKEN_ASSIGN = "Assign"
TOKEN_PLUS = "Plus"
TOKEN_MINUS = "Minus"
TOKEN_POW = "Pow"
TOKEN_MUL = "Mul"
TOKEN_DIV = "Div"
TOKEN_LPAREN = "LParen"
TOKEN_RPAREN = "RParen"
TOKEN_TWO_DOTS = "TwoDots"
TOKEN_COMMA = "Comma"
TOKEN_NEW_LINE = "NewLine"
TOKEN_INDENT = "Indent"
TOKEN_DEDENT = "Dedent"

TOKEN_IF = "If"
TOKEN_ELIF = "Elif"
TOKEN_ELSE = "Else"
TOKEN_WHILE = "While"
TOKEN_FOR = "For"
TOKEN_IN = "In"
TOKEN_RANGE = "Range"
TOKEN_BREAK = "Break"
TOKEN_CONTINUE = "Continue"
TOKEN_PRINT = "Print"
TOKEN_AND = "And"
TOKEN_OR = "Or"
TOKEN_NOT = "Not"

TOKEN_EQUAL = "Equal"
TOKEN_NOT_EQUAL = "NotEqual"
TOKEN_LESS = "Less"
TOKEN_GREATER = "Greater"
TOKEN_LESS_EQUAL = "LessEqual"
TOKEN_GREATER_EQUAL = "GreaterEqual"

TOKEN_END = "End"

KEYWORDS = {
    "True": TOKEN_BOOL,
    "False": TOKEN_BOOL,
    "if": TOKEN_IF,
    "elif": TOKEN_ELIF,
    "else": TOKEN_ELSE,
    "while": TOKEN_WHILE,
    "for": TOKEN_FOR,
    "in": TOKEN_IN,
    "range": TOKEN_RANGE,
    "break": TOKEN_BREAK,
    "continue": TOKEN_CONTINUE,
    "print": TOKEN_PRINT,
    "and": TOKEN_AND,
    "or": TOKEN_OR,
    "not": TOKEN_NOT,
}


class Token:
    """Один распознанный токен."""

    def __init__(self, token_type, value=None):
        """Создает токен с указанным типом и значением.

        :param token_type: Название типа токена
        :type token_type: str
        :param value: Значение токена
        :type value: str or None
        """
        self.type = token_type
        self.value = value

    def __str__(self):
        """Делает токен для вывода на экран.

        :return: Строка с типом и значением
        :rtype: str
        """
        if self.value is not None:
            return f"{self.type} {self.value}"
        return self.type


class Lexer:
    """Посимвольный считыватель файла, разбивающий текст на токены с учетом отступов."""

    def __init__(self, filename):
        """Открывает файл с кодом и считывает самый первый символ в буфер.

        :param filename: Путь к исходному файлу с кодом на Py
        :type filename: str
        """
        self.file = open(filename, "r", encoding="utf-8-sig")
        self.ch = self.file.read(1)
        self.indent_stack = [0]
        self.token_queue = []
        self.at_line_start = True

    def advance(self):
        """Читает следующий один символ из файла и сохраняет его в self.ch.

        :return: Ничего не возвращает, обновляет поле self.ch
        :rtype: None
        """
        self.ch = self.file.read(1)

    def handle_line_start(self):
        """Обрабатывает начало новой строки: пропускает пустые строки и комментарии,
        вычисляет текущий отступ и добавляет токены TOKEN_INDENT или TOKEN_DEDENT.

        :return: Ничего не возвращает
        :rtype: None
        :raises IndentationError: Если уровень отступа не совпадает с предыдущими уровнями
        """
        while True:
            indent = 0
            while self.ch in (" ", "\t", "\xa0"):
                if self.ch == "\t":
                    indent += 4
                else:
                    indent += 1
                self.advance()

            if self.ch == "#":
                while self.ch not in ("", "\n"):
                    self.advance()

            if self.ch == "\r":
                self.advance()
                if self.ch == "\n":
                    self.advance()
                continue

            if self.ch == "\n":
                self.advance()
                continue

            break

        self.at_line_start = False

        if self.ch == "":
            while len(self.indent_stack) > 1:
                self.indent_stack.pop()
                self.token_queue.append(Token(TOKEN_DEDENT))
            self.token_queue.append(Token(TOKEN_END))
            return

        current_indent = self.indent_stack[-1]
        if indent > current_indent:
            self.indent_stack.append(indent)
            self.token_queue.append(Token(TOKEN_INDENT))
        elif indent < current_indent:
            while len(self.indent_stack) > 1 and self.indent_stack[-1] > indent:
                self.indent_stack.pop()
                self.token_queue.append(Token(TOKEN_DEDENT))
            if self.indent_stack[-1] != indent:
                raise IndentationError("Несогласованный уровень отступа в программе")

    def read_identifier_or_keyword(self):
        """Считывает слово целиком и проверяет, ключевое ли это слово или имя переменной.

        :return: Токен ключевого слова, TOKEN_BOOL или TOKEN_ID
        :rtype: Token
        """
        name = ""
        while self.ch != "" and (self.ch.isalnum() or self.ch == "_"):
            name += self.ch
            self.advance()

        if name in KEYWORDS:
            token_type = KEYWORDS[name]
            return Token(token_type, name)
        return Token(TOKEN_ID, name)

    def read_number(self):
        """Считывает целое или дробное число.

        :return: TOKEN_INT или TOKEN_FLOAT
        :rtype: Token
        """
        num = ""
        is_float = False

        while self.ch != "" and self.ch.isdigit():
            num += self.ch
            self.advance()

        if self.ch == ".":
            is_float = True
            num += self.ch
            self.advance()
            while self.ch != "" and self.ch.isdigit():
                num += self.ch
                self.advance()

        if is_float:
            return Token(TOKEN_FLOAT, num)
        return Token(TOKEN_INT, num)

    def get_token(self):
        """Определяет тип текущего символа и возвращает готовый токен.

        :return: Очередной токен или TOKEN_END
        :rtype: Token
        :raises SyntaxError: Если встретился незнакомый символ
        """
        while True:
            if self.token_queue:
                return self.token_queue.pop(0)

            if self.at_line_start:
                self.handle_line_start()
                if self.token_queue:
                    return self.token_queue.pop(0)

            while self.ch in (" ", "\t", "\xa0"):
                self.advance()

            if self.ch == "#":
                while self.ch not in ("", "\n"):
                    self.advance()

            if self.ch == "\r":
                self.advance()
                if self.ch == "\n":
                    self.advance()
                self.at_line_start = True
                return Token(TOKEN_NEW_LINE)

            if self.ch == "\n":
                self.advance()
                self.at_line_start = True
                return Token(TOKEN_NEW_LINE)

            if self.ch == "":
                while len(self.indent_stack) > 1:
                    self.indent_stack.pop()
                    self.token_queue.append(Token(TOKEN_DEDENT))
                self.token_queue.append(Token(TOKEN_END))
                return self.token_queue.pop(0)

            if self.ch.isalpha() or self.ch == "_":
                return self.read_identifier_or_keyword()

            if self.ch.isdigit():
                return self.read_number()

            if self.ch == "=":
                self.advance()
                if self.ch == "=":
                    self.advance()
                    return Token(TOKEN_EQUAL, "==")
                return Token(TOKEN_ASSIGN)

            if self.ch == "!":
                self.advance()
                if self.ch == "=":
                    self.advance()
                    return Token(TOKEN_NOT_EQUAL, "!=")
                raise SyntaxError("Неизвестный символ: '!'")

            if self.ch == "<":
                self.advance()
                if self.ch == "=":
                    self.advance()
                    return Token(TOKEN_LESS_EQUAL, "<=")
                return Token(TOKEN_LESS, "<")

            if self.ch == ">":
                self.advance()
                if self.ch == "=":
                    self.advance()
                    return Token(TOKEN_GREATER_EQUAL, ">=")
                return Token(TOKEN_GREATER, ">")

            if self.ch == ":":
                self.advance()
                return Token(TOKEN_TWO_DOTS, ":")

            if self.ch == ",":
                self.advance()
                return Token(TOKEN_COMMA, ",")

            if self.ch == "+":
                self.advance()
                return Token(TOKEN_PLUS, "+")

            if self.ch == "-":
                self.advance()
                return Token(TOKEN_MINUS, "-")

            if self.ch == "*":
                self.advance()
                if self.ch == "*":
                    self.advance()
                    return Token(TOKEN_POW, "**")
                return Token(TOKEN_MUL, "*")

            if self.ch == "/":
                self.advance()
                return Token(TOKEN_DIV, "/")

            if self.ch == "(":
                self.advance()
                return Token(TOKEN_LPAREN, "(")

            if self.ch == ")":
                self.advance()
                return Token(TOKEN_RPAREN, ")")

            unknown = self.ch
            self.advance()
            raise SyntaxError(f"Неизвестный символ: '{unknown}'")

    def close(self):
        """Закрывает ранее открытый файл.

        :return: Ничего не возвращает
        :rtype: None
        """
        self.file.close()