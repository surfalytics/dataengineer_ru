# Приводим ввод к нижнему регистру и сравниваем с коротким списком
def answer(text):
    s = text.lower()
    if s in ["y", "yes"]:
        return "Agreed."
    elif s in ["n", "no"]:
        return "Not agreed."
    return "Unknown."


for text in ["Y", "yes", "YES", "No", "maybe"]:
    print(f"{text}: {answer(text)}")
