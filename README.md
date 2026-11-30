# Telegram-бот: мини-браузер с ИИ

Бот открывает Mini App. В нём вставляешь ссылку на сайт, сервер читает текст страницы,
а ИИ (NVIDIA или Gemini) показывает «Главное» в виджете сверху и полный ответ по кнопке.
Сайты с тестами и квизами заблокированы (список в `api/_blocklist.py`).

## Файлы
- `api/webhook.py` — бот (вебхук Telegram)
- `api/summarize.py` — сервер: загрузка страницы + ИИ
- `api/_blocklist.py` — список запрещённых сайтов
- `public/index.html` — интерфейс мини-приложения
- `vercel.json` — настройки Vercel (время работы функции 60 секунд)

## Переменные окружения (Vercel → Settings → Environment Variables)
Обязательные:
- `BOT_TOKEN` — токен от @BotFather
- `WEBHOOK_SECRET` — длинная случайная строка

ИИ (достаточно одного варианта):
- NVIDIA: `NVIDIA_API_KEY` и `NVIDIA_MODEL` (id модели с build.nvidia.com)
- Gemini: `GEMINI_API_KEY` (модель подбирается сама; `GEMINI_MODEL` не нужна)
Если заданы оба ключа, используется NVIDIA.

Необязательные:
- `APP_URL` — адрес проекта (если отличается от указанного в коде)
- `MAX_BYTES` — сколько байт страницы скачивать (по умолчанию 6000000)
- `MAX_TEXT` — сколько символов текста отдавать модели (по умолчанию 120000)

## Проверка после деплоя
Открой в браузере `https://<проект>.vercel.app/api/summarize`.
Должен показаться JSON с версией, провайдером и моделью.

## Вебхук (один раз)
https://api.telegram.org/bot<BOT_TOKEN>/setWebhook?url=https://<проект>.vercel.app/api/webhook&secret_token=<WEBHOOK_SECRET>
