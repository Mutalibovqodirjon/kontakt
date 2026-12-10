"""Sozlamalarni .env faylidan o'qish."""
import os
from dataclasses import dataclass, field

from dotenv import load_dotenv

load_dotenv()


def _int_set(value: str) -> set[int]:
    return {int(x) for x in value.replace(" ", "").split(",") if x}


@dataclass(frozen=True)
class Settings:
    api_id: int
    api_hash: str
    bot_token: str
    allowed_user_ids: set[int] = field(default_factory=set)
    default_country_code: str = ""
    cooldown_seconds: int = 20
    daily_limit: int = 10
    global_delay_seconds: float = 3.0


def load_settings() -> Settings:
    try:
        return Settings(
            api_id=int(os.environ["API_ID"]),
            api_hash=os.environ["API_HASH"],
            bot_token=os.environ["BOT_TOKEN"],
            allowed_user_ids=_int_set(os.getenv("ALLOWED_USER_IDS", "")),
            default_country_code=os.getenv("DEFAULT_COUNTRY_CODE", "").strip(),
            cooldown_seconds=int(os.getenv("COOLDOWN_SECONDS", "20")),
            daily_limit=int(os.getenv("DAILY_LIMIT", "10")),
            global_delay_seconds=float(os.getenv("GLOBAL_DELAY_SECONDS", "3")),
        )
    except KeyError as e:
        raise SystemExit(f".env faylda {e.args[0]} topilmadi. .env.example ga qarang.")
