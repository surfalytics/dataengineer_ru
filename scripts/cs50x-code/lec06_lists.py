# Списки: sum, len, append, in и for ... else
scores = [72, 73, 33]
average = sum(scores) / len(scores)
print(f"Average: {average}")

scores.append(90)
scores += [50]
print(scores, len(scores))

names = ["Kelly", "David", "John"]
print("David" in names, "david" in names)

for name in names:
    if name == "Ann":
        print("Found")
        break
else:
    print("Not found")
