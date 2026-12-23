from dataclasses import dataclass
import os

from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class Settings:
    telegram_bot_token: str
    openai_api_key: str
    openai_model: str
    database_path: str
    database_url: str
    system_prompt: str
    allowed_telegram_user_ids: frozenset[int]

    @classmethod
    def from_env(cls) -> "Settings":
        token = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
        api_key = os.getenv("OPENAI_API_KEY", "").strip()
        if not token:
            raise RuntimeError("TELEGRAM_BOT_TOKEN is not set")
        if not api_key:
            raise RuntimeError("OPENAI_API_KEY is not set")

        raw_ids = os.getenv("ALLOWED_TELEGRAM_USER_IDS", "")
        try:
            allowed_ids = frozenset(
                int(value.strip()) for value in raw_ids.split(",") if value.strip()
            )
        except ValueError as exc:
            raise RuntimeError("ALLOWED_TELEGRAM_USER_IDS must contain numeric IDs") from exc

        return cls(
            telegram_bot_token=token,
            openai_api_key=api_key,
            openai_model=os.getenv("OPENAI_MODEL", "gpt-6.2-sol").strip(),
            database_path=os.getenv("DATABASE_PATH", "data/nexus.sqlite3"),
            database_url=os.getenv("DATABASE_URL", "").strip(),
            system_prompt=os.getenv(
                "SYSTEM_PROMPT",
                "Ты NEXUS AI — персональный ИИ-ассистент. Отвечай точно и понятно.",
            ),
            allowed_telegram_user_ids=allowed_ids,
        )
