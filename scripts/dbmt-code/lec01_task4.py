# Задача 4: множество и мультимножество. Проекция без DISTINCT и с DISTINCT.
from lec01_data import con

bag = con.sql("SELECT major, decision FROM apply")
algebra = con.sql("SELECT DISTINCT major, decision FROM apply")
print("SQL (bag):", bag.shape[0], "строк")
print("алгебра (set):", algebra.shape[0], "строк")
print("повторов убрано:", bag.shape[0] - algebra.shape[0])
