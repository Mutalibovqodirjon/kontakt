"""Ishga tushirish nuqtasi: bot sessiyasi + user sessiyasi."""
import asyncio
import logging

from telethon import TelegramClient

from bot import register_handlers
from checker import PhoneChecker
from config import load_settings
from ratelimit import RateLimiter

logging.basicConfig(format="%(asctime)s %(levelname)s %(name)s: %(message)s", level=logging.INFO)


async def main():
    s = load_settings()

    user_client = TelegramClient("user_session", s.api_id, s.api_hash)
    await user_client.connect()
    if not await user_client.is_user_authorized():
        raise SystemExit("user_session topilmadi. Avval `python login_user.py` ni ishga tushiring.")

    bot = TelegramClient("bot_session", s.api_id, s.api_hash)
    await bot.start(bot_token=s.bot_token)

    checker = PhoneChecker(user_client, delay_seconds=s.global_delay_seconds)
    limiter = RateLimiter(s.cooldown_seconds, s.daily_limit)
    register_handlers(bot, checker, limiter, s)

    me = await bot.get_me()
    logging.info("Bot ishga tushdi: @%s", me.username)
    await bot.run_until_disconnected()


if __name__ == "__main__":
    asyncio.run(main())
