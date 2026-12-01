def show(*args, **kwargs):
    print("args  :", args)
    print("kwargs:", kwargs)


show(100, 50, 25)
show(host="db.local", port=5432)
show(1, 2, retries=3)


def connection_string(host, port, user):
    return f"{user}@{host}:{port}"


def log_call(label, **kwargs):
    # kwargs можно передать дальше в другую функцию
    print(label, connection_string(**kwargs))


log_call("connect", host="db.local", port=5432, user="etl")
