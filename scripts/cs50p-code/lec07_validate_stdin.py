# stdin: Malan@CS50.Harvard.EDU
# Итоговая программа проверки почты из лекции: одна строка на входе.
import re

email = input().strip()

if re.search(r"^\w+@(\w+\.)?\w+\.edu$", email, re.IGNORECASE):
    print("Valid")
else:
    print("Invalid")
