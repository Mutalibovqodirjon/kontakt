"""Foydalanuvchi bo'yicha oddiy cheklov: pauza + kunlik limit (xotirada)."""
import time
from collections import defaultdict, deque


class RateLimiter:
    def __init__(self, cooldown_seconds: int, daily_limit: int):
        self.cooldown = cooldown_seconds
        self.daily_limit = daily_limit
        self._history: dict[int, deque[float]] = defaultdict(deque)

    def try_acquire(self, user_id: int) -> tuple[bool, str]:
        now = time.time()
        history = self._history[user_id]

        while history and now - history[0] > 86400:
            history.popleft()

        if len(history) >= self.daily_limit:
            return False, f"Kunlik limit ({self.daily_limit} ta) tugadi. Ertaga urinib ko'ring."

        if history and now - history[-1] < self.cooldown:
            wait = int(self.cooldown - (now - history[-1])) + 1
            return False, f"Iltimos, {wait} soniya kuting."

        history.append(now)
        return True, ""
