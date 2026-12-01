# Задача 1: сколько раз встречается каждое слово
text = "to be or not to be that is the question"

counts = {}
for word in text.split():
    counts[word] = counts.get(word, 0) + 1

# сначала частые слова, при равенстве по алфавиту
for word, count in sorted(counts.items(), key=lambda item: (-item[1], item[0])):
    print(word, count)
