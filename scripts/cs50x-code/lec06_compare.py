# stdin: cat
# stdin: cat
# Строки в Python сравниваются по содержимому, а не по адресу
s = input()
t = input()
if s == t:
    print("Same")
else:
    print("Different")
