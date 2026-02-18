import asyncio
import time


class TokenBucketRateLimiter:
    """Simple token-bucket rate limiter for async code."""

    def __init__(self, rate: float = 0.5):
        """rate: requests per second (e.g. 0.5 = 1 request every 2 seconds)"""
        self.rate = rate
        self.interval = 1.0 / rate
        self._last_request = 0.0

    async def acquire(self):
        now = time.monotonic()
        elapsed = now - self._last_request
        if elapsed < self.interval:
            await asyncio.sleep(self.interval - elapsed)
        self._last_request = time.monotonic()
