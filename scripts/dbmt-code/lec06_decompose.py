# Пример 1 лекции: студент 123 подал заявки в 5 колледжей и имеет 6 хобби.
colleges = ["Stanford", "Berkeley", "MIT", "Cornell", "Yale"]
hobbies = ["trumpet", "tennis", "surf", "chess", "debate", "piano"]

apply_rel = [(123, c, h) for c in colleges for h in hobbies]
print("Одно отношение apply:", len(apply_rel), "кортежей")

# Декомпозиция по ssn ->> college: (ssn, college) и (ssn, остальное) = (ssn, hobby)
apply_college = sorted({(s, c) for s, c, h in apply_rel})
apply_hobby = sorted({(s, h) for s, c, h in apply_rel})
print("После декомпозиции:", len(apply_college), "+", len(apply_hobby), "=", len(apply_college) + len(apply_hobby), "кортежей")

# Соединение возвращает исходное отношение: декомпозиция без потерь.
joined = sorted((s, c, h) for s, c in apply_college for s2, h in apply_hobby if s == s2)
print("Соединение равно исходному:", joined == sorted(apply_rel))

# Добавляем студенту 123 седьмое хобби.
new_apply = len(apply_rel)
apply_rel += [(123, c, "go") for c in colleges]
print("Новое хобби: в apply добавили", len(apply_rel) - new_apply, "кортежей, в apply_hobby нужен 1")
