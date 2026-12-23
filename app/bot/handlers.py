from aiogram import F, Router
from aiogram.filters import Command, CommandStart
from aiogram.types import Message

from app.ai.service import AIService
from app.database.db import Database

router = Router()
TELEGRAM_MESSAGE_LIMIT = 4000


def split_message(text: str, limit: int = TELEGRAM_MESSAGE_LIMIT) -> list[str]:
    chunks: list[str] = []
    remaining = text.strip()
    while len(remaining) > limit:
        split_at = remaining.rfind("\n", 0, limit)
        if split_at < limit // 2:
            split_at = remaining.rfind(" ", 0, limit)
        if split_at < limit // 2:
            split_at = limit
        chunks.append(remaining[:split_at].strip())
        remaining = remaining[split_at:].strip()
    if remaining:
        chunks.append(remaining)
    return chunks


async def send_long_message(message: Message, text: str) -> None:
    for chunk in split_message(text):
        await message.answer(chunk)


def setup_handlers(ai: AIService, database: Database) -> Router:
    @router.message(CommandStart())
    async def start(message: Message) -> None:
        await message.answer(
            "◈ <b>NEXUS AI</b> на связи.\n\n"
            "Напиши сообщение — я отвечу с помощью ИИ. "
            "История диалога сохраняется между сообщениями.\n\n"
            "Команды: /new, /clear, /memory, /remember, /help",
            parse_mode="HTML",
        )

    @router.message(Command("help"))
    async def help_command(message: Message) -> None:
        await message.answer(
            "<b>Команды NEXUS AI</b>\n"
            "/start — начать работу\n"
            "/new — новый диалог\n"
            "/clear — удалить историю диалога\n"
            "/memory — показать сохранённую память\n"
            "/remember текст — сохранить заметку в памяти\n"
            "/forget — очистить сохранённую память\n"
            "/help — справка",
            parse_mode="HTML",
        )

    @router.message(Command("new"))
    async def new_chat(message: Message) -> None:
        database.clear_history(message.from_user.id)
        await message.answer("✦ Начат новый диалог. Сохранённая память не затронута.")

    @router.message(Command("clear"))
    async def clear_chat(message: Message) -> None:
        database.clear_history(message.from_user.id)
        await message.answer("История диалога удалена.")

    @router.message(Command("memory"))
    async def show_memory(message: Message) -> None:
        memory = database.get_memory(message.from_user.id)
        await message.answer(
            "Сохранённая память:\n" + (memory if memory else "Пока нет сохранённых заметок.")
        )

    @router.message(Command("remember"))
    async def remember(message: Message) -> None:
        note = (message.text or "").partition(" ")[2].strip()
        if not note:
            await message.answer("Укажи текст: /remember что нужно запомнить")
            return
        database.set_memory(message.from_user.id, note)
        await message.answer("✦ Заметка сохранена. Посмотреть её можно командой /memory.")

    @router.message(Command("forget"))
    async def forget(message: Message) -> None:
        database.clear_memory(message.from_user.id)
        await message.answer("Сохранённая память очищена.")

    @router.message(F.text)
    async def chat(message: Message) -> None:
        prompt = (message.text or "").strip()
        if not prompt:
            return
        status = await message.answer("◈ Формирую ответ…")
        try:
            answer = await ai.answer(message.from_user.id, prompt)
            await status.delete()
            await send_long_message(message, answer)
        except Exception:
            await status.edit_text(
                "Не удалось получить ответ от модели. Проверь настройки API и попробуй позже."
            )

    return router
