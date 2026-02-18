import asyncio
import json
import logging
from playwright.async_api import BrowserContext
from scraper.base.rate_limiter import TokenBucketRateLimiter
from scraper.platforms.grailed.constants import GRAILED_LISTING_API
from scraper.config import RATE_LIMIT_RPS

logger = logging.getLogger(__name__)


class ListingFetcher:
    """Fetches individual listing details from Grailed's API using Playwright's request API."""

    def __init__(self, context: BrowserContext):
        self._context = context
        self._rate_limiter = TokenBucketRateLimiter(rate=RATE_LIMIT_RPS)

    async def fetch(self, listing_id: int, retries: int = 3) -> dict | None:
        """Fetch listing detail JSON from /api/listings/{id}."""
        url = GRAILED_LISTING_API.format(listing_id=listing_id)

        for attempt in range(retries):
            await self._rate_limiter.acquire()
            try:
                response = await self._context.request.get(url, timeout=15000)

                if response.status == 429:
                    wait = (2 ** attempt) * 5
                    logger.warning(f"Rate limited on listing {listing_id}, waiting {wait}s")
                    await asyncio.sleep(wait)
                    continue

                if response.status == 404:
                    return None

                if response.status != 200:
                    logger.debug(f"Listing {listing_id} returned status {response.status}")
                    continue

                data = await response.json()
                return data

            except Exception as e:
                logger.debug(f"Error fetching listing {listing_id} (attempt {attempt + 1}): {e}")
                if attempt < retries - 1:
                    await asyncio.sleep(2 ** attempt)

        return None

    async def fetch_batch(self, listing_ids: list[int], on_progress=None) -> dict[int, dict]:
        """Fetch a batch of listings sequentially with rate limiting."""
        results = {}
        total = len(listing_ids)

        for i, lid in enumerate(listing_ids):
            data = await self.fetch(lid)
            if data:
                results[lid] = data

            if on_progress and (i + 1) % 50 == 0:
                on_progress(i + 1, total, len(results))

        return results
