"""Bot API (Telethon bot sessiyasi): foydalanuvchi bilan muloqot."""
import hashlib
import logging

from telethon import TelegramClient, events

from checker import CheckResult, PhoneChecker, Status
from config import Settings
from ratelimit import RateLimiter
from validators import normalize_phone

log = logging.getLogger(__name__)

WELCOME = (
    "Salom! 👋\n\n"
    "Menga <b>bitta</b> telefon raqamini xalqaro formatda yuboring, masalan:\n"
    "<code>+998901234567</code>\n\n"
    "Raqam Telegram'da ro'yxatdan o'tganmi — tekshirib beraman.\n\n"
    "⚠️ <b>Qoidalar:</b>\n"
    "• Faqat o'zingiz bilgan va tekshirishga asosingiz bor raqamlarni yuboring.\n"
    "• Ommaviy tekshiruv, spam yoki shaxsga ta'qib qilish taqiqlanadi.\n"
    "• Faqat ochiq username ko'rsatiladi; boshqa ma'lumot olinmaydi.\n"
    "• Yuborilgan raqamlar saqlanmaydi."
)


def format_result(phone: str, r: CheckResult) -> str:
    if r.status is Status.FOUND:
        lines = [f"✅ <code>{phone}</code> — Telegram akkaunti mavjud."]
        if r.is_bot:
            lines.append("🤖 Bu bot akkaunti.")
        if r.username:
            lines.append(f"👤 Username: @{r.username}")
            lines.append(f"🔗 https://t.me/{r.username}")
        else:
            lines.append("ℹ️ Ochiq username yo'q yoki ko'rinmaydi.")
        return "\n".join(lines)

    if r.status is Status.NOT_FOUND:
        return (
            f"❌ <code>{phone}</code> — Telegram akkaunti topilmadi.\n"
            "<i>Eslatma: egasi maxfiylik sozlamalarida raqam orqali topilishni "
            "yopgan bo'lishi ham mumkin.</i>"
        )

    return f"⚠️ Tekshirib bo'lmadi.\n{r.detail}".strip()


def register_handlers(bot: TelegramClient, checker: PhoneChecker, limiter: RateLimiter, settings: Settings) -> None:
    @bot.on(events.NewMessage(incoming=True, func=lambda e: e.is_private))
    async def on_message(event: events.NewMessage.Event):
        user_id = event.sender_id
        text = (event.raw_text or "").strip()

        if settings.allowed_user_ids and user_id not in settings.allowed_user_ids:
            await event.respond("Kechirasiz, sizda bu botdan foydalanish huquqi yo'q.")
            return

        if text.startswith(("/start", "/help")):
            await event.respond(WELCOME, parse_mode="html")
            return

        phone = normalize_phone(text, settings.default_country_code)
        if phone is None:
            await event.respond(
                "Raqam formati noto'g'ri yoki bittadan ortiq raqam yuborildi.\n"
                "Bitta raqamni shunday yuboring: <code>+998901234567</code>",
                parse_mode="html",
            )
            return

        allowed, reason = limiter.try_acquire(user_id)
        if not allowed:
            await event.respond(reason)
            return

        wait_msg = await event.respond("⏳ Tekshirilmoqda...")
        result = await checker.check(phone)

        # Jurnalga raqamning o'zi emas, qisqa hash yoziladi
        digest = hashlib.sha256(phone.encode()).hexdigest()[:8]
        log.info("user=%s phone_hash=%s status=%s", user_id, digest, result.status.value)

        await wait_msg.edit(format_result(phone, result), parse_mode="html", link_preview=False)
