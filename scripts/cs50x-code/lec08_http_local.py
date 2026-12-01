# Свой маленький веб-сервер на localhost и запросы к нему «как curl -I»: только заголовки ответа.
# Интернет не нужен: сервер и клиент работают на нашем компьютере.
import http.client
import threading
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, HTTPServer

PAGES = {
    "/": (200, "<h1>hello, body</h1>", {}),
    "/old": (301, "", {"Location": "/new"}),
    "/new": (200, "<h1>new page</h1>", {}),
    "/oops": (500, "ошибка в коде сервера", {}),
}


class Handler(BaseHTTPRequestHandler):
    def respond(self, with_body):
        status, body, headers = PAGES.get(self.path, (404, "нет такой страницы", {}))
        self.send_response(status)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        for key, value in headers.items():
            self.send_header(key, value)
        self.end_headers()
        if with_body:
            self.wfile.write(body.encode())

    def do_GET(self):
        self.respond(True)

    def do_HEAD(self):
        self.respond(False)

    def log_message(self, *args):   # не шумим в консоли
        pass


server = HTTPServer(("127.0.0.1", 0), Handler)   # порт 0: система выберет свободный
port = server.server_address[1]
threading.Thread(target=server.serve_forever, daemon=True).start()

print("запрос, который отправит клиент:")
print("  GET /old HTTP/1.1")
print("  Host: localhost")
print()

client = http.client.HTTPConnection("127.0.0.1", port)
for path in ["/", "/old", "/new", "/missing", "/oops"]:
    client.request("HEAD", path)          # HEAD = GET без тела, как curl -I
    response = client.getresponse()
    response.read()
    location = response.getheader("Location")
    extra = f"  Location: {location}" if location else ""
    print(f"{path:<9} -> {response.status} {response.reason}{extra}")

client.request("GET", "/")
print("тело ответа на GET /:", client.getresponse().read().decode())
server.shutdown()

print()
print("классы кодов состояния:")
for code in [200, 301, 302, 304, 401, 403, 404, 418, 500, 503]:
    kind = {2: "успех", 3: "переадресация", 4: "ошибка клиента", 5: "ошибка сервера"}[code // 100]
    print(f"  {code} {HTTPStatus(code).phrase:<22} {kind}")
