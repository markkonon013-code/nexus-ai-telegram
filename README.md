# NEXUS AI — Telegram assistant

Персональный Telegram-ассистент на базе OpenAI Responses API.

## Возможности первой версии

- Диалог с одной выбранной моделью OpenAI.
- Отдельная история для каждого разрешённого Telegram-пользователя.
- PostgreSQL в облаке и SQLite для локальной разработки.
- Заметки пользователя с командами управления.
- Команды `/new`, `/clear`, `/memory`, `/remember`, `/forget`, `/help`, `/id`.
- Автоматическое разбиение длинных ответов для Telegram.
- Доступ по списку разрешённых Telegram ID.
- GitHub Actions CI с тестами базы данных.

## Локальный запуск

1. Установи Python 3.10+ и зависимости:

   ```bash
   python -m venv .venv
   source .venv/bin/activate  # Windows: .venv\\Scripts\\activate
   python -m pip install -r requirements.txt
   ```

2. Скопируй `.env.example` в `.env` и заполни `TELEGRAM_BOT_TOKEN` и `OPENAI_API_KEY`.
3. Оставь `DATABASE_URL` пустым: локально используется SQLite.
4. Узнай свой Telegram ID командой `/id` и добавь его в `ALLOWED_TELEGRAM_USER_IDS`.
5. Запусти `python main.py`.

## Развёртывание на EthioDeploy

NEXUS AI использует Telegram Long Polling, поэтому сервис нужно создавать как **Background Worker**, а не Web Service.

1. Подключи GitHub к EthioDeploy и выбери репозиторий `markkonon013-code/nexus-ai-telegram`.
2. При создании проекта выбери тип **Background Worker**. Если проект уже создан как Web Service, измени Service Type в Settings → Build.
3. Для Python-проекта с `main.py` EthioDeploy автоматически использует `python main.py`; отдельный порт и веб-сервер не нужны.
4. В разделе Addons добавь PostgreSQL. EthioDeploy автоматически передаст приложению переменную `DATABASE_URL`.
5. Добавь переменные окружения:
   - `TELEGRAM_BOT_TOKEN` — токен из BotFather.
   - `OPENAI_API_KEY` — ключ OpenAI API.
   - `OPENAI_MODEL` — доступный API ID модели (по умолчанию `gpt-6.2-sol`).
   - `ALLOWED_TELEGRAM_USER_IDS` — твой Telegram ID; несколько ID разделяются запятыми.
6. Запусти Deploy и проверь Logs. Не запускай второй экземпляр этого же Telegram-бота: Telegram Long Polling допускает только один активный процесс с данным токеном.

**Важно:** контейнеры EthioDeploy не имеют постоянного диска. В облаке приложение автоматически выбирает PostgreSQL через `DATABASE_URL`; SQLite остаётся только для локальной разработки. Не добавляй секреты или файл `.env` в GitHub.

## Переменные окружения

| Переменная | Назначение |
| --- | --- |
| `TELEGRAM_BOT_TOKEN` | Токен Telegram-бота |
| `OPENAI_API_KEY` | Ключ OpenAI API |
| `OPENAI_MODEL` | ID модели |
| `ALLOWED_TELEGRAM_USER_IDS` | Разрешённые Telegram ID через запятую |
| `DATABASE_URL` | PostgreSQL URL, автоматически добавляется EthioDeploy |
| `DATABASE_PATH` | Путь к SQLite для локального запуска |
| `SYSTEM_PROMPT` | Инструкции и стиль ассистента |

API оплачивается отдельно от ChatGPT. Учитывай тарифы, лимиты и квоты OpenAI API.
