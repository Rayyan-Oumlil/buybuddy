from datetime import date
from threading import Lock


class DailyLimit:
    """Caps paid requests per day. Counts live in memory, so a restart resets them."""

    def __init__(self, limit: int, today=date.today):
        self.limit = limit
        self._today = today
        self._day = None
        self._used = 0
        self._lock = Lock()

    def take(self) -> bool:
        with self._lock:
            day = self._today()
            if day != self._day:
                self._day, self._used = day, 0
            if self._used >= self.limit:
                return False
            self._used += 1
            return True
