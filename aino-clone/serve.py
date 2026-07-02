#!/usr/bin/env python3
"""Локальный сервер для офлайн-копии aino.agency.

Отдаёт статические файлы и мокает эндпоинты /api/* значением JSON `null`,
потому что клиентское приложение при загрузке дергает /api/session и ждёт
валидный JSON (а не 404) — иначе гидрация падает и страница остаётся пустой.

Запуск:  python3 serve.py   →   http://localhost:8080
"""
import http.server
import socketserver
import os
import sys

PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 8080
os.chdir(os.path.dirname(os.path.abspath(__file__)))


class Handler(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        if self.path.startswith("/api/"):
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(b"null")
            return
        return super().do_GET()


class Server(socketserver.TCPServer):
    allow_reuse_address = True


# если запрошенный порт занят — берём следующий свободный
httpd = None
for candidate in range(PORT, PORT + 20):
    try:
        httpd = Server(("", candidate), Handler)
        PORT = candidate
        break
    except OSError:
        continue

if httpd is None:
    sys.exit(f"Не удалось занять порт в диапазоне {PORT}..{PORT + 19}")

with httpd:
    print(f"Aino clone → http://localhost:{PORT}")
    httpd.serve_forever()
