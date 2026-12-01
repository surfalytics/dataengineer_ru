# IPv4-адрес — это 32 бита. Смотрим, как четыре числа превращаются в биты и в одно число.
import ipaddress


def to_bits(addr):
    """'1.2.3.4' -> '00000001.00000010.00000011.00000100'"""
    return ".".join(f"{int(part):08b}" for part in addr.split("."))


def to_number(addr):
    """Четыре байта читаем как одно число по основанию 256."""
    a, b, c, d = (int(part) for part in addr.split("."))
    return ((a * 256 + b) * 256 + c) * 256 + d


for addr in ["1.2.3.4", "5.6.7.8", "255.255.255.255"]:
    print(f"{addr:>15}  {to_bits(addr)}  {to_number(addr)}")

print("всего адресов IPv4:", 2**32)
print("всего адресов IPv6:", f"{2**128:.2e}")

# Библиотека ipaddress даёт то же число и проверяет диапазон 0-255.
print(int(ipaddress.ip_address("1.2.3.4")) == to_number("1.2.3.4"))
try:
    ipaddress.ip_address("256.1.1.1")
except ValueError:
    print("256.1.1.1 — не адрес: каждое число должно быть от 0 до 255")
