#!/usr/bin/env python3
"""Chapter 5 (database design) diagrams. Usage: ch05_diagrams.py [name ...]  (no args = all)"""
from excb import N, E, Z, T, run_all

D = {}

# own: main map of the chapter - three levels of a data model
D["ch05-three-models"] = dict(items=[
    T("Три уровня модели: от идей бизнеса к таблицам в СУБД", 0, -50, 22, "#1971c2"),
    N("c", "Концептуальная модель\nсущности, связи,\nправила бизнеса", 0, 0, "p", 330, 110),
    N("l", "Логическая модель\n+ атрибуты каждой сущности", 450, 0, "y", 330, 110),
    N("p", "Физическая модель\n+ типы, ключи, индексы\nдля конкретной СУБД", 900, 0, "g", 330, 110),
    N("c2", "Customer, Product,\nOrder, Payment\nКлиент делает много заказов", 0, 210, "n", 330, 120),
    N("l2", "Customer (CustomerID,\nName, Email)\nOrder (OrderID, Date, TotalAmount)", 450, 210, "n", 330, 120),
    N("p2", "CustomerID INT PRIMARY KEY\nName VARCHAR(100) NOT NULL\nEmail VARCHAR(100) UNIQUE", 900, 210, "n", 330, 120),
    N("c3", "Делают: бизнес\nи архитекторы данных", 0, 420, "pu", 330, 90),
    N("l3", "Мост между идеей\nи реализацией", 450, 420, "pu", 330, 90),
    N("p3", "Делают: дата-инженеры", 900, 420, "pu", 330, 90),
], edges=[E("c", "l"), E("l", "p"), E("c", "c2", dashed=True), E("l", "l2", dashed=True),
          E("p", "p2", dashed=True), E("c2", "c3", dashed=True), E("l2", "l3", dashed=True),
          E("p2", "p3", dashed=True)])

# Fig 5-2: ERD of an online shop (simplified keys)
D["ch05-erd-shop"] = dict(items=[
    T("ERD онлайн-магазина: каждая коробка — таблица, 1:N — связь «один ко многим»", 0, -50, 22, "#1971c2"),
    N("cat", "Categories\ncategory_ID (PK)\ncategory_name, category_type", 0, 0, "p", 320, 120),
    N("prod", "Products\nproduct_ID (PK)\ncategory_ID (FK), product_name", 420, 0, "p", 320, 120),
    N("sel", "Seller\nseller_ID (PK)\nproduct_ID (FK), name", 840, 0, "p", 320, 120),
    N("pay", "Payment\npayment_ID (PK)\ncategory_ID (FK), date", 0, 250, "y", 320, 120),
    N("rep", "Transaction Reports\nreport_ID (PK)\ncustomer, order, product,\npayment (FK)", 420, 250, "r", 320, 140),
    N("ord", "Shopping Order\norder_ID (PK)\ncustomer_ID (FK), date", 840, 250, "y", 320, 120),
    N("cus", "Customers\ncustomer_ID (PK)\nname, contact, address", 420, 520, "g", 320, 120),
    N("del", "Deliveries\ndeliveries_ID (PK)\ncustomer_ID (FK), date", 0, 520, "g", 320, 120),
], edges=[E("cat", "prod", "1:N"), E("prod", "sel", "1:N"), E("cat", "pay", "1:N"),
          E("cus", "ord", "1:N"), E("cus", "del", "1:N"),
          E("rep", "pay", dashed=True), E("rep", "ord", dashed=True),
          E("rep", "cus", dashed=True), E("rep", "prod", dashed=True)])

# own: ladder of normal forms
D["ch05-normal-forms"] = dict(items=[
    T("Лестница нормальных форм: каждая следующая включает все предыдущие", 0, -50, 22, "#1971c2"),
    N("n0", "Исходная таблица\nвсё в одном месте", 0, 0, "r", 260, 100),
    N("n1", "1NF\nодно значение в ячейке,\nнет дублей строк", 360, 0, "p", 260, 100),
    N("n2", "2NF\nнет partial dependency", 720, 0, "p", 260, 100),
    N("n3", "3NF\nнет transitive dependency", 1080, 0, "p", 260, 100),
    N("n4", "BCNF, 4NF, 5NF\nредко нужны", 1440, 0, "g", 260, 100),
    N("e0", "Адрес Jessica повторён\nв каждом заказе", 0, 220, "n", 260, 100),
    N("e1", "Два телефона\nв одной ячейке", 360, 220, "n", 260, 100),
    N("e2", "CourseName зависит\nтолько от CourseID,\nа ключ — (StudentID, CourseID)", 720, 220, "n", 260, 120),
    N("e3", "StudentID → State →\nStateTaxCode", 1080, 220, "n", 260, 100),
    N("e4", "Независимые факты\n(языки и спорт)\nв одной таблице", 1440, 220, "n", 260, 120),
    N("f1", "Строка на телефон", 360, 440, "g", 260, 80),
    N("f2", "Таблица Courses\nотдельно", 720, 440, "g", 260, 90),
    N("f3", "Таблица States\nотдельно", 1080, 440, "g", 260, 90),
    N("f4", "Таблицы Languages\nи Sports", 1440, 440, "g", 260, 90),
], edges=[E("n0", "n1"), E("n1", "n2"), E("n2", "n3"), E("n3", "n4"),
          E("n0", "e0", dashed=True), E("n1", "e1", dashed=True), E("n2", "e2", dashed=True),
          E("n3", "e3", dashed=True), E("n4", "e4", dashed=True),
          E("e1", "f1"), E("e2", "f2"), E("e3", "f3"), E("e4", "f4")])

# own: partitioning vs sharding
D["ch05-partition-vs-shard"] = dict(items=[
    Z("Партиции (partitioning): один сервер, таблица разрезана внутри", -20, -50, 1560, 190),
    N("t", "Таблица sales\nделится по году sale_date", 0, 0, "p", 320, 90),
    N("p0", "p0\nдо 2000", 420, 0, "y", 240, 90),
    N("p1", "p1\n2000-2009", 700, 0, "y", 240, 90),
    N("p2", "p2\n2010-2019", 980, 0, "y", 240, 90),
    N("p3", "p3\nс 2020", 1260, 0, "y", 240, 90),
    Z("Sharding: несколько серверов, у каждого своя часть данных", -20, 220, 700, 400),
    N("app", "Приложение\nget_shard(user_id)", 130, 280, "r", 300, 90),
    N("s1", "Shard 1 (сервер A)\nuser_id 1-1 000 000", 0, 460, "g", 270, 100),
    N("s2", "Shard 2 (сервер B)\nuser_id 1 000 001-2 000 000", 330, 460, "g", 300, 100),
    T("Партиции ускоряют запросы на одном сервере.", 760, 300, 20, "#495057"),
    T("Sharding делит нагрузку между серверами:", 760, 350, 20, "#495057"),
    T("горизонтальное масштабирование.", 760, 390, 20, "#495057"),
], edges=[E("t", "p0"), E("app", "s1"), E("app", "s2")])

if __name__ == "__main__":
    run_all(D)
