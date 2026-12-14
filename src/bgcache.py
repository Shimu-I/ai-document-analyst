"""A value that is refreshed in a background thread, so a slow network check never delays a page.

``BackgroundValue(fn, ttl, default)``: ``get()`` returns at once. The first call waits briefly (``first_wait``
seconds) for the answer; if it is not ready the default is returned and the real value appears on a later call.
After ``ttl`` seconds the old value keeps being served while a fresh one is fetched.
"""
from __future__ import annotations

import threading
import time
from typing import Any, Callable


class BackgroundValue:
    def __init__(self, fn: Callable[[], Any], ttl: float, default: Any, first_wait: float = 0.4):
        self.fn, self.ttl, self.default, self.first_wait = fn, ttl, default, first_wait
        self._value: Any = None
        self._have = False
        self._stamp = 0.0
        self._lock = threading.Lock()
        self._thread: threading.Thread | None = None

    def _run(self) -> None:
        try:
            v = self.fn()
        except Exception:
            v = None
        with self._lock:
            if v is not None:
                self._value, self._have = v, True
            self._stamp = time.monotonic()
            self._thread = None

    def _start(self) -> threading.Thread | None:
        with self._lock:
            if self._thread is None:
                self._thread = threading.Thread(target=self._run, daemon=True)
                self._thread.start()
            return self._thread

    def get(self) -> Any:
        if not self._have:
            t = self._start()
            if t is not None:
                t.join(self.first_wait)
            return self._value if self._have else self.default
        if time.monotonic() - self._stamp > self.ttl:
            self._start()                      # refresh in the background; serve the old value now
        return self._value
