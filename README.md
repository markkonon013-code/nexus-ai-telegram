# NEXUS AI — Telegram assistant

Персональный Telegram-ассистент на базе OpenAI Responses API.

## Возможности первой версии

- Диалог с одной выбранной моделью OpenAI.
- Отдельная история для каждого разрешённого Telegram-пользователя.
- SQLite для хранения истории и заметок.
- Команды `/new`, `/clear`, `/memory`, `/remember`, `/forget`, `/help`, `/id`.
- Автоматическое разбиение длинных ответов для Telegram.
- Доступ по списку разрешённых Telegram ID.
- GitHub Actions CI с тестами базы данных.

## Требования

- Python 3.10+
- Telegram bot token
- OpenAI API key и доступ к выбранной модели

## Запуск локально

1. Создай виртуальное окружение и установи зависимости:

   ```bash
   python -m venv .venv
   source .venv/bin/activate  # Windows: .venv\\Scripts\\activate
   pip install -r requirements.txt
   ```

2. Скопируй `.env.example` в `.env` и заполни `TELEGRAM_BOT_TOKEN` и `OPENAI_API_KEY`.
3. Запусти бота и отправь ему команду `/id`, чтобы узнать свой Telegram ID.
4. Добавь этот ID в `ALLOWED_TELEGRAM_USER_IDS`. Несколько ID можно перечислить через запятую.
5. При необходимости измени `OPENAI_MODEL`. По умолчанию используется `gpt-6.2-sol`.
6. Запусти:

   ```bash
   python main.py
   ```

## Переменные окружения

| Переменная | Назначение |
| --- | --- |
| `TELEGRAM_BOT_TOKEN` | Токен Telegram-бота |
| `OPENAI_API_KEY` | Ключ OpenAI API |
| `OPENAI_MODEL` | ID модели |
| `ALLOWED_TELEGRAM_USER_IDS` | Разрешённые Telegram ID через запятую |
| `DATABASE_PATH` | Путь к SQLite-файлу |
| `SYSTEM_PROMPT` | Инструкции и стиль ассистента |

## Важно

Не добавляй реальные токены и API-ключи в Git. Файл `.env` исключён через `.gitignore`.
Репозиторий публичный, поэтому не размещай в нём секреты, базу переписок или персональные данные.
По умолчанию доступ к диалогам закрыт, пока не задан список `ALLOWED_TELEGRAM_USER_IDS`.
История и заметки хранятся локально в SQLite; перед публикацией или переносом базы учитывай приватность переписки.

«Без искусственных лимитов» в коде не отменяет ограничения Telegram, квоты, тарифы, rate limits и контекстные ограничения API-провайдера.
