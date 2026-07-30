"""Rate limiting utilities.

Provides two mechanisms:

* ``limiter`` — a slowapi ``Limiter`` used to decorate HTTP endpoints. It keys
  requests by the real client IP (honoring proxy headers so it works behind
  Cloud Run / load balancers).
* ``WebSocketRateLimiter`` — a tiny in-memory sliding-window limiter used to
  throttle events on a single WebSocket connection (slowapi only covers HTTP).

Everything respects ``settings.RATE_LIMIT_ENABLED`` so the whole feature can be
switched off (e.g. in the test suite).
"""

import time
from collections import deque
from typing import Deque

from app.core.config import settings
from slowapi import Limiter
from slowapi.util import get_remote_address
from starlette.requests import Request


def client_ip_key(request: Request) -> str:
    """Resolve the originating client IP, honoring reverse-proxy headers.

    Cloud Run and most load balancers place the real client address first in
    the ``X-Forwarded-For`` header. Falling back to ``get_remote_address``
    covers direct connections (and the test client).
    """
    forwarded = request.headers.get("x-forwarded-for")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return get_remote_address(request)


limiter = Limiter(
    key_func=client_ip_key,
    enabled=settings.RATE_LIMIT_ENABLED,
    headers_enabled=True,
)


class WebSocketRateLimiter:
    """Per-connection sliding-window limiter.

    Tracks the timestamps of recent events and rejects any event that would
    exceed ``max_events`` within ``window_seconds``. Cheap (O(1) amortized) and
    keeps no state beyond a single connection, so a flooding client is dropped
    before any DB write or broadcast happens.
    """

    def __init__(self, max_events: int, window_seconds: float) -> None:
        self.max_events = max_events
        self.window_seconds = window_seconds
        self._events: Deque[float] = deque()

    def allow(self) -> bool:
        if not settings.RATE_LIMIT_ENABLED:
            return True
        now = time.monotonic()
        cutoff = now - self.window_seconds
        events = self._events
        while events and events[0] < cutoff:
            events.popleft()
        if len(events) >= self.max_events:
            return False
        events.append(now)
        return True
