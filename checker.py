"""Telethon (foydalanuvchi akkaunti) orqali raqamni tekshirish.

Muhim: Bot API'dagi botlar kontakt import qila olmaydi, shuning uchun
tekshiruv alohida *user session* orqali bajariladi.
"""
import asyncio
import logging
import random
from dataclasses import dataclass
from enum import Enum

from telethon import TelegramClient
from telethon.errors import FloodWaitError, RPCError
from telethon.tl.functions.contacts import DeleteContactsRequest, ImportContactsRequest
from telethon.tl.types import InputPhoneContact

log = logging.getLogger(__name__)


class Status(Enum):
    FOUND = "found"
    NOT_FOUND = "not_found"
    ERROR = "error"


@dataclass
class CheckResult:
    status: Status
    username: str | None = None
    first_name: str | None = None
    is_bot: bool = False
    detail: str = ""


class PhoneChecker:
    def __init__(self, client: TelegramClient, delay_seconds: float = 3.0):
        self._client = client
        self._delay = delay_seconds
        self._lock = asyncio.Lock()  # so'rovlar ketma-ket, bittalab bajariladi

    async def check(self, phone: str) -> CheckResult:
        async with self._lock:
            try:
                return await self._check(phone)
            except FloodWaitError as e:
                log.warning("FloodWait: %s soniya", e.seconds)
                return CheckResult(Status.ERROR, detail=f"Telegram cheklovi: {e.seconds} soniyadan keyin urinib ko'ring.")
            except (RPCError, ConnectionError, asyncio.TimeoutError) as e:
                log.warning("Tekshiruv xatosi: %s", type(e).__name__)
                return CheckResult(Status.ERROR, detail="Telegram javob bermadi.")
            finally:
                await asyncio.sleep(self._delay)  # so'rovlar orasida pauza

    async def _check(self, phone: str) -> CheckResult:
        contact = InputPhoneContact(
            client_id=random.randrange(1, 2**31),
            phone=phone,
            first_name="Check",
            last_name="",
        )
        result = await self._client(ImportContactsRequest([contact]))

        if not result.users:
            # Akkaunt yo'q YOKI egasi raqam orqali topilishni yopib qo'ygan.
            return CheckResult(Status.NOT_FOUND)

        user = result.users[0]

        # Tekshiruvchi akkauntning kontaktlar ro'yxatini ifloslantirmaslik uchun o'chiramiz.
        try:
            await self._client(DeleteContactsRequest(id=[user]))
        except Exception as e:  # noqa: BLE001
            log.warning("Kontaktni o'chirib bo'lmadi: %s", type(e).__name__)

        if getattr(user, "deleted", False):
            return CheckResult(Status.NOT_FOUND)

        return CheckResult(
            Status.FOUND,
            username=user.username,
            first_name=user.first_name,
            is_bot=bool(user.bot),
        )
