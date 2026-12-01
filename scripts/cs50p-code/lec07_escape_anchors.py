# Экранирование точки, сырая строка и якоря ^ и $.
import re

print("длина '\\n':", len("\n"), "| длина r'\\n':", len(r"\n"))  # 1 символ против 2

email = "malan@harvard?edu"
print("точка без \\ :", bool(re.search(r".+@.+.edu", email)))   # точка = любой символ
print("точка с \\   :", bool(re.search(r".+@.+\.edu", email)))  # \. = настоящая точка

sentence = "My email address is malan@harvard.edu."
print("фраза, без якорей:", bool(re.search(r".+@.+\.edu", sentence)))
print("фраза, с якорями :", bool(re.search(r"^.+@.+\.edu$", sentence)))

print("обычная почта    :", bool(re.search(r"^.+@.+\.edu$", "malan@harvard.edu")))
print("три символа @    :", bool(re.search(r"^.+@.+\.edu$", "malan@@@harvard.edu")))
