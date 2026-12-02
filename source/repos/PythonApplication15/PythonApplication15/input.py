# базовые переменные
x = 10
y = 2.5
ok = True
bad = False
minus = -5

# математика и типы
math_res = (x + 2) * 3 - 10 / 2 + 2 ** 3 + minus + ok - bad
print(math_res)

# сравнения и логика
check = (x == 10) and (x != 5) and (x < 20) and (x > 1) and (x <= 10) and (x >= 10)
logic = check or not ok
print(logic)

# цикл for
total = 0
for i in range(1, 6, 2):
    if i == 3:
        continue
    total = total + i
print(total)

# цикл while
n = 0
while n < 10:
    n = n + 3
    if n >= 6:
        break
print(n)

# условие if elif else и простой расчет в конце
if total > 10:
    bonus = 50
elif logic:
    bonus = 20
else:
    bonus = 0

answer = total + n + bonus
print(answer)