# DNS — это таблица «имя -> IP» с кэшем и сроком жизни (TTL). Время у нас ненастоящее: секунды в переменной.
class DnsServer:
    def __init__(self, name, table=None, upstream=None):
        self.name = name
        self.table = table          # свои записи: имя -> (IP, TTL в секундах)
        self.upstream = upstream    # кого спросить, если ответа нет
        self.cache = {}             # имя -> (IP, до какого момента верно)

    def resolve(self, domain, now):
        if domain in self.cache and self.cache[domain][1] > now:
            return self.cache[domain][0], f"кэш: {self.name}"
        if self.table is not None:
            ip, ttl = self.table[domain]
            source = f"таблица: {self.name}"
        else:
            ip, source = self.upstream.resolve(domain, now)
            ttl = 300
        self.cache[domain] = (ip, now + ttl)
        return ip, source


# Записи домена. IP взяты из диапазона для примеров.
authoritative = DnsServer("сервер домена", table={"example.com": ("203.0.113.7", 300)})
provider = DnsServer("DNS провайдера", upstream=authoritative)
device = DnsServer("кэш устройства", upstream=provider)

for now in [0, 10, 299, 301]:
    ip, source = device.resolve("example.com", now)
    print(f"t={now:>3} с  {ip}  <- {source}")

# Владелец домена переехал на другой IP, а у устройства в кэше ещё старый.
authoritative.table["example.com"] = ("203.0.113.99", 300)
print("после переезда:", device.resolve("example.com", 310)[0], "(кэш ещё жив)")
print("после срока   :", device.resolve("example.com", 700)[0])
