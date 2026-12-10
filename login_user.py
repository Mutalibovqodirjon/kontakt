"""BIR MARTA ishga tushiriladigan skript: tekshiruvchi akkaunt sessiyasini yaratadi.

Telefon raqam, SMS/Telegram kodi (va 2FA paroli) terminalda so'raladi.
Natija: user_session.session fayli (uni hech kimga bermang!).
"""
import asyncio

from telethon import TelegramClient

from config import load_settings


async def main():
    s = load_settings()
    client = TelegramClient("user_session", s.api_id, s.api_hash)
    await client.start()  # interaktiv login
    me = await client.get_me()
    print(f"Muvaffaqiyatli kirildi: {me.first_name} (id={me.id})")
    await client.disconnect()


if __name__ == "__main__":
    asyncio.run(main())
