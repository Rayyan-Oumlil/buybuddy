import time
from collections import Counter
from threading import Lock


class Quota:
    """Allows `limit` uses per key in each time window. Counts live in memory, so a restart resets them."""

    def __init__(self, limit: int, seconds: int, clock=time.time):
        self.limit = limit
        self._seconds = seconds
        self._clock = clock
        self._window = None
        self._used = Counter()
        self._lock = Lock()

    def take(self, key: str = "") -> bool:
        with self._lock:
            window = self._clock() // self._seconds
            if window != self._window:
                self._window, self._used = window, Counter()
            if self._used[key] >= self.limit:
                return False
            self._used[key] += 1
            return True
