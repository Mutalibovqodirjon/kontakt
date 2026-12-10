# Telegram raqam tekshiruvchi bot

Bitta telefon raqamini yuborasiz — bot Telegram akkaunti borligini va (ochiq bo'lsa) username'ni ko'rsatadi.

## Ishga tushirish
1. `python -m venv venv && source venv/bin/activate` (Windows: `venv\Scripts\activate`)
2. `pip install -r requirements.txt`
3. https://my.telegram.org -> API development tools -> `API_ID` va `API_HASH`
4. @BotFather -> /newbot -> `BOT_TOKEN`
5. `cp .env.example .env` va qiymatlarni to'ldiring
6. `python login_user.py` (bir marta; tekshiruvchi akkaunt uchun kod kiritiladi)
7. `python main.py`
