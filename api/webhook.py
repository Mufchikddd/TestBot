import json
import os
import re
from http.server import BaseHTTPRequestHandler
from urllib import request as urlrequest

TOKEN = os.environ.get("BOT_TOKEN", "")
SECRET = os.environ.get("WEBHOOK_SECRET", "")
URL_RE = re.compile(r"https://\S+")

WELCOME = (
    "Привет! Пришли ссылку на тест (https://...), "
    "и я открою его прямо здесь, внутри Telegram.\n\n"
    "Например: https://naurok.com.ua/test/join?gamecode=6459580"
)


def tg(method, payload):
    req = urlrequest.Request(
        f"https://api.telegram.org/bot{TOKEN}/{method}",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
    )
    with urlrequest.urlopen(req, timeout=8) as resp:
        return resp.read()


def handle_update(update):
    message = update.get("message")
    if not message:
        return
    chat_id = message["chat"]["id"]
    text = message.get("text", "")

    if text.startswith("/start"):
        tg("sendMessage", {"chat_id": chat_id, "text": WELCOME})
        return

    match = URL_RE.search(text)
    if not match:
        tg("sendMessage", {
            "chat_id": chat_id,
            "text": "Не вижу ссылки. Пришли ссылку, которая начинается с https://",
        })
        return

    url = match.group(0)
    tg("sendMessage", {
        "chat_id": chat_id,
        "text": "Готово, жми кнопку:",
        "reply_markup": {
            "inline_keyboard": [[{"text": "Открыть тест", "web_app": {"url": url}}]]
        },
    })


class handler(BaseHTTPRequestHandler):
    def _reply(self, code, body=b"ok"):
        self.send_response(code)
        self.send_header("Content-Type", "text/plain")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        self._reply(200, b"Bot is running")

    def do_POST(self):
        if SECRET and self.headers.get("X-Telegram-Bot-Api-Secret-Token") != SECRET:
            self._reply(403, b"forbidden")
            return
        try:
            length = int(self.headers.get("Content-Length", 0))
            update = json.loads(self.rfile.read(length) or b"{}")
            handle_update(update)
        except Exception as exc:  # всегда отвечаем 200, чтобы Telegram не слал повторы
            print("error:", repr(exc))
        self._reply(200)
