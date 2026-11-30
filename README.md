# Telegram-бот: открыть тест по ссылке

Бот принимает ссылку `https://...` и отвечает кнопкой «Открыть тест»,
которая открывает страницу прямо внутри Telegram (Mini App).
Работает на Vercel (бесплатно) через вебхук.

## Переменные окружения (Vercel → Settings → Environment Variables)
- `BOT_TOKEN` — токен от @BotFather
- `WEBHOOK_SECRET` — любая длинная случайная строка (латиница/цифры/_ и -)

## Подключить вебхук (один раз, после деплоя)
Открой в браузере (подставь свои значения):

https://api.telegram.org/bot<BOT_TOKEN>/setWebhook?url=https://<твой-проект>.vercel.app/api/webhook&secret_token=<WEBHOOK_SECRET>

Должно вернуться `{"ok":true,...}`.
