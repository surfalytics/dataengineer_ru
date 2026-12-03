# Репликация с одним ведущим сервером: синхронная и асинхронная (модель, время условное)
import duckdb

HOP = 10    # условных мс на один переход по сети
APPLY = 5   # условных мс на запись строки


class Server:
    def __init__(self):
        self.con = duckdb.connect()
        self.con.execute("CREATE TABLE photos (user_name VARCHAR PRIMARY KEY, photo VARCHAR)")

    def write(self, user, photo):
        self.con.execute("INSERT OR REPLACE INTO photos VALUES (?, ?)", [user, photo])

    def read(self, user):
        row = self.con.execute("SELECT photo FROM photos WHERE user_name = ?", [user]).fetchone()
        return row[0] if row else None


class Cluster:
    def __init__(self, mode):
        self.mode, self.leader, self.follower, self.queue = mode, Server(), Server(), []

    def write(self, user, photo):
        """Пишет на ведущий сервер. Возвращает время до ответа клиенту."""
        self.leader.write(user, photo)
        elapsed = HOP + APPLY                      # клиент -> ведущий, запись
        if self.mode == "sync":
            self.follower.write(user, photo)
            elapsed += HOP + APPLY + HOP           # ведущий -> ведомый, запись, ответ ведомого
        else:
            self.queue.append((user, photo))       # ведомый получит позже
        return elapsed + HOP                       # ответ клиенту

    def replicate(self):
        for user, photo in self.queue:
            self.follower.write(user, photo)
        self.queue.clear()


for mode in ["sync", "async"]:
    cluster = Cluster(mode)
    ms = cluster.write("carter", "photo-v2")
    print(f"{mode:5} ответ клиенту через {ms} мс, ведомый видит: {cluster.follower.read('carter')}")
    if mode == "async":
        cluster.replicate()
        print(f"{mode:5} после репликации ведомый видит: {cluster.follower.read('carter')}")

# Ведущий сервер упал, пока запись ещё лежала в очереди
cluster = Cluster("async")
cluster.write("carter", "photo-v3")
print("ведущий упал до репликации; на ведомом:", cluster.follower.read("carter"))
