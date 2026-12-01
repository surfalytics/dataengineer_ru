# args: 3
# exit: 0
# Задача 6: проверить ключ из командной строки и показать сдвинутый алфавит.
import string
import sys

if len(sys.argv) != 2:
    print("Usage: python3 task6.py key", file=sys.stderr)
    sys.exit(1)

if not sys.argv[1].isdecimal():
    print("Key must be a non-negative integer", file=sys.stderr)
    sys.exit(2)

key = int(sys.argv[1])
alphabet = string.ascii_lowercase
shifted = "".join(chr(ord("a") + (ord(c) - ord("a") + key) % 26) for c in alphabet)
print("key:", key)
print(alphabet)
print(shifted)
