# import и from ... import
import math
from math import sqrt

print(math.sqrt(16))        # имя живёт внутри модуля
print(sqrt(25))             # имя взяли в свой код напрямую

try:
    print(floor(2.5))       # написали import math, а floor взяли без math.
except NameError as error:
    print("NameError:", error)
