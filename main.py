import asyncio
import logging

from aiogram import Bot, Dispatcher
from openai import AsyncOpenAI

from app.ai.service import AIService
from app.bot.handlers import setup_handlers
from app.database.db import Database
from config import Settings


async def main() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    )
    settings = Settings.from_env()
    database = Database(settings.database_url or settings.database_path)
    client = AsyncOpenAI(api_key=settings.openai_api_key)
    ai = AIService(
        client=client,
        model=settings.openai_model,
        system_prompt=settings.system_prompt,
        database=database,
    )

    bot = Bot(token=settings.telegram_bot_token)
    dispatcher = Dispatcher()
    dispatcher.include_router(
        setup_handlers(ai, database, settings.allowed_telegram_user_ids)
    )

    try:
        await dispatcher.start_polling(bot)
    finally:
        await client.close()
        await bot.session.close()


if __name__ == "__main__":
    asyncio.run(main())
