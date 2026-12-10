"""Telefon raqamini tekshirish va E.164 ko'rinishiga keltirish."""
import re

_CLEAN = re.compile(r"[\s\-\(\)\.]")
_E164 = re.compile(r"^\+[1-9]\d{7,14}$")


def normalize_phone(text: str, default_country_code: str = "") -> str | None:
    """Foydalanuvchi matnini '+998901234567' ko'rinishiga keltiradi.

    Yaroqsiz bo'lsa yoki matnda bittadan ortiq raqam bo'lsa None qaytaradi.
    """
    raw = _CLEAN.sub("", text.strip())
    if not raw:
        return None

    if raw.startswith("00"):
        raw = "+" + raw[2:]
    elif not raw.startswith("+"):
        if default_country_code and len(raw) == 9 and raw.isdigit():
            raw = default_country_code + raw
        raw = "+" + raw

    return raw if _E164.match(raw) else None
