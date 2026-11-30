"""
Запрещённые сайты: онлайн-тесты, квизы, опросники, экзамены.
Этот файл подключается и ботом, и сервером мини-приложения.
Чтобы добавить сайт, допиши домен в BLOCKED_DOMAINS (поддомены блокируются автоматически).
Файл начинается с «_», поэтому Vercel не считает его отдельным адресом API.
"""
from urllib.parse import urlparse

BLOCKED_MESSAGE = "Открывать тесты и квизы здесь запрещено."

# Домен блокируется целиком вместе со всеми поддоменами
BLOCKED_DOMAINS = [
    # Украина
    "naurok.com.ua",
    "naurok.ua",
    "vseosvita.ua",
    "miyklas.com.ua",
    "testportal.net",
    "classtime.com",
    # Общие платформы тестов и квизов
    "kahoot.it",
    "kahoot.com",
    "quizizz.com",
    "wayground.com",
    "quizlet.com",
    "gimkit.com",
    "blooket.com",
    "socrative.com",
    "formative.com",
    "mentimeter.com",
    "onlinetestpad.com",
    "testmoz.com",
    "proprofs.com",
    "joinmyquiz.com",
    "learningapps.org",
    "edpuzzle.com",
    "wooclap.com",
    "forms.gle",
    "forms.office.com",
    "forms.microsoft.com",
    "typeform.com",
    "jotform.com",
    "surveymonkey.com",
    # Россия и СНГ
    "znanio.ru",
    "testograf.ru",
    "yaklass.ru",
    "uchi.ru",
    "foxford.ru",
    "mel.fm",
    "resh.edu.ru",
]

# (домен, кусок пути): блокируется, только если путь содержит этот кусок
BLOCKED_PATHS = [
    ("docs.google.com", "/forms"),
    ("forms.google.com", ""),
    ("google.com", "/forms"),
]


def is_blocked(url):
    """True, если ссылка ведёт на запрещённый сайт."""
    try:
        parsed = urlparse(url)
    except ValueError:
        return True
    host = (parsed.hostname or "").lower().rstrip(".")
    path = (parsed.path or "").lower()
    if not host:
        return True

    for domain in BLOCKED_DOMAINS:
        if host == domain or host.endswith("." + domain):
            return True

    for domain, part in BLOCKED_PATHS:
        if host == domain or host.endswith("." + domain):
            if part in path:
                return True

    return False
