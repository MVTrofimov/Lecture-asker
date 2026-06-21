# Lecture Asker

Telegram-бот **Lecture Asker** и FastAPI API для интервального повторения: генерация вопросов через **gpt-oss-120b** (Cloud.ru Foundation Models), сохранение попыток в PostgreSQL, утренние напоминания в 9:00.

## Быстрый старт

1. Скопируйте `.env.example` в `.env` и укажите `TELEGRAM_BOT_TOKEN` и `CLOUD_RU_API_KEY` (ключ сервисного аккаунта в [Cloud.ru](https://cloud.ru/docs/foundation-models/ug/topics/quickstart)).
2. Если Telegram заблокирован в вашей сети, включите VPN или укажите `TELEGRAM_PROXY` (например `socks5://host.docker.internal:1080`).
3. Запуск:

```bash
docker compose up --build
```

API: http://localhost:8000/docs

## API

### POST /quiz

```json
{
  "text": "Текст лекции про клеточное дыхание..."
}
```

Ответ — 5 вопросов с ответами:

```json
{
  "questions": [
    {"question": "...", "answer": "..."}
  ]
}
```

### POST /check

```json
{
  "user_id": 123456789,
  "question": "Что такое митохондрия?",
  "user_answer": "органелла",
  "correct_answer": "органелла, вырабатывающая АТФ"
}
```

Сохраняет запись в таблицу `attempts` и возвращает результат проверки.

### GET /stats?user_id=123456789

Статистика пользователя: количество ответов, точность, квизы, ожидающие повторения.

## Telegram

- `/start` — приветствие
- `/quiz` — отправить текст лекции, пройти 5 вопросов
- `/stats` — статистика по пройденным тестам
- Неверные ответы приходят на повторение каждое утро в **9:00** (часовой пояс `TZ` в `.env`, по умолчанию `Europe/Moscow`)

## Стек

- FastAPI + Uvicorn
- SQLAlchemy 2 (async) + PostgreSQL
- aiogram 3
- Cloud.ru Foundation Models (`openai/gpt-oss-120b`, OpenAI-compatible API)
- APScheduler (cron 9:00)
