import json
import os
import re
import sys
from http.server import BaseHTTPRequestHandler
from urllib import request as urlrequest
from urllib.parse import quote

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _blocklist import BLOCKED_MESSAGE, is_blocked  # noqa: E402

TOKEN = os.environ.get("BOT_TOKEN", "")
SECRET = os.environ.get("WEBHOOK_SECRET", "")
APP_URL = os.environ.get("APP_URL", "https://testbot-sigma-navy.vercel.app").rstrip("/")
URL_RE = re.compile(r"https://\S+")

WELCOME = (
    "Привет! Это мини-браузер с помощником Gemini.\n\n"
    "Нажми кнопку, вставь ссылку на сайт, и я сделаю краткое содержание "
    "или отвечу на твой вопрос по странице. Можно и просто прислать ссылку сюда.\n\n"
    "Тесты и квизы открывать нельзя."
)


def tg(method, payload):
    req = urlrequest.Request(
        f"https://api.telegram.org/bot{TOKEN}/{method}",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
    )
    with urlrequest.urlopen(req, timeout=8) as resp:
        return resp.read()


def app_button(label, url=APP_URL):
    return {"inline_keyboard": [[{"text": label, "web_app": {"url": url}}]]}


def handle_update(update):
    message = update.get("message")
    if not message:
        return
    chat_id = message["chat"]["id"]
    text = message.get("text", "")

    if text.startswith("/start"):
        tg("sendMessage", {
            "chat_id": chat_id,
            "text": WELCOME,
            "reply_markup": app_button("Открыть браузер"),
        })
        return

    match = URL_RE.search(text)
    if not match:
        tg("sendMessage", {
            "chat_id": chat_id,
            "text": "Пришли ссылку, которая начинается с https://",
            "reply_markup": app_button("Открыть браузер"),
        })
        return

    url = match.group(0)
    if is_blocked(url):
        tg("sendMessage", {"chat_id": chat_id, "text": BLOCKED_MESSAGE})
        return

    tg("sendMessage", {
        "chat_id": chat_id,
        "text": "Готово, жми кнопку:",
        "reply_markup": app_button("Открыть страницу", f"{APP_URL}/?u={quote(url, safe='')}"),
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
