# NEXUS AI — Telegram assistant

Персональный Telegram-ассистент на базе OpenAI Responses API.

## Возможности первой версии

- Диалог с одной выбранной моделью OpenAI.
- Отдельная история для каждого Telegram-пользователя.
- SQLite для хранения истории и заметок.
- Команды `/new`, `/clear`, `/memory`, `/remember`, `/forget`, `/help`.
- Автоматическое разбиение длинных ответов для Telegram.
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
3. При необходимости измени `OPENAI_MODEL`. По умолчанию используется `gpt-6.2-sol`.
4. Запусти:

   ```bash
   python main.py
   ```

## Переменные окружения

| Переменная | Назначение |
| --- | --- |
| `TELEGRAM_BOT_TOKEN` | Токен Telegram-бота |
| `OPENAI_API_KEY` | Ключ OpenAI API |
| `OPENAI_MODEL` | ID модели |
| `DATABASE_PATH` | Путь к SQLite-файлу |
| `SYSTEM_PROMPT` | Инструкции и стиль ассистента |

## Важно

Не добавляй реальные токены и API-ключи в Git. Файл `.env` исключён через `.gitignore`.
Публичный репозиторий не должен содержать секреты или персональные данные пользователей.
История и заметки хранятся локально в SQLite; перед публикацией или переносом базы учитывай приватность переписки.

«Без искусственных лимитов» в коде не отменяет ограничения Telegram, квоты, тарифы, rate limits и контекстные ограничения API-провайдера.
