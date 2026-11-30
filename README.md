# Telegram-бот: мини-браузер с Gemini

Бот открывает Mini App. В нём вставляешь ссылку на сайт, сервер читает текст страницы,
а Gemini делает краткое содержание или отвечает на вопрос по странице.
Сайты с тестами и квизами заблокированы (список в `api/_blocklist.py`).

## Файлы
- `api/webhook.py` — бот (вебхук Telegram)
- `api/summarize.py` — сервер: загрузка страницы + Gemini
- `api/_blocklist.py` — список запрещённых сайтов (дополняй `BLOCKED_DOMAINS`)
- `public/index.html` — интерфейс мини-приложения

## Переменные окружения (Vercel → Settings → Environment Variables)
- `BOT_TOKEN` — токен от @BotFather
- `WEBHOOK_SECRET` — длинная случайная строка
- `GEMINI_API_KEY` — ключ с aistudio.google.com
- `APP_URL` — адрес проекта, например https://testbot-sigma-navy.vercel.app (необязательно, если он совпадает с указанным в коде)
- `GEMINI_MODEL` — модель Gemini (необязательно, по умолчанию gemini-2.5-flash)

## Вебхук (один раз после деплоя)
https://api.telegram.org/bot<BOT_TOKEN>/setWebhook?url=https://<проект>.vercel.app/api/webhook&secret_token=<WEBHOOK_SECRET>

## Меню-кнопка у бота (по желанию)
BotFather → /mybots → бот → Bot Settings → Menu Button → адрес проекта.
