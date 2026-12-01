import copy

# Задача 4: два имени, одна таблица. Что делает присваивание, а что копия?
table = [[1, 2], [3, 4]]       # таблица из двух строк, каждая строка — список

alias = table                  # второе имя того же списка, копии нет
shallow = table.copy()         # копия внешнего списка, строки общие
deep = copy.deepcopy(table)    # полная копия: новые и внешний список, и строки

table[0][0] = 99               # меняем число в первой строке

print("table:  ", table)
print("alias:  ", alias, "| тот же список:", alias is table)
print("shallow:", shallow, "| тот же список:", shallow is table,
      "| та же первая строка:", shallow[0] is table[0])
print("deep:   ", deep, "| тот же список:", deep is table,
      "| та же первая строка:", deep[0] is table[0])
